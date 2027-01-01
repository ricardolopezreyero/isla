// RLR · Isla La Encantada — Ricardo López Reyero
// Las capas del mundo, en orden de carga. Cada una vive en su archivo y exporta `monta(mundo)`;
// para cambiar algo de la isla se edita sólo su capa (y, si aplica, su modelo en modelos/). El contrato está en nucleo/capa.js.
// `sombra` dice cómo se mueve lo que da sombra (fija, mece, viva o no): de eso depende cada cuánto se redibuja (luz/sombras.js).
// `afuera` = nunca está dentro de un edificio con luz horneada, así que sus materiales no la calculan (se nota en la velocidad).
// `despues` = llega cuando ya se está caminando (segunda tanda): se arma y se compila escondida y aparece completa.
// El orden importa: una capa puede leer lo que ofrecen las de arriba (mundo.capas.<nombre>).
const lee = ruta => import(`./${ruta}`);
export const CAPAS = [
  { nombre: 'terreno', sombra: 'fija', afuera: true, texto: 'Levantando el volcán y las playas…', ruta: 'suelo/capa_terreno.js' },
  { nombre: 'mar', sombra: 'no', afuera: true, texto: 'Llenando el mar…', ruta: 'mar/capa_mar.js' },
  { nombre: 'edificios', sombra: 'fija', texto: 'Construyendo villas, hotel y restaurante…', ruta: 'edificios/capa_edificios.js' },
  { nombre: 'caminos', sombra: 'fija', texto: 'Tendiendo calles y encendiendo faroles…', ruta: 'suelo/capa_caminos.js' },
  { nombre: 'playa', sombra: 'fija', texto: 'Acomodando palapas y camastros…', ruta: 'suelo/capa_playa.js' },
  { nombre: 'botones', sombra: 'no', texto: 'Poniendo los apagadores…', ruta: 'objetos/capa_botones.js' },
  { nombre: 'portales', sombra: 'fija', texto: 'Colgando los mapas gigantes…', ruta: 'objetos/capa_portales.js' },
  { nombre: 'luces', sombra: 'no', texto: 'Encendiendo las luces…', ruta: 'luz/capa_luces.js' },
  { nombre: 'arena', sombra: 'no', afuera: true, texto: 'Dejando huellas en la orilla…', ruta: 'suelo/capa_arena.js' },
  { nombre: 'arte', sombra: 'fija', texto: 'Colgando la colección…', ruta: 'objetos/capa_arte.js' },
  { nombre: 'cuevas', sombra: 'fija', afuera: true, texto: 'Tallando la roca…', ruta: 'edificios/capa_cuevas.js' },
  { nombre: 'rocas', sombra: 'fija', afuera: true, texto: 'Acomodando rocas en la orilla…', ruta: 'suelo/capa_rocas.js' },
  { nombre: 'arrecife', sombra: 'no', afuera: true, texto: 'Poblando el arrecife…', ruta: 'mar/capa_arrecife.js' },
  { nombre: 'espejos', sombra: 'no', texto: 'Puliendo los espejos…', ruta: 'luz/capa_espejos.js' },
  { nombre: 'vegetacion', sombra: 'mece', afuera: true, texto: 'Sembrando palmeras, selva y jardines…', ruta: 'naturaleza/capa_vegetacion.js' },
  { nombre: 'pasto', sombra: 'no', afuera: true, texto: 'Sembrando el pasto, hoja por hoja…', ruta: 'naturaleza/capa_pasto.js' },
  { nombre: 'casas', sombra: 'fija', afuera: true, texto: 'Subiendo las casas del árbol…', ruta: 'edificios/capa_casas.js' },
  { nombre: 'luminarias', sombra: 'no', afuera: true, texto: 'Encendiendo los faroles, uno por uno…', ruta: 'luz/capa_luminarias.js' },
  { nombre: 'objetos', sombra: 'no', texto: 'Poniendo las mesas y tendiendo las toallas…', ruta: 'objetos/capa_objetos.js' },
  { nombre: 'brisa', sombra: 'no', texto: 'Abriendo las celosías a la brisa…', ruta: 'edificios/capa_brisa.js' },
  { nombre: 'agua', sombra: 'no', texto: 'Abriendo las llaves del agua…', ruta: 'edificios/capa_agua.js' },
  { nombre: 'lejos', sombra: 'fija', despues: true, texto: '', ruta: 'edificios/capa_lejos.js' },
  { nombre: 'servicios', sombra: 'no', afuera: true, despues: true, texto: '', ruta: 'edificios/capa_servicios.js' },
  { nombre: 'gente', sombra: 'viva', despues: true, texto: 'Invitando a los huéspedes…', ruta: 'gente/capa_gente.js' },
  { nombre: 'fauna', sombra: 'viva', despues: true, texto: 'Soltando mariposas y pájaros…', ruta: 'naturaleza/capa_fauna.js' },
  { nombre: 'yo', sombra: 'viva', despues: true, texto: 'Preparando tu personaje…', ruta: 'gente/capa_yo.js' },
  { nombre: 'charla', sombra: 'no', despues: true, texto: 'Presentándote a los habitantes…', ruta: 'gente/capa_charla.js' },
  { nombre: 'rondas', sombra: 'no', despues: true, texto: '', ruta: 'gente/capa_rondas.js' },
  { nombre: 'entre_ellos', sombra: 'no', despues: true, texto: '', ruta: 'gente/capa_entre_ellos.js' },
  { nombre: 'sonido', sombra: 'no', despues: true, texto: 'Afinando el sonido de la isla…', ruta: 'sonido/capa_sonido.js' },
  { nombre: 'bebidas', sombra: 'no', despues: true, texto: '', ruta: 'objetos/capa_bebidas.js' },
  { nombre: 'usos', sombra: 'no', despues: true, texto: 'Dejando todo listo para usarse…', ruta: 'objetos/capa_usos.js' },
  { nombre: 'tienda', sombra: 'no', despues: true, texto: '', ruta: 'objetos/capa_tienda.js' },
  { nombre: 'platillos', sombra: 'no', despues: true, texto: '', ruta: 'objetos/capa_platillos.js' },
  { nombre: 'llamadas', sombra: 'no', despues: true, texto: '', ruta: 'gente/capa_llamadas.js' },
  { nombre: 'vanos', sombra: 'no', despues: true, texto: '', ruta: 'objetos/capa_vanos.js' },
  { nombre: 'frutales', sombra: 'no', afuera: true, despues: true, texto: '', ruta: 'naturaleza/capa_frutales.js' },
  { nombre: 'buceo', sombra: 'no', despues: true, texto: '', ruta: 'mar/capa_buceo.js' },
  { nombre: 'visitantes', sombra: 'no', despues: true, texto: '', ruta: 'social/capa_visitantes.js' },
].map(c => ({ ...c, carga: () => lee(c.ruta) }));
