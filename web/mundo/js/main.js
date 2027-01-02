// RLR · Isla La Encantada — Ricardo López Reyero
// Arranque del mundo caminable. Aquí sólo se arma y se echa a andar: cada parte del mundo es una capa (lista en capas.js,
// contrato en nucleo/capa.js), los pesos por calidad están en nucleo/ajustes.js y dónde va cada edificio en data/mundo.json.
//   ?hora=18.5  ?lugar=playa  ?pos=e,n,rumbo  ?cam=e,n,h,rumbo,inclinación  ?calidad=alta|media|baja  ?ui=0
//   ?llegada=1 (repite la entrada de la primera vez) o 0   ?sitio=0 (no recuerda ni usa dónde se quedó)
//   ?nubes=0|1|2 (sin nubes, ligeras, finas)   ?solo=terreno,mar   ?sin=vegetacion,gente   ?panel=1 (ajustes en vivo, para trabajar)
import { adelantaResto, sueltaAdelanto } from './nucleo/red.js';
import * as THREE from 'three';
import { cargaDatos, D, altura } from './nucleo/datos.js';
import { eligeCalidad } from './nucleo/ajustes.js';
import { entraAlMundo, tropezo } from './nucleo/aparato.js';
import { surte } from './nucleo/alacena.js';
import { Montador } from './nucleo/capa.js';
import { Ambiente } from './luz/cielo.js';
import { Jugador } from './nucleo/jugador.js';
import { Colisiones } from './nucleo/colisiones.js';
import { CAPAS } from './capas.js';
import { montaUI } from './interfaz/ui.js';
import { creaControl } from './nucleo/control.js';
import { estados } from './nucleo/estados.js';
import { comparte } from './nucleo/compartido.js';
import { audio } from './nucleo/audio.js';
import { LUGARES } from './nucleo/lugares.js';
import { comienzo, regresa, asienta, recuerda } from './nucleo/sitio.js';
import { avance, cifras, abre as abrePantalla } from './interfaz/pantalla.js';
import { instalaViaje } from './interfaz/viaje.js';
import { llegada, tocaLlegada } from './interfaz/llegada.js';
import { Revelado } from './luz/revelado.js';
import { Sombras } from './luz/sombras.js';
import { instala as instalaTechos, techos } from './luz/techos.js';
import { instalaSombraNubes } from './luz/nubes.js';
import { instalaCopas } from './luz/luminarias.js';
import { alVuelo, preparaCarga, estrena, estrenaPorPartes, texturasListas, abreTelon } from './nucleo/carga.js';
import { Horneada } from './luz/horneada.js';
import { instalaTono, EXPOSICION_BAJA } from './luz/tono.js';
import { aceptado, queAcepto } from './nucleo/acuerdo.js';

const q = new URLSearchParams(location.search), calidad = eligeCalidad(q);
if (queAcepto() && !aceptado() && !q.has('captura')) location.replace('/?sigue=' + encodeURIComponent(location.pathname + location.search));      // cambiaron los términos o el aviso: se vuelve a preguntar en la puerta

function creaRenderer(conRevelado) {
  const r = new THREE.WebGLRenderer({ canvas: document.getElementById('lienzo'), antialias: !conRevelado, powerPreference: 'high-performance', reversedDepthBuffer: true, preserveDrawingBuffer: q.has('captura') });
  r.setPixelRatio(Math.min(devicePixelRatio, calidad.dpr));
  r.setSize(innerWidth, innerHeight);
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.toneMapping = THREE.CustomToneMapping;                  // el tono de la isla (luz/tono.js), el mismo que aplica el revelado
  r.info.autoReset = false;                                 // un cuadro son varias pasadas: se cuentan juntas
  r.shadowMap.enabled = calidad.sombras > 0;
  r.shadowMap.type = THREE.PCFShadowMap;
  return r;
}

/** Monta una tanda de capas, una por una y aisladas: si una falla, el resto sigue. */
async function montaCapas(montador, segunda = false) {
  const solo = q.get('solo')?.split(','), sin = q.get('sin')?.split(',') || [], tanda = CAPAS.filter(c => !!c.despues === segunda);
  for (const [i, ficha] of tanda.entries()) {
    if ((solo && !solo.includes(ficha.nombre)) || sin.includes(ficha.nombre)) continue;
    if (!segunda) avance(ficha.texto, 0.1 + 0.75 * i / tanda.length);
    await montador.monta(ficha);
    await new Promise(r => setTimeout(r, 0));
  }
}

const CERCA = 780;                                          // metros a la redonda que deben estar puestos al abrir el telón
/** ¿Ese punto del mapa queda cerca de donde se aparece? Lo cercano se carga antes de entrar; lo demás, enseguida. */
function zonaDeLlegada() {
  const p = comienzo(q);
  return (e, n) => Math.hypot(e - p.e, n - p.n) < CERCA;
}

/** Dónde aparece el caminante: ?cam (cámara libre), ?pos, ?lugar, donde se quedó la última vez o el muelle de llegada (nucleo/sitio.js). */
function colocaCaminante({ capas, jugador, camara }) {
  // Lugares que aportan las capas: no salen en el mapa, pero se llega con ?lugar=<id>
  for (const capa of Object.values(capas)) for (const s of capa?.sitios || []) if (s?.id && Number.isFinite(s.e) && !LUGARES.some(l => l.id === s.id)) LUGARES.push({ id: s.id, nombre: s.nombre || s.id, secreto: true, punto: () => s });
  const pos = q.get('pos')?.split(',').map(Number), cam = q.get('cam')?.split(',').map(Number);
  if (pos) jugador.coloca(pos[0], pos[1], pos[2] || 0);
  else if (comienzo(q).de === 'guardado') regresa(jugador, comienzo(q));
  else { const p = (LUGARES.find(l => l.id === q.get('lugar')) || LUGARES[0]).punto(); jugador.coloca(p.e, p.n, p.rumbo, p.h, p.alto); }
  if (cam) {
    jugador.libre = true;
    jugador.pos.set(cam[0], cam[2], -cam[1]);
    jugador.rumbo = THREE.MathUtils.degToRad(cam[3] || 0);
    jugador.incl = THREE.MathUtils.degToRad(cam[4] || 0);
    if (cam[5]) { camara.fov = cam[5]; camara.updateProjectionMatrix(); }
    jugador._camara(true);
  }
}

async function inicia() {
  avance('Leyendo el plano de la isla…', 0.05);
  const datos = cargaDatos(); audio();                      // la salida de sonido se pide aquí, mientras baja el plano: después congelaría el paseo
  await datos; cifras(D);
  instalaTono(); if (calidad.nubes) instalaSombraNubes(); if (!q.has('sintechos')) instalaTechos(); if (!q.has('sincopas')) instalaCopas();                 // el cielo no alumbra bajo techo (va antes de crear materiales)

  const conRevelado = calidad.revelado && !q.has('sinrevelado'), renderer = creaRenderer(conRevelado), lienzo = renderer.domElement;
  const vuela = tocaLlegada(q, comienzo(q)); alVuelo(renderer, vuela);
  const raiz = new THREE.Scene(), camara = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.15, 60000);
  const amb = new Ambiente(raiz, renderer, calidad, q.has('captura')), colisiones = new Colisiones(), jugador = new Jugador(camara, lienzo, colisiones);
  // El mundo: lo que toda capa recibe. `raiz` = la escena completa; `escena` = lo mismo aquí, y en cada capa su propio grupo.
  // interacciones: cosas que se accionan con E / toque cuando el caminante está cerca ({ pos:Vector3, radio, texto, accion() })
  const mundo = { THREE, raiz, escena: raiz, camara, renderer, amb, jugador, colisiones, calidad, D, altura, q, capas: {}, reloj: { t: 0, dt: 0 }, interacciones: [], revelado: null, cerca: zonaDeLlegada(), comienzo: comienzo(q), vuela };
  mundo.techos = techos(calidad.nombre);                    // otra capa puede sumar los suyos: mundo.techos.agrega(volumen, e, n, h, mira)
  if (!q.has('sinhorno')) mundo.horno = mundo.techos.horno = new Horneada(renderer, calidad.nombre);   // la luz ya calculada de cada edificio
  mundo.revelado = conRevelado ? new Revelado(renderer, camara, q) : null; mundo.estrena = estrena; instalaViaje(mundo);
  await preparaCarga(mundo);
  estados.abre(q); mundo.estados = estados;                 // cómo quedó cada llave, apagador y lámpara
  const montador = mundo.montador = new Montador(mundo, CAPAS);
  mundo.cuadro = 0; mundo.sombras = new Sombras(mundo);     // el mapa de sombras se redibuja por partes, sólo lo que cambió
  colisiones.recuerda = q.has('panel');
  window.mundo = mundo;

  await montaCapas(montador);
  colisiones.construye();
  if (q.has('hora')) amb.fijaHora(parseFloat(q.get('hora'))); else if (Number.isFinite(mundo.comienzo.hora)) amb.fijaHora(mundo.comienzo.hora);
  colocaCaminante(mundo);

  const ui = montaUI(mundo), control = creaControl(mundo);
  addEventListener('resize', () => {
    camara.aspect = innerWidth / innerHeight; camara.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });

  const { revelado } = mundo;
  let ojo = 1, cuadros = 0, lento = 1 / 60, cansado = 0, entrada = null;
  const reloj = new THREE.Timer();

  /** Un cuadro del mundo. Las pruebas lo llaman a mano (mundo.paso) para que cada captura salga idéntica. */
  const paso = mundo.paso = dt => {
    renderer.info.reset(); mundo.cuadro++;
    mundo.reloj.dt = dt; const t = mundo.reloj.t += dt;
    control.actualiza(dt); jugador.actualiza(dt); entrada?.actualiza(dt); mundo.viaje.actualiza(dt);
    amb.actualiza(camara.position, t);
    mundo.techos.actualiza(dt, camara.position);
    montador.actualiza(dt, t);
    ui.actualiza(dt);
    if (mundo.ciego) return;                                // al abrir: todo en su lugar, sin dibujarlo todavía
    if (revelado) { mundo.capas.espejos?.dibuja(dt); revelado.dibuja(raiz, camara, amb, t, dt); }      // los reflejos, primero
    else {                                                  // sin revelado (calidad baja): el ojo se abre bajo techo a partir de cuánto cielo llega
      const meta = 1 + (Math.min(1.7, 1 / Math.sqrt(mundo.techos.claridad(camara.position) ** 1.2)) - 1) * (1 - 0.75 * (amb.noche ?? 0)), base = renderer.toneMappingExposure;
      ojo += (meta - ojo) * (1 - Math.exp(-dt * 2.2)); renderer.toneMappingExposure = base * ojo * EXPOSICION_BAJA;
      mundo.capas.espejos?.dibuja(dt); renderer.render(raiz, camara); renderer.toneMappingExposure = base;
    }
    cuadros++; mundo.trasCuadro?.();                        // quien quiera copiar lo que se ve (interfaz/comparte.js), aquí mismo: un momento después ya no está
  };
  /** Una foto de lo que se ve ahora, con más nitidez que la pantalla (`largo`: puntos del lado mayor). Devuelve un canvas aparte y deja todo como estaba. */
  mundo.retrato = largo => {
    const pr = renderer.getPixelRatio(), tope = Math.min(renderer.capabilities.maxTextureSize, 4096), k = Math.max(pr, Math.min(tope, largo) / Math.max(innerWidth, innerHeight)), foto = document.createElement('canvas'), ajena = mundo.trasCuadro;
    const toma = nitidez => { mundo.trasCuadro = () => { foto.width = lienzo.width; foto.height = lienzo.height; foto.getContext('2d').drawImage(lienzo, 0, 0); }; if (nitidez !== renderer.getPixelRatio()) renderer.setPixelRatio(nitidez); paso(0); };
    try { toma(k); if (renderer.getContext().isContextLost()) throw new Error('la gráfica no pudo'); } finally { mundo.trasCuadro = null; if (renderer.getPixelRatio() !== pr) { renderer.setPixelRatio(pr); paso(0); } mundo.trasCuadro = ajena; } return foto;
  };
  const cuadro = () => {
    reloj.update(); const dt = Math.min(reloj.getDelta(), 0.1);
    paso(dt);
    // Calidad adaptable: si el equipo no sostiene ~30 cuadros por segundo, baja la nitidez poco a poco
    lento = lento * 0.97 + dt * 0.03;
    if (cuadros > 120 && cuadros % 90 === 0 && !q.has('captura')) {
      const pr = renderer.getPixelRatio();
      if (lento > 1 / 27 && pr > 0.7) renderer.setPixelRatio(Math.max(0.7, pr - 0.25));
      else if (lento > 1 / 22 && window.__completo && !document.hidden && ++cansado > 6) tropezo();      // ni así: la próxima visita, una calidad menos (nucleo/aparato.js)
      else if (lento < 1 / 50 && pr < Math.min(devicePixelRatio, calidad.dpr)) renderer.setPixelRatio(Math.min(devicePixelRatio, calidad.dpr, pr + 0.25));
    }
  };
  mundo.corre = si => renderer.setAnimationLoop(si ? cuadro : null);

  // Antes de abrir el telón: compilar lo que se tiene enfrente y luego lo demás (en paralelo, en la tarjeta), y dar una vuelta completa a escondidas,
  // para que la gráfica reciba ahora los modelos y texturas de alrededor y no cuando el visitante voltee a verlos. En la primera visita la gráfica
  // tarda medio minuto en hacer los ~160 programas: a los 6 segundos se abre y lo que falte aparece solo. Las capturas sí esperan a todo.
  // ?telon=0 obliga a abrir de inmediato, como en la visita más lenta: así lo revisa pruebas/telon.cjs.
  avance('Encendiendo el atardecer…', 0.9);
  window.__puesto = true;                                   // ya no falta nada por bajar para entrar: el vigilante de index.html descansa
  mundo.ciego = true; paso(0); mundo.ciego = false;
  const [porPartes] = await Promise.all([estrenaPorPartes(raiz, q.has('telon') ? +q.get('telon') : q.has('captura') ? Infinity : 6), texturasListas(8)]); mundo.alAbrir = porPartes.faltan;
  const rumbo = jugador.rumbo;
  for (let k = 1; k <= 8; k++) { jugador.rumbo = rumbo + k * Math.PI / 4; paso(0); avance('Encendiendo el atardecer…', 0.9 + k / 80); await new Promise(r => setTimeout(r, 0)); }
  jugador.rumbo = rumbo; paso(0);
  abreTelon(); mundo.corre(true);
  if (mundo.vuela) entrada = mundo.entrada = llegada(mundo);
  avance('Listo', 1); abrePantalla(q.has('captura') || (navigator.webdriver && !entrada)); window.__listo = true; adelantaResto(); entraAlMundo();

  // Segunda tanda, ya caminando (y ya que se llegó: el vuelo va sin tropiezos): cada capa se arma escondida, compila y aparece
  if (entrada) { await entrada.termina; entrada = null; ui.ponHora?.(amb.hora); } mundo.recibe?.llego(); recuerda(mundo);
  await porPartes.listo;                                    // primero lo de aquí cerca que haya quedado escondido
  await montaCapas(montador, true); colisiones.construye(); asienta(mundo); window.__completo = true; sueltaAdelanto(); comparte(mundo); if (!q.has('captura')) surte(calidad.nombre, () => lento < 1 / 28);      // lo que más se usa se va quedando en el aparato
  if (q.has('panel')) import('./desarrollo/panel.js').then(m => m.montaPanel(mundo)).catch(err => console.error('[panel]', err));
}

inicia().catch(err => { console.error(err); avance('No se pudo cargar el mundo: ' + err.message, 1); window.__error = String(err); });
