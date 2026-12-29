// RLR · Isla La Encantada — Ricardo López Reyero
// El arrecife de la isla: junta las piezas de esta carpeta y las pone a vivir. Quién vive aquí: especies.js. Dónde: sitios.js.
//   dibujo_peces.js pinta los peces · peces.js los mueve · corales.js e invertebrados.js arman lo del fondo · jardin.js lo siembra
//   delfines.js · material_arrecife.js la luz        La versión anterior está en archivo/web/mar/capa_arrecife_v1.js
// Cuánto se dibuja según el equipo: la columna `mar` de nucleo/ajustes.js. Lejos del agua todo esto se apaga.
import * as THREE from 'three';
import { altura } from '../nucleo/datos.js';
import { SITIOS, mapaArrecife } from './sitios.js';
import { censoDelMar } from './especies.js';
import { creaJardin, suelo } from './jardin.js';
import { creaPeces, especie } from './peces.js';
import { creaDelfines } from './delfines.js';

const _RLR = 'Ricardo López Reyero';

/** Los grandes bancos con nombre de cada sitio, ya con su lugar en el mundo. */
function bancosDe(s) {
  return s.bancos.map(([esp, modo, b]) => {
    const x = s.e + (b.dx || 0), z = -(s.n + (b.dn || 0)), h = altura(x, -z), piso = modo === 'nube' || modo === 'posado' ? suelo(x, z) : h + 0.35, y = b.prof ? -b.prof : b.sup ? -b.sup : piso + b.sobre;
    return { ...b, esp, modo, x, z, y: Math.max(h + 0.05, modo === 'posado' ? y : Math.min(-0.3 - (especie(esp).largo || 1) * especie(esp).talla[1] * 0.15, y)), alto: b.columna ? Math.max(1.5, -h - b.columna) : b.alto, suelo };
  });
}

export async function monta(mundo) {
  const { camara, jugador, calidad } = mundo, mar = mundo.capas.mar, ajuste = calidad.mar, mapa = mapaArrecife(calidad.nombre === 'baja' ? 512 : 1024);
  mar?.ponArrecife?.(mapa);
  const jardin = creaJardin(mundo, ajuste), peces = creaPeces(mundo, ajuste), delfines = creaDelfines(mundo, peces.laminas.grandes);
  jugador.suelos.push(jardin.piso);
  const sitios = SITIOS.map(s => ({ ...s, prof: Math.round(-altura(s.e, s.n) * 10) / 10 })), grandes = SITIOS.flatMap(bancosDe);

  // Sonido: quien monte el audio lee estas fuentes (la posición de los delfines está viva)
  const fuentes = [...sitios.map(s => ({ pos: new THREE.Vector3(s.e, -s.prof * 0.6, -s.n), tipo: 'arrecife', radio: s.radio + 25, vol: 0.5 })), ...delfines.centros.map(pos => ({ pos, tipo: 'delfines', radio: 320, vol: 0.7 }))];

  // Letrero discreto: avisa al empezar a nadar, al llegar a un sitio, y presenta a cada especie la primera vez que la ves de cerca
  let letrero = null, tLetrero = 0, sitioActual = null, yaNado = false, espera = 0;
  const raiz = document.getElementById('ui'), tactil = matchMedia('(pointer: coarse)').matches, vistas = new Set(), total = censoDelMar().length;
  if (raiz && mundo.q.get('ui') !== '0' && !mundo.q.has('captura')) {
    letrero = document.createElement('div');
    letrero.style.cssText = 'position:fixed;left:50%;bottom:17%;transform:translateX(-50%);max-width:86vw;padding:.7em 1.3em;border-radius:999px;background:rgba(8,32,44,.55);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#f4fbfb;font:500 15px/1.35 system-ui,sans-serif;letter-spacing:.02em;text-align:center;pointer-events:none;opacity:0;transition:opacity .8s;z-index:5;text-shadow:0 1px 6px rgba(0,0,0,.4)';
    raiz.append(letrero);
  }
  const dice = (html, seg = 6) => { letrero.innerHTML = html; letrero.style.opacity = '1'; tLetrero = seg; };
  /** El animal nuevo más cercano que tienes enfrente. */
  function presenta(cam) {
    let mejor = null, dm = 7; camara.getWorldDirection(frente);
    for (const b of lista) { const e = especie(b.esp), id = e.de || b.esp, x = b.x - cam.x, y = b.y - cam.y, z = b.z - cam.z, d = Math.hypot(x, y, z); if (vistas.has(id) || b.modo === 'ronda' || b.modo === 'banco' || d > 2.5 + e.talla[1] * 6 || d >= dm || (x * frente.x + y * frente.y + z * frente.z) < d * 0.9) continue; mejor = b; dm = d; }
    if (!mejor) return; const e = especie(mejor.esp); vistas.add(e.de || mejor.esp); dice(`<b>${e.nombre[0].toUpperCase()}${e.nombre.slice(1)}</b> · <i>${e.cient}</i> · ${vistas.size} de ${total}`, 4.5);
  }

  const lista = [], burbujas = [], frente = new THREE.Vector3(), orden = (a, b) => a.d - b.d;
  function reparte(vista) {
    const p = camara.position; lista.length = burbujas.length = 0;
    if (p.y < 0.4) {
      camara.getWorldDirection(frente);
      const mete = b => { const x = b.x - p.x, z = b.z - p.z, R = (b.r1 || b.radio || 0) + 3; b.d = Math.hypot(x, z) - R; if (b.d < ajuste.radio + (b.lejos || 6) && (b.d < 6 || x * frente.x + z * frente.z > -R - 4)) lista.push(b); };
      for (const b of grandes) mete(b);
      for (const c of vista) { for (const b of c.bancos) mete(b); if (c.burbuja && c.n > 40 && burbujas.length < 14 && (c.ci * 7 + c.cj * 3 & 3) === 0) burbujas.push(c.burbuja); }
      lista.sort(orden);
    }
    peces.pon(lista, p); mar?.submarino?.ponBurbujas(burbujas);
  }

  return {
    sitios: sitios.map(s => ({ nombre: s.nombre, e: s.e, n: s.n, prof: s.prof, nota: s.nota, radio: s.radio })), especies: censoDelMar(), fuentes, jardin, peces, delfines, vistas,
    desmonta() { jardin.desmonta(); peces.desmonta(); mar?.ponArrecife?.(vacio()); mapa.dispose(); mar?.submarino?.ponBurbujas([]); letrero?.remove(); },
    actualiza(dt, t) {
      const cam = camara.position, vista = jardin.refresca(camara, mundo.q.has('captura'));
      if (vista) reparte(vista);
      delfines.actualiza(dt, t);
      if (!letrero) return;
      if (tLetrero > 0) { tLetrero -= dt; if (tLetrero <= 0) letrero.style.opacity = '0'; }
      if ((espera -= dt) > 0) return; espera = 0.5;
      if (jugador.nadando && !yaNado && (jugador.activo || document.pointerLockElement)) { yaNado = true; dice(tactil ? 'Estás nadando · mira hacia abajo y avanza para sumergirte' : 'Estás nadando · mira hacia abajo y avanza para sumergirte · <b>Espacio</b> sube · <b>C</b> baja · <b>Shift</b> aletea fuerte', 9); }
      let s = null; if (jugador.nadando || jugador.sumergido) for (const x of sitios) if (Math.hypot(cam.x - x.e, -cam.z - x.n) < x.radio * 0.8) { s = x; break; }
      if (s !== sitioActual) { sitioActual = s; if (s && yaNado && tLetrero < 6.5) return dice(`<b>${s.nombre}</b> · ${s.nota}`, 6); }
      if (jugador.sumergido && tLetrero <= 0) presenta(cam);
    },
  };
}
const vacio = () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; };
export { _RLR };
