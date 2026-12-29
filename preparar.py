"""Genera y verifica únicamente los ficheros públicos de Pendientes. Sin conexión."""
from datetime import date
from html import escape
from html.parser import HTMLParser
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "publicar"
BASE = "https://miguelckxd.github.io/pendientes-web/"
ARCHIVOS = (".nojekyll", "index.html", "estilo.css", "privacidad.html", "privacy.html", "c/index.html", "c/clip.js")
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
MONTHS = "January February March April May June July August September October November December".split()

def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)

def generar(datos):
    nombre, email = datos["nombre"].strip(), datos["correo"].strip()
    fecha = date.fromisoformat(datos["fecha"])
    exigir(nombre and nombre.isprintable() and len(nombre) <= 150, "Revisa el nombre")
    exigir(re.fullmatch(r"[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+[.][a-zA-Z]{2,}",email) and ".." not in email, "Revisa el correo")
    valores = {
        "NOMBRE": nombre, "EMAIL": email, "FECHA": fecha.isoformat(),
        "FECHA_ES": f"{fecha.day} de {MESES[fecha.month-1]} de {fecha.year}",
        "FECHA_EN": f"{fecha.day} {MONTHS[fecha.month-1]} {fecha.year}",
    }
    archivos = {}
    for ruta in ARCHIVOS:
        plantilla = RAIZ / "web" / ruta
        exigir(plantilla.resolve() == plantilla, "No se admiten enlaces simbólicos en las plantillas")
        texto = plantilla.read_text(encoding="utf-8")
        if ruta.endswith(".html"):
            texto = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: escape(valores[m[1]], quote=True), texto)
            exigir(escape(nombre) in texto or ruta.startswith("c/"), "Falta el nombre en "+ruta)
            exigir("mailto:"+email in texto or ruta.startswith("c/"), "Falta el correo en "+ruta)
            exigir(not re.search(r"\{\{|\}\}|\[(?:FECHA|PUBLICATION|NOMBRE|CONTACT)\b", texto), "Marcadores en "+ruta)
        archivos[ruta] = texto
    verificar_enlaces(archivos)
    return archivos

class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.enlaces = set(), []
    def handle_starttag(self, tag, attrs):
        campos = dict(attrs)
        if "id" in campos:
            exigir(campos["id"] not in self.ids, "Identificador HTML duplicado")
            self.ids.add(campos["id"])
        for campo in ("href","src"):
            if campo in campos:
                self.enlaces.append(campos[campo])

def verificar_enlaces(archivos):
    paginas = {}
    for ruta, contenido in archivos.items():
        if ruta.endswith(".html"):
            pagina = Pagina()
            pagina.feed(contenido)
            pagina.close()
            paginas[ruta] = pagina
    for ruta, pagina in paginas.items():
        for enlace in pagina.enlaces:
            if enlace.startswith(("https://", "mailto:")):
                continue
            url = urljoin(BASE+ruta, enlace)
            exigir(url.startswith(BASE), "Enlace fuera del sitio en "+ruta)
            destino = urlsplit(url[len(BASE):])
            clave = destino.path or "index.html"
            exigir(clave in archivos, "Destino ausente en "+ruta+" "+enlace)
            if destino.fragment:
                exigir(clave in paginas and destino.fragment in paginas[clave].ids, "Ancla ausente en "+ruta+" "+enlace)
    exigir("ayuda" in paginas["index.html"].ids, "Falta la sección de soporte")

def revisar_salida():
    exigir(not SALIDA.is_symlink(), "La salida no puede ser un enlace simbólico")
    permitidos = set(ARCHIVOS) | {"c"}
    for p in SALIDA.rglob("*"):
        exigir(not p.is_symlink() and p.relative_to(SALIDA).as_posix() in permitidos, "Fichero ajeno en publicar/ "+str(p))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comprobar", action="store_true", help="Comprueba los archivos sin escribir")
    args = parser.parse_args()
    archivos = generar(json.loads((RAIZ / "datos.json").read_text(encoding="utf-8")))
    revisar_salida()
    if not args.comprobar:
        (SALIDA / "c").mkdir(parents=True, exist_ok=True)
        for ruta, contenido in archivos.items():
            (SALIDA / ruta).write_text(contenido, encoding="utf-8")
    for ruta, contenido in archivos.items():
        exigir((SALIDA/ruta).read_bytes() == contenido.encode(), "Salida desactualizada en "+ruta)
    print(f"Verificados {len(archivos)} archivos, enlaces internos, anclas, correo y marcadores en {SALIDA}.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as error:
        raise SystemExit(f"Comprobación fallida. {error}")
