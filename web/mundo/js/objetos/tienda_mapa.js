// RLR · Isla La Encantada — Ricardo López Reyero
// El mapa de Casa Marea: el plano de cada piso, dibujado con los mismos muebles que están puestos (anclas de herramientas/estudio/tienda_moda.py), así nunca dice algo que no está.
//   const mapa = creaMapa({ A, pisos, aqui, ir })      lo monta objetos/capa_tienda.js
//     pisos: [{ i, n: nombre, c: número corto, z }]    aqui() → { piso, x, y, rumbo } en metros del edificio, o null si uno está afuera    ir(piso, seccion | null) lleva a la persona
//     mapa.placas()  la malla con la placa de cada atril (una sola textura para los seis)      mapa.abre(piso)  la hoja: se toca una sección y ahí aparece uno      mapa.desmonta()
// El plano se ve con la entrada arriba. Prueba: herramientas/pruebas/compras.mjs
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const _RLR = 'Ricardo López Reyero', G = Math.PI / 180, AN = 30.6, AL = 20.4, CY = -2;      // los metros que caben en el plano y su centro
const C = { fondo: '#f4efe4', piso: '#fffdf7', muro: '#2b2622', mueble: '#d9cbb0', ropa: '#b9946a', agua: '#9fc9cf', espejo: '#6f9fb0', oro: '#a67c3a', tinta: '#2b2622', yo: '#c8452f' };
const LETRA = '"Didot", "Bodoni MT", Georgia, serif', FINA = 'system-ui, -apple-system, "Segoe UI", sans-serif';

export function creaMapa({ A, pisos, aqui, ir }) {
  const secciones = i => A.seccion.filter(s => s.piso === i), FONDO = { barra: 0.55, repisa: 0.42, mesa: 1, cajon: 0.5 };

  /** Dibuja el plano de un piso en un rectángulo del lienzo. `grande`: con nombres junto a cada punto (la placa); sin eso, sólo los puntos (la hoja, que pone los nombres en botones). */
  function pinta(c, i, x0, y0, an, al, grande) {
    const e = Math.min(an / AN, al / AL), px = x => x0 + an / 2 + x * e, py = y => y0 + al / 2 - (y - CY) * e, caja = (a, l, f, color, dy = 0) => { c.save(); c.translate(px(a.x), py(a.y)); c.rotate(-(a.rz || 0) * G); c.fillStyle = color; c.beginPath(); c.roundRect(-l / 2 * e, (-f / 2 - dy) * e, l * e, f * e, 0.08 * e); c.fill(); c.restore(); };
    const sala = A.cuarto.find(q => q.zona === 'moda' + i), en = a => a.piso === i; c.save(); c.fillStyle = C.fondo; c.fillRect(x0, y0, an, al);
    c.fillStyle = C.piso; c.strokeStyle = C.muro; c.lineWidth = 0.22 * e; c.beginPath(); c.rect(px(-sala.an), py(sala.y1), sala.an * 2 * e, (sala.y1 - sala.y0) * e); c.fill(); c.stroke();
    if (i === 0) { c.strokeStyle = C.agua; c.lineWidth = 0.34 * e; c.beginPath(); c.moveTo(px(-sala.an * 0.9), py(sala.y0)); c.lineTo(px(sala.an * 0.9), py(sala.y0)); c.stroke(); }
    for (const a of A.probador.filter(en)) { c.fillStyle = '#efe4d2'; c.strokeStyle = C.oro; c.lineWidth = 0.06 * e; c.beginPath(); c.roundRect(px(a.x - 0.72), py(a.y + 0.8), 1.44 * e, 1.6 * e, 0.1 * e); c.fill(); c.stroke(); }
    for (const a of (A.pasarela || []).filter(en)) { const r = (a.rz || 0) * G, m = { x: a.x - Math.sin(r) * a.largo / 2, y: a.y + Math.cos(r) * a.largo / 2, rz: a.rz }; caja(m, 1.9, a.largo + 0.5, '#e6d3a6'); }
    for (const a of A.ropa.filter(q => en(q) && !q.alta)) a.tipo === 'maniqui' ? (c.fillStyle = C.oro, c.beginPath(), c.arc(px(a.x), py(a.y), 0.2 * e, 0, 7), c.fill()) : caja(a, a.largo, Math.min(1.3, a.fondo || FONDO[a.tipo]), a.tipo === 'barra' ? C.ropa : C.mueble);
    for (const a of A.caja.filter(en)) caja(a, 2.2, 0.7, C.muro);
    const z = pisos[i].z; c.fillStyle = C.espejo; for (const a of A.espejo) if (a.z > z && a.z < z + 3.9) caja(a, a.ancho, 0.16, C.espejo);
    c.strokeStyle = C.muro; c.lineWidth = 0.05 * e; c.fillStyle = '#ece4d4'; c.beginPath(); c.arc(px(0), py(-4), 3.2 * e, 0, 7); c.fill(); c.stroke(); for (let k = 0; k < 24; k++) { const a = k * 15 * G; if (k * 15 > 50 && k * 15 < 130) continue; c.beginPath(); c.moveTo(px(Math.cos(a) * 1.3), py(-4 + Math.sin(a) * 1.3)); c.lineTo(px(Math.cos(a) * 3.2), py(-4 + Math.sin(a) * 3.2)); c.stroke(); }
    c.fillStyle = C.piso; c.beginPath(); c.arc(px(0), py(-4), 1.28 * e, 0, 7); c.fill(); c.stroke();
    if (grande) {
      c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = C.tinta; c.font = `600 ${0.55 * e}px ${FINA}`; c.fillText('ELEVADOR', px(0), py(-4));
      const puestos = []; secciones(i).forEach(s => {                                               // cada nombre, en el primer hueco libre alrededor de su punto
        const t = s.nombre, f = 0.74 * e; c.font = `600 ${f}px ${FINA}`; const w = c.measureText(t).width + f * 0.9, h = f * 1.5; let x = px(s.x), y = py(s.y), q = null;
        for (const [dx, dy] of [[0, 1.2], [0, -1.2], [0, 2.6], [0, -2.6], [0, 4], [0, -4]]) { const a = Math.max(x0 + 0.02 * an, Math.min(x0 + an * 0.98 - w, x + dx * f - w / 2)), b = y + dy * f - h / 2; if (!puestos.some(o => a < o[0] + o[2] && a + w > o[0] && b < o[1] + o[3] && b + h > o[1]) && b > y0 && b + h < y0 + al) { q = [a, b, w, h]; break; } } if (!q) return; puestos.push(q, [x - f / 2, y - f / 2, f, f]);
        c.fillStyle = C.oro; c.beginPath(); c.arc(x, y, 0.3 * e, 0, 7); c.fill(); c.fillStyle = '#fffdf7ee'; c.beginPath(); c.roundRect(...q, h / 2); c.fill(); c.strokeStyle = C.oro; c.lineWidth = 0.05 * e; c.stroke(); c.fillStyle = C.tinta; c.fillText(t, q[0] + w / 2, q[1] + h * 0.53);
      });
    }
    c.restore(); return { px, py, e };
  }

  /** Las seis placas de los atriles, en una sola malla y una sola lámina de 3 × 2. */
  function placas(fina = true) {
    const an = fina ? 1024 : 512, al = Math.round(an / 1.5), li = document.createElement('canvas'), pie = al * 0.115; li.width = an * 3; li.height = al * 2; const c = li.getContext('2d'), partes = [];
    for (const p of pisos) {
      const x = p.i % 3 * an, y = (p.i / 3 | 0) * al; c.fillStyle = C.fondo; c.fillRect(x, y, an, al); pinta(c, p.i, x + an * 0.01, y + pie, an * 0.98, al - pie * 1.12, true);
      c.fillStyle = C.tinta; c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = `400 ${pie * 0.56}px ${LETRA}`; c.fillText(p.n, x + an * 0.03, y + pie * 0.55); c.textAlign = 'right'; c.font = `600 ${pie * 0.34}px ${FINA}`; c.fillStyle = C.oro; c.fillText('Toca el mapa y te lleva', x + an * 0.97, y + pie * 0.55);
      const a = A.directorio.find(d => d.piso === p.i), r = a.rz * G, t = 42 * G, g = new THREE.PlaneGeometry(0.90, 0.60), uv = g.attributes.uv;      // la placa del atril va inclinada 42° y se lee desde su +Y
      for (let k = 0; k < uv.count; k++) uv.setXY(k, (p.i % 3 + uv.getX(k)) / 3, 1 - ((p.i / 3 | 0) + 1 - uv.getY(k)) / 2);
      g.applyMatrix4(new THREE.Matrix4().makeRotationX(t - Math.PI / 2)).applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI + r)).translate(a.x, a.z + 0.003, -a.y); partes.push(g);
    }
    const tx = new THREE.CanvasTexture(li); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; const m = new THREE.Mesh(mergeGeometries(partes), new THREE.MeshStandardMaterial({ name: 'mapa_casa_marea', map: tx, roughness: 0.42, envMapIntensity: 0.6 })); m.name = 'mapas de Casa Marea'; m.receiveShadow = true; m.matrixAutoUpdate = false; return m;
  }

  // ── La hoja ──
  let hoja = null, cual = 2, tira, plano, lienzo, lista, va; const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt !== undefined) e.textContent = txt; return e; };
  function arma() {
    hoja = el('section', 'mapa mapa-moda oculto'); hoja.setAttribute('aria-label', 'Mapa de Casa Marea'); const h = el('div', 'hoja'), x = el('button', 'cierra', '×'); x.type = 'button'; x.setAttribute('aria-label', 'Cerrar'); tira = el('nav', 'mm-pisos'); plano = el('div', 'mm-plano'); lienzo = el('canvas'); lista = el('div', 'mm-lista'); va = el('button', 'oro mm-va'); va.type = 'button';
    for (const p of [...pisos].reverse()) { const b = el('button'); b.type = 'button'; b.dataset.piso = p.i; b.append(el('b', '', p.c), el('span', '', p.n)); b.onclick = () => muestra(p.i); tira.append(b); } va.onclick = () => ir(cual, null);
    h.append(x, el('h2', '', 'Mapa de Casa Marea'), tira, plano, lista, va); hoja.append(h); plano.append(lienzo);
  }
  function muestra(i) {
    cual = i; const yo = aqui(), dpr = Math.min(2, devicePixelRatio || 1); for (const b of tira.children) { const si = +b.dataset.piso === i; b.setAttribute('aria-pressed', String(si)); b.classList.toggle('aqui', yo?.piso === +b.dataset.piso); }
    plano.querySelectorAll('button, i').forEach(b => b.remove()); const an = 900; lienzo.width = an * dpr; lienzo.height = an * dpr * AL / AN; const c = lienzo.getContext('2d'); pinta(c, i, 0, 0, lienzo.width, lienzo.height, false); lista.textContent = '';
    const lugar = (e, x, y) => { e.style.left = `${(0.5 + x / AN) * 100}%`; e.style.top = `${(0.5 - (y - CY) / AL) * 100}%`; }; const junto = secciones(i).map(s => ({ x: s.x, y: s.y })); for (let v = 0; v < 12; v++) for (let p = 0; p < junto.length; p++) for (let q = 0; q < p; q++) { const a = junto[p], b = junto[q], dx = a.x - b.x || 0.01, dy = a.y - b.y, d = Math.hypot(dx, dy); if (d < 2.5) { const f = (2.5 - d) / d / 2; a.x += dx * f; a.y += dy * f; b.x -= dx * f; b.y -= dy * f; } }      // en celular, dos puntos muy juntos se abren para poder tocarlos
    secciones(i).forEach((s, k) => {
      const pin = el('button', 'mm-pin', String(k + 1)), b = el('button', 'mm-ir'); pin.type = b.type = 'button'; pin.dataset.s = b.dataset.s = s.id; pin.setAttribute('aria-label', 'Ir a ' + s.nombre); lugar(pin, junto[k].x, junto[k].y); b.append(el('b', '', String(k + 1)), el('span', '', s.nombre)); pin.onclick = b.onclick = () => ir(i, s); plano.append(pin); lista.append(b);
    });
    if (yo?.piso === i) { const d = el('i', 'mm-yo'); lugar(d, yo.x, yo.y); d.style.setProperty('--r', `${yo.rumbo}deg`); d.title = 'Estás aquí'; plano.append(d); }
    va.textContent = yo?.piso === i ? 'Estás en este piso: toca a dónde quieres ir' : `Ir a ${pisos[i].n}`; va.disabled = yo?.piso === i;
  }
  return { placas, abre(i) { if (!hoja) arma(); muestra(i ?? aqui()?.piso ?? 2); return hoja; }, get hoja() { return hoja; }, desmonta() { hoja?.remove(); } };
}
