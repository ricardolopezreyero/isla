// RLR · Isla La Encantada — Ricardo López Reyero
// Dónde va cada FRUTAL. Las zonas y cuántos lleva cada una están en `frutales` de data/mundo.json (un renglón por zona); aquí sólo se les busca buen lugar:
//   · junto a un edificio (`tipo`): a los lados y atrás, nunca delante de la vista ni de la puerta, y con 2 metros libres entre la copa y el muro;
//   · a la orilla de un camino (`camino`), de un lado y del otro, sin que la copa se meta al paso;
//   · en huerto (`huerto`): un grupo junto a una pieza, sembrado a ojo y no en cuadrícula;
//   · al pie de las casas del árbol (`casas`).
// Se acomodan al final, entre lo que ya creció: ninguna planta se mueve para hacerles sitio. Cada zona reparte los seis tipos parejo (de seis en seis),
// y lo que se sortea sale del lugar (nucleo/sorteo.js): mover un edificio sólo mueve sus frutales.
// La usa capa_vegetacion.js; los tipos y cómo son, en frutales.js. Lo revisa herramientas/pruebas/frutales.cjs.
import { sorteo } from '../nucleo/sorteo.js';
import { TIPOS } from './frutales.js';

const RAD = Math.PI / 180, MURO = 2;                         // metros libres entre la copa y cualquier edificio
const ENTRE = 3.9;                                           // de tronco a tronco, entre frutales

/**
 * `m`: lo que ya sabe la capa de vegetación → { zonas, piezas, casas, rutas, cajaDe, local, altura, pend, distCalle, suelo(e, n, muro), libre(e, n, r), apartado(e, n), copa(tipo) }.
 * Devuelve [{ tipo, e, n, s, giro, v, zona }].
 */
export function acomoda(m) {
  const r = sorteo(33213), sal = [];
  const lejos = (e, n) => { let d = 1e9; for (const f of sal) { const q = (f.e - e) ** 2 + (f.n - n) ** 2; if (q < d) d = q; } return Math.sqrt(d); };
  /** ¿Cabe aquí uno de este tipo? `holgura` 1 = con todo el aire que queremos; menos = nos conformamos. */
  const cabe = (e, n, tipo, holgura = 1, entre = ENTRE) => {
    const c = m.copa(tipo); if (m.distCalle(e, n) < c + 0.15 || lejos(e, n) < entre || !m.apartado(e, n)) return false;
    return m.suelo(e, n, c + MURO) && m.pend(e, n) < 0.36 && m.libre(e, n, 1.45 * holgura);
  };
  /** Se planta el mejor de los lugares que propone `propone(intento)` → [e, n, gusto] | null. */
  const planta = (zona, tipo, clave, propone, entre, calla = false) => {
    let mejor = null, nota = -1e9;
    for (let ronda = 0; ronda < 9 && !mejor; ronda++) for (let k = 0; k < 46; k++) {
      r.en(...clave, ronda, k); const q = propone(ronda, k); if (!q || !cabe(q[0], q[1], tipo, Math.max(0.5, 1 - ronda * 0.14), entre)) continue;
      const d = m.distCalle(q[0], q[1]), v = (q[2] || 0) + (d > 2 && d < 8 ? 0.7 : 0) + Math.min(1, (lejos(q[0], q[1]) - ENTRE) / 6) * 0.5 + (m.libre(q[0], q[1], 2.3) ? 0.6 : 0) - m.pend(q[0], q[1]) * 1.2 + r() * 0.5;
      if (v > nota) { nota = v; mejor = q; }
    }
    if (!mejor) { if (!calla) console.warn(`[frutales] no hubo lugar para un ${TIPOS[tipo].arbol} en «${zona.id}»`); return false; }
    r.en(...clave, 'talla'); sal.push({ tipo, e: mejor[0], n: mejor[1], s: 0.93 + r() * 0.14, giro: r() * 6.283, v: r() < 0.5 ? 0 : 1, zona: zona.id }); return true;
  };
  /** El tipo que le toca al número `k` de la zona: de seis en seis salen los seis, cada vez en otro orden. */
  const turno = (zona, k) => { const b = Math.floor(k / 6), l = [0, 1, 2, 3, 4, 5]; r.en('turno', zona.id, b); for (let i = 5; i > 0; i--) { const j = r() * (i + 1) | 0; [l[i], l[j]] = [l[j], l[i]]; } return l[k % 6]; };

  for (const z of m.zonas) {
    let k = 0;
    if (z.tipo) for (const p of m.piezas.filter(q => q.tipo === z.tipo)) {
      const [x0, y0, , x1, y1] = m.cajaDe(p), w = x1 - x0, h = y1 - y0, corre = z.corre || 0;
      for (let j = 0; j < z.cada; j++, k++) {
        const tipo = turno(z, k), base = m.copa(tipo) + MURO + 0.05;
        planta(z, tipo, [z.id, p.id, j], ronda => {
          const d = base + corre + r() * (4.5 + ronda * 5), t = (ronda > 1 ? r() : (j + r()) / z.cada) * (2 * h + w);      // recorre lado, espalda y lado; cada árbol, su tramo (si ahí no cupo, donde quepa)
          let x, y; if (t < h) { x = x0 - d; y = y1 - t; } else if (t < h + w) { x = x0 + t - h; y = y0 - d; } else { x = x1 + d; y = y0 + t - h - w; }
          if (y < y0 && Math.abs(x) < 3.6) return null;       // la puerta de atrás y su andador
          if (y > y0 + h * 0.62 && z.vista) return null;      // la vista: del edificio hacia el frente, abierta
          return [...m.local(p, x, y), t < h || t > h + w ? 0.2 : 0];
        });
      }
    } else if (z.casas) for (const c of m.casas) for (let j = 0; j < z.casas; j++, k++) {
      const junto = (casa, lejos) => planta(z, turno(z, k), [z.id, c.id, j, lejos], ronda => { const a = (j + r()) / z.casas * 6.283, d = 15 + r() * (9 + ronda * 10); return [casa.e + Math.sin(a) * d, casa.n + Math.cos(a) * d, 0]; }, ENTRE, lejos < m.casas.length - 1);
      for (let q = 0, i = m.casas.indexOf(c); q < m.casas.length && !junto(m.casas[(i + q) % m.casas.length], q); q++);      // en una ladera muy parada no cabe: se va con la casa que sigue
    }
    else if (z.camino) {
      const ruta = m.rutas.find(q => q.nombre === z.camino); if (!ruta) { console.warn('[frutales] no existe el camino', z.camino); continue; }
      const N = ruta.pts.length, paso = Math.max(2, Math.round(z.cada / 2.5));
      for (; k < z.arboles; k++) {
        const tipo = turno(z, k), i0 = 8 + (k * paso + (k * paso / (N - 16) | 0) * 3) % (N - 16), lado = k % 2 ? 1 : -1;
        planta(z, tipo, [z.id, k], ronda => {
          const i = Math.max(2, Math.min(N - 3, i0 + Math.round((r() - 0.5) * (paso * 0.8 + ronda * 14)))), [ea, na] = ruta.pts[i - 1], [eb, nb] = ruta.pts[i + 1], l = Math.hypot(eb - ea, nb - na) || 1, q = ronda > 1 && r() < 0.5 ? -lado : lado, d = (ruta.ancho / 2 + m.copa(tipo) + 0.3 + r() * (3.6 + ronda * 5)) * q;
          return [ruta.pts[i][0] - (nb - na) / l * d, ruta.pts[i][1] + (eb - ea) / l * d, 0];
        });
      }
    } else if (z.huerto) {
      const p = m.piezas.find(q => q.id === z.huerto || q.tipo === z.huerto); if (!p) { console.warn('[frutales] no existe la pieza', z.huerto); continue; }
      // El claro que más árboles admite, a la vista de un camino
      let c = null, nota = -1e9; const R = 3.1 * Math.sqrt(z.arboles) + 1.5;
      for (let d = z.desde; d <= z.hasta; d += 8) for (let a = 0; a < 20; a++) {
        const an = (p.mira + a * 18) * RAD, e = p.e + Math.sin(an) * d, n = p.n + Math.cos(an) * d; let ok = 0;
        for (let q = 0; q < 26; q++) { const b = q * 2.39996, f = R * Math.sqrt((q + 0.5) / 26), pe = e + Math.cos(b) * f, pn = n + Math.sin(b) * f; if (cabe(pe, pn, 4, 0.8)) ok++; }
        const camino = m.distCalle(e, n), v = ok - d * 0.02 + (camino < 13 ? 4 : 0); if (ok >= 8 && v > nota) { nota = v; c = [e, n]; }
      }
      if (!c) { console.warn(`[frutales] no hubo claro para el huerto de «${z.id}»`); continue; }
      for (; k < z.arboles; k++) planta(z, turno(z, k), [z.id, k], ronda => { const a = r() * 6.283, d = R * (1 + ronda * 0.35) * Math.sqrt(r()); return [c[0] + Math.cos(a) * d, c[1] + Math.sin(a) * d, -d / R * 0.8]; }, 4.1);
    }
  }
  return sal;
}
