// Solo las acciones disponibles en esta versión de la app.
const TEXTS = {
  es: {
    registro: ['Anota en un registro', 'Abre el registro y confirma en la app lo que quieres anotar.'],
    temporizador: ['Pon en marcha un temporizador', 'Verás los pasos antes de empezar.'],
  },
  en: {
    titulo: 'Pendientes links', texto: 'The button to open the app appears for valid record and timer links.',
    abrir: 'Open in Pendientes', como: 'How to open a link',
    uno: 'Use a device with Pendientes installed.',
    dos: 'If you see the button, tap it and review the details in the app. If it is missing, ask for a supported link.',
    datos: 'The hosting provider receives the full link. Keep personal details out of it.', privacidad: 'Privacy',
    registro: ['Add to a record', 'Open the record and confirm the entry in the app.'],
    temporizador: ['Start a timer', 'Review the steps before you start.'],
  },
};
// Lo único que se pasa a la app: un identificador con esta forma exacta.
const ID = /^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}|x[0-9a-f]{1,16})$/;
const APP = { registro: ['registro', 'id'], temporizador: ['temporizador', 'id'] };

const put = (id, text) => { if (text) document.getElementById(id).textContent = text; };
// Una dirección demasiado larga o con algo que no se espera no abre nada.
const asked = new URLSearchParams(location.search.length <= 120 ? location.search : '');
const query = [...asked.keys()].every(name => name === 'a' || name === 'id') ? asked : new URLSearchParams();
// Un parámetro repetido podría leerse de dos maneras: no vale.
const one = name => (query.getAll(name).length === 1 ? query.get(name) : '');
const action = one('a');
const isSpanish = /^(es|ca|eu|gl|oc|an|ast)\b/i.test(navigator.language);
const texts = isSpanish ? TEXTS.es : TEXTS.en;
if (!isSpanish) {
  document.documentElement.lang = 'en';
  for (const id of ['titulo', 'texto', 'abrir', 'como', 'uno', 'dos', 'datos', 'privacidad']) put(id, texts[id]);
  document.getElementById('privacidad').href = '../privacy.html';
}
const id = one('id');
if (Object.hasOwn(APP, action) && ID.test(id)) {
  put('titulo', texts[action][0]); put('texto', texts[action][1]);
  const [page, name] = APP[action], link = document.getElementById('abrir');
  link.href = `pendientes://${page}?${name}=${id}`;
  link.hidden = false;
}
