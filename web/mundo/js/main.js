// RLR · Isla La Encantada — Ricardo López Reyero
// Arranque del mundo caminable. Cada parte del mundo es una «capa» (un archivo en js/capas.js):
// si se cambia una, las demás no se tocan. Parámetros útiles en la dirección:
//   ?hora=18.5  ?lugar=playa  ?pos=e,n,rumbo  ?cam=e,n,h,rumbo,inclinación  ?calidad=alta|media|baja  ?ui=0
import * as THREE from 'three';
import { cargaDatos, D, altura } from './datos.js';
import { Ambiente } from './cielo.js';
import { Jugador } from './jugador.js';
import { Colisiones } from './colisiones.js';
import { CAPAS } from './capas.js';
import { montaUI } from './ui.js';
import { LUGARES } from './lugares.js';
import { Revelado } from './revelado.js';
import { instala as instalaTechos, techos } from './techos.js';

const q = new URLSearchParams(location.search);
const movil = matchMedia('(pointer: coarse)').matches;
const CALIDADES = {
  alta: { nombre: 'alta', sombras: 4096, radioSombra: 130, dpr: 1.6, revelado: true, veg: 1.0, gente: 190 },
  media: { nombre: 'media', sombras: 2048, radioSombra: 110, dpr: 1.3, revelado: true, veg: 0.75, gente: 140 },
  baja: { nombre: 'baja', sombras: 1024, radioSombra: 80, dpr: 1, veg: 0.5, gente: 70 },
};
const calidad = CALIDADES[q.get('calidad') || localStorage.getItem('isla-calidad') || (movil ? 'baja' : 'alta')] || CALIDADES.alta;

const estado = document.getElementById('estado');
const barra = document.getElementById('barra');
const avance = (txt, f) => { if (estado) estado.textContent = txt; if (barra) barra.style.width = Math.round(f * 100) + '%'; };

async function inicia() {
  avance('Leyendo el plano de la isla…', 0.05);
  await cargaDatos();
  if (!q.has('sintechos')) instalaTechos();                 // el cielo no alumbra bajo techo (va antes de crear materiales)

  const lienzo = document.getElementById('lienzo');
  const conRevelado = !!calidad.revelado && !q.has('sinrevelado');
  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: !conRevelado, powerPreference: 'high-performance', reversedDepthBuffer: true, preserveDrawingBuffer: q.has('captura') });
  renderer.setPixelRatio(Math.min(devicePixelRatio, calidad.dpr));
  renderer.setSize(innerWidth, innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.info.autoReset = false;                          // un cuadro son varias pasadas: se cuentan juntas
  renderer.shadowMap.enabled = calidad.sombras > 0;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const escena = new THREE.Scene();
  const camara = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.15, 60000);
  const amb = new Ambiente(escena, renderer, calidad);
  const colisiones = new Colisiones();
  const jugador = new Jugador(camara, lienzo, colisiones);
  // interacciones: cosas que se accionan con E / toque cuando el caminante está cerca ({ pos:Vector3, radio, texto, accion() })
  const mundo = { THREE, escena, camara, renderer, amb, jugador, colisiones, calidad, D, altura, q, capas: {}, reloj: { t: 0, dt: 0 }, interacciones: [] };
  mundo.techos = techos(calidad.nombre);                    // otra capa puede sumar los suyos: mundo.techos.agrega(volumen, e, n, h, mira)
  window.mundo = mundo;

  // Capas del mundo, una por una y aisladas: si una falla, el resto sigue
  // Para probar una parte: ?solo=terreno,mar,arrecife carga sólo esas capas; ?sin=vegetacion,gente quita algunas
  const solo = q.get('solo')?.split(','), sin = q.get('sin')?.split(',') || [];
  for (let i = 0; i < CAPAS.length; i++) {
    const { nombre, texto, carga } = CAPAS[i];
    if ((solo && !solo.includes(nombre)) || sin.includes(nombre)) continue;
    avance(texto, 0.1 + 0.85 * i / CAPAS.length);
    try {
      const mod = await carga();
      mundo.capas[nombre] = await mod.monta(mundo);
    } catch (err) {
      console.error(`[capa ${nombre}]`, err);
    }
    await new Promise(r => setTimeout(r, 0));
  }
  colisiones.construye();

  // Dónde aparece el caminante
  if (q.has('hora')) amb.fijaHora(parseFloat(q.get('hora')));
  // Lugares secretos que aportan las capas (casas del árbol…): no salen en el mapa, pero se llega con ?lugar=<id>
  for (const capa of Object.values(mundo.capas)) for (const s of capa?.sitios || []) if (s?.id && Number.isFinite(s.e) && !LUGARES.some(l => l.id === s.id)) LUGARES.push({ id: s.id, nombre: s.nombre || s.id, secreto: true, punto: () => s });
  const lugar = LUGARES.find(l => l.id === q.get('lugar')) || LUGARES[0];
  const pos = q.get('pos')?.split(',').map(Number);
  if (pos) jugador.coloca(pos[0], pos[1], pos[2] || 0);
  else { const p = lugar.punto(); jugador.coloca(p.e, p.n, p.rumbo, undefined, p.alto); }
  const cam = q.get('cam')?.split(',').map(Number);
  if (cam) {
    jugador.libre = true;
    jugador.pos.set(cam[0], cam[2], -cam[1]);
    jugador.rumbo = THREE.MathUtils.degToRad(cam[3] || 0);
    jugador.incl = THREE.MathUtils.degToRad(cam[4] || 0);
    if (cam[5]) { camara.fov = cam[5]; camara.updateProjectionMatrix(); }
    jugador._camara(true);
  }

  const ui = montaUI(mundo);
  addEventListener('resize', () => {
    camara.aspect = innerWidth / innerHeight; camara.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });

  const revelado = conRevelado ? new Revelado(renderer, camara, q) : null;
  mundo.revelado = revelado;
  let ojo = 1;
  const reloj = new THREE.Timer();
  let cuadros = 0, lento = 1 / 60;
  const capas = Object.values(mundo.capas).filter(c => c && c.actualiza);
  function cuadro() {
    reloj.update(); renderer.info.reset();
    const dt = Math.min(reloj.getDelta(), 0.1);
    mundo.reloj.dt = dt; mundo.reloj.t += dt;
    jugador.actualiza(dt);
    amb.actualiza(camara.position, mundo.reloj.t);
    mundo.techos.actualiza(dt, camara.position);
    for (const c of capas) {                                // si una capa truena, se avisa y se detiene ella sola; el mundo sigue
      if (c._rota > 5) continue;
      try { c.actualiza(dt, mundo.reloj.t); } catch (err) { c._rota = (c._rota || 0) + 1; console.error('[capa]', err); }
    }
    ui.actualiza(dt);
    if (revelado) revelado.dibuja(escena, camara, amb, mundo.reloj.t, dt);
    else {                                                  // sin revelado (calidad baja): el ojo se abre bajo techo a partir de cuánto cielo llega
      const meta = 1 + (Math.min(2.7, 1 / Math.sqrt(mundo.techos.claridad(camara.position) ** 1.6)) - 1) * (1 - 0.75 * (amb.noche ?? 0)), base = renderer.toneMappingExposure;
      ojo += (meta - ojo) * (1 - Math.exp(-dt * 2.2)); renderer.toneMappingExposure = base * ojo;
      renderer.render(escena, camara); renderer.toneMappingExposure = base;
    }
    if (++cuadros === 3) { document.body.classList.add('listo'); window.__listo = true; }
    // Calidad adaptable: si el equipo no sostiene ~30 cuadros por segundo, baja la resolución poco a poco
    lento = lento * 0.97 + dt * 0.03;
    if (cuadros > 120 && cuadros % 90 === 0 && !q.has('captura')) {
      const pr = renderer.getPixelRatio();
      if (lento > 1 / 27 && pr > 0.7) renderer.setPixelRatio(Math.max(0.7, pr - 0.25));
      else if (lento < 1 / 50 && pr < Math.min(devicePixelRatio, calidad.dpr)) renderer.setPixelRatio(Math.min(devicePixelRatio, calidad.dpr, pr + 0.25));
    }
  }
  renderer.setAnimationLoop(cuadro);
  avance('Listo', 1);
}

inicia().catch(err => { console.error(err); avance('No se pudo cargar el mundo: ' + err.message, 1); window.__error = String(err); });
