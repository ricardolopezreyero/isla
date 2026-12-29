// RLR · Isla La Encantada — Ricardo López Reyero
// Lo que la gente hace junta: voleibol con marcador, disco volador, ajedrez gigante, dominó, guitarra en la arena, pintar el mar, castillos…
//   · DÓNDE está cada cosa y a qué hora se arma: `actividades` en data/mundo.json (una línea por cada una).
//   · CÓMO se juega: una entrada de JUEGOS, aquí. Coordenadas del juego en metros: x a la derecha, y hacia el frente (`mira`).
// No agrega gente: toma a quienes iban a pasear. Fuera de su hora, cada quien vuelve a caminar por las calles.
// Para probar sin esperar la hora: ?juega=voli (o varios con coma)
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';
import { haz, suelta } from './gestos.js';

const TAMAÑO = { baja: 0, media: 1, alta: 2 }, G = 180 / Math.PI;
const dentro = (h, [a, b]) => (a <= b ? h >= a && h < b : h >= a || h < b);

// ── La Inmortal: Anderssen contra Kieseritzky, Londres, 21 de junio de 1851. De qué casilla a cuál, en orden ──
const INMORTAL = 'e2e4 e7e5 f2f4 e5f4 f1c4 d8h4 e1f1 b7b5 c4b5 g8f6 g1f3 h4h6 d2d3 f6h5 f3h4 h6g5 h4f5 c7c6 g2g4 h5f6 h1g1 c6b5 h2h4 g5g6 h4h5 g6g5 d1f3 f6g8 c1f4 g5f6 b1c3 f8c5 c3d5 f6b2 f4d6 c5g1 e4e5 b2a1 f1e2 b8a6 f5g7 e8d8 f3f6 g8f6 d6e7'.split(' ');
const FILA = ['torre', 'caballo', 'alfil', 'reina', 'rey', 'alfil', 'caballo', 'torre'], CASILLA = 0.6;

/**
 * Cada juego: gente = lugares iniciales [x, y, hacia dónde mira (grados, 0 = al frente), qué hace] · cosas = [nombre, x, y, giro, altura]
 * empieza(A) arma su estado; sigue(A, dt, t) lo mueve cuando el visitante está cerca. `gusto`: a quién se invita primero.
 */
const JUEGOS = {
  // Dos contra dos. La pelota vuela en parábola y cada quien corre a donde va a caer.
  voli: { gusto: /tenis|p[aá]del|surf|futbol|correr/, gente: [[-5.2, 1.6, 90], [-2.4, -1.7, 90], [5.2, -1.6, -90], [2.4, 1.7, -90]], cosas: [['red_voli', 0, 0, 90]],
    empieza(A) { A.pelota = A.util.suelto('pelota'); A.puntos = [0, 0]; A.saca = 0; A.fase = 'espera'; A.falta = 1.5; A.de = new THREE.Vector3(); A.a = new THREE.Vector3(); A.p = new THREE.Vector3(); for (const o of A.gente) { o.casa = o.pos.clone(); haz(o, 'listo'); } },
    sigue(A, dt) {
      const g = A.gente, lado = k => (k < 2 ? -1 : 1), manda = (k, alto, u, arco, T) => { A.toca = k; A.de.copy(A.p); A.T = T; A.u = 0; A.arco = arco; const o = g[k]; A.a.set(o.meta.x, A.y + alto, o.meta.z); A.avisado = false; A.alto = alto; };
      const corre = (k, x, y) => A.punto(x, y, g[k].meta);
      const P = A.punto;
      if (A.fase === 'espera') {                                                       // el que saca trae la pelota en la mano
        const k = A.saca * 2, o = g[k]; let listos = va(o, P(5.9 * lado(k), 1.2 * lado(k), A.v), 2.6, dt, A.giroA(-90 * lado(k)));
        for (let i = 0; i < 4; i++) if (i !== k) listos = va(g[i], g[i].casa, 2.6, dt, A.giroA(-90 * lado(i))) && listos;
        o.huesos?.mano_i && A.p.setFromMatrixPosition(o.huesos.mano_i.matrixWorld).setY(A.p.y + 0.10); A.pon(A.pelota, A.p);
        if ((A.falta -= dt) < 0 && listos) { haz(o, 'remata'); A.fase = 'vuela'; A.p.set(o.pos.x, A.y + 2.25, o.pos.z); A.toques = 0; A.vueltas = 3 + (A.r() * 6 | 0); const q = (1 - A.saca) * 2 + (A.r() * 2 | 0); corre(q, lado(q) * (3.6 + A.r() * 2), (A.r() - 0.5) * 4.4); manda(q, 0.78, 0, 1.6, 1.35); }
        return;
      }
      if (A.fase === 'vuela') {
        A.u += dt / A.T; const u = Math.min(1, A.u), k = A.toca, o = g[k], l = lado(k);
        A.p.lerpVectors(A.de, A.a, u); A.p.y += 4 * A.arco * u * (1 - u);
        for (let i = 0; i < 4; i++) va(g[i], i === k && !A.falla ? g[i].meta : lado(i) === l && A.toques === 0 ? P(l * 1.5, g[i].casaY * 0.6, A.v) : g[i].casa, i === k ? 4.4 : 2.6, dt, rumboDe(g[i].pos, A.p));
        const gesto = A.alto < 1 ? 'recibe' : A.alto < 2.2 ? 'coloca' : 'remata';
        if (!A.avisado && !A.falla && (1 - u) * A.T < 0.34) { A.avisado = true; haz(o, gesto); }
        if (u >= 1) {
          if (A.falla) { A.puntos[A.gano]++; A.fase = 'punto'; A.falta = 2.6; A.a.copy(A.p); A.falla = false; for (let i = 0; i < 4; i++) haz(g[i], (i < 2 ? 0 : 1) === A.gano ? 'celebra' : 'ni_modo'); A.anuncia(g[A.gano * 2 + (A.r() * 2 | 0)], marcador(A)); return; }
          A.toques++; const suyo = k ^ 1, otro = l < 0 ? 2 : 0;
          if (A.toques === 1) { corre(suyo, l * (1.0 + A.r() * 0.7), (A.r() - 0.5) * 3); manda(suyo, 2.02, 0, 1.5, 1.15); }
          else if (A.toques === 2) { corre(suyo, l * (1.1 + A.r() * 0.8), (A.r() - 0.5) * 3.4); manda(suyo, 2.34, 0, 1.1, 1.0); }
          else {
            A.toques = 0; A.vueltas--; const q = otro + (A.r() * 2 | 0), x = lado(q) * (3.0 + A.r() * 3.2), y = (A.r() - 0.5) * 5.6; corre(q, x, y); manda(q, 0.78, 0, 0.35, 0.78);
            if (A.vueltas <= 0) { A.falla = true; A.gano = l < 0 ? 0 : 1; if (A.r() < 0.35) { A.gano = 1 - A.gano; P(l * -7.6, y * 1.3, A.a); } A.a.y = A.y + 0.11; A.saca = A.gano; }
          }
        }
        A.pon(A.pelota, A.p, A.u * 4); return;
      }
      A.a.x += (A.a.x - A.de.x) * dt * 0.05; A.pon(A.pelota, A.a); if ((A.falta -= dt) < 0) { if (Math.max(...A.puntos) >= 21) { A.puntos[0] = A.puntos[1] = 0; g.forEach((o, i) => haz(o, 'choca_mano', { con: g[(i + 2) % 4] })); } A.fase = 'espera'; A.falta = 2.2; }
    } },

  disco: { gusto: /correr|perros|acampar|bici/, gente: [[-6, 0, 90], [6, 0, -90]],
    empieza(A) { A.disco = A.util.suelto('disco'); A.tiene = 0; A.falta = 1.5; A.de = new THREE.Vector3(); A.a = new THREE.Vector3(); A.p = new THREE.Vector3(); A.fase = 'trae'; for (const o of A.gente) { o.casa = o.pos.clone(); haz(o, 'listo'); } },
    sigue(A, dt) {
      const o = A.gente[A.tiene], q = A.gente[1 - A.tiene], cara = rumboDe(o.pos, q.pos);
      va(o, o.casa, 1.8, dt, cara);
      if (A.fase === 'trae') { va(q, q.casa, 2, dt, cara + Math.PI); if ((A.falta -= dt) < 0) { haz(o, 'lanza_disco'); A.fase = 'lanza'; A.falta = 0.62; A.disco.ve(false); } else if (o.huesos) A.pon(A.disco.ve(true), A.p.setFromMatrixPosition(o.huesos.mano_d.matrixWorld)); }
      else if (A.fase === 'lanza') { if ((A.falta -= dt) < 0) { A.fase = 'vuela'; A.u = 0; A.de.set(o.pos.x, A.y + 1.15, o.pos.z); A.punto((1 - A.tiene ? 6 : -6) + (A.r() - 0.5) * 3, (A.r() - 0.5) * 5, q.meta); A.a.set(q.meta.x, A.y + 1.25, q.meta.z); A.curva = (A.r() - 0.5) * 3; A.disco.ve(true); A.avisado = false; } }
      else {
        A.u += dt / 1.55; const u = Math.min(1, A.u), k = Math.sin(u * Math.PI); A.p.lerpVectors(A.de, A.a, u); A.p.y += k * 0.9; const n = A.v.subVectors(A.a, A.de).normalize(); A.p.x += -n.z * k * A.curva; A.p.z += n.x * k * A.curva;
        va(q, q.meta, 3.6, dt, rumboDe(q.pos, A.p)); A.pon(A.disco, A.p, A.u * 9, k * A.curva * 0.12);
        if (!A.avisado && u > 0.75) { A.avisado = true; haz(q, 'atrapa'); }
        if (u >= 1) { A.tiene = 1 - A.tiene; A.fase = 'trae'; A.falta = 2 + A.r() * 2.5; q.casa.lerp(q.pos, 0.3); if (A.r() < 0.18) haz(q, 'celebra'); }
      }
    } },

  // Dos caminan entre las piezas por las rayas del tablero, levantan la que toca y la llevan a su casilla.
  ajedrez: { gusto: /ajedrez/, gente: [[-1.2, -3.1, 0], [1.2, 3.1, 180], [3.5, 0.3, -90, 'brazos_cruzados'], [3.6, -0.6, -80, 'manos_atras']], cosas: [['tablero', 0, 0, 0, 0.0]], cerca: 60, plano: 2.55,
    empieza(A) {
      A.piezas = []; A.casa = (c, f, v) => A.punto((c - 3.5) * CASILLA, (f - 3.5) * CASILLA, v);
      for (let c = 0; c < 8; c++) for (const [f, bando] of [[0, 'b'], [1, 'b'], [6, 'n'], [7, 'n']]) { const que = f === 0 || f === 7 ? FILA[c] : 'peon', s = A.util.suelto(`aj_${que}_${bando}`); A.piezas.push({ s, c0: c, f0: f, c, f, bando, viva: true, p: new THREE.Vector3(), giro: bando === 'b' ? 0 : 180 }); }
      A.pasos = []; A.acomoda = () => { let fuera = 0; for (const z of A.piezas) { z.c = z.c0; z.f = z.f0; z.viva = true; A.casa(z.c, z.f, z.p); A.pon(z.s, z.p, 0, 0, z.giro); } A.idx = 0; A.fueraB = A.fueraN = fuera; };
      A.acomoda(); A.fase = 'piensa'; A.falta = 3; A.gente.forEach((o, i) => { if (i < 2) { o.casa = o.pos.clone(); haz(o, 'manos_atras'); } }); A.lleva = null; A.come = null;
    },
    siempre(A) { for (const z of A.piezas) A.pon(z.s, z.p, 0, 0, z.giro); },
    sigue(A, dt) {
      const k = A.idx % 2, o = A.gente[k], otro = A.gente[1 - k], m = INMORTAL[A.idx];
      va(otro, otro.casa, 1.1, dt, A.giroA(k ? 0 : 180));
      if (A.fase === 'piensa') {
        va(o, o.casa, 1.1, dt, A.giroA(k ? 180 : 0)); if (A.falta > 2 && A.falta < 2.1) haz(o, 'piensa_jugada', { dura: 1.8 });
        if ((A.falta -= dt) > 0) return;
        if (!m) { A.fase = 'fin'; A.falta = 9; haz(A.gente[0], 'celebra'); haz(A.gente[1], 'ni_modo'); A.anuncia(A.gente[0], 'Jaque mate.'); return; }
        const c = m.charCodeAt(0) - 97, f = m[1] - 1; A.z = A.piezas.find(z => z.viva && z.c === c && z.f === f); A.dc = m.charCodeAt(2) - 97; A.df = m[3] - 1; A.come = A.piezas.find(z => z.viva && z.c === A.dc && z.f === A.df) || null;
        ruta(A, o, c, f, k); A.fase = 'va';
      } else if (A.fase === 'va') { if (camina(A, o, dt)) { A.fase = 'alza'; A.falta = 0.7; haz(o, 'lleva_pieza'); } }
      else if (A.fase === 'alza') {
        A.falta -= dt; frente(A, o); A.z.p.lerp(A.v, Math.min(1, dt * 5));
        if (A.falta < 0) { ruta(A, o, A.dc, A.df, k); A.fase = 'lleva'; }
      } else if (A.fase === 'lleva') {
        const llego = camina(A, o, dt); A.z.p.copy(frente(A, o));
        if (llego) { A.fase = 'baja'; A.falta = 0.8; if (A.come) { const q = A.come; q.viva = false; const n = q.bando === 'b' ? A.fueraB++ : A.fueraN++; A.sale = A.punto((q.bando === 'b' ? 1 : -1) * (2.85 + (n / 8 | 0) * 0.42), (n % 8 - 3.5) * 0.5, new THREE.Vector3()); } }
      } else if (A.fase === 'baja') {
        A.falta -= dt; A.casa(A.dc, A.df, A.v); A.z.p.lerp(A.v, Math.min(1, dt * 6)); if (A.come) { A.come.p.lerp(A.sale, Math.min(1, dt * 5)); }
        if (A.falta < 0) { A.z.p.copy(A.casa(A.dc, A.df, A.v)); if (A.come) A.come.p.copy(A.sale); A.z.c = A.dc; A.z.f = A.df; suelta(o); if (A.come) { haz(otro, 'no_me_digas'); if (A.gente[2]) haz(A.gente[2], 'sorpresa'); } ruta(A, o, null, null, k); A.fase = 'vuelve'; }
      } else if (A.fase === 'vuelve') { if (camina(A, o, dt)) { haz(o, 'manos_atras'); A.idx++; A.fase = 'piensa'; A.falta = 2.2 + A.r() * 2.5; } }
      else if (A.fase === 'fin') { for (const x of [0, 1]) va(A.gente[x], A.punto(-2.9, x ? 0.42 : -0.42, A.v), 1.1, dt, A.giroA(x ? 180 : 0)); if (A.falta > 5 && A.falta - dt <= 5) { haz(A.gente[0], 'da_la_mano', { con: A.gente[1] }); haz(A.gente[1], 'da_la_mano', { con: A.gente[0] }); } if ((A.falta -= dt) < 0) { A.acomoda(); A.fase = 'piensa'; A.falta = 6; } }
    } },

  domino: { gusto: /domin[oó]|juegos de mesa|p[oó]ker/, sienta: 0.47, gente: [[0, -0.86, 0], [0.86, 0, -90], [0, 0.86, 180], [-0.86, 0, 90]], cosas: [['mesa_juego', 0, 0], ['domino', 0, 0], ['banco', 0, -0.86], ['banco', 0.86, 0], ['banco', 0, 0.86], ['banco', -0.86, 0]],
    empieza(A) { A.toca = 0; A.falta = 2; },
    sigue(A, dt) { if ((A.falta -= dt) > 0) return; const o = A.gente[A.toca], x = A.r(); if (!A.penso && x < 0.45) { A.penso = true; haz(o, 'piensa_jugada', { dura: 2.6 }); A.falta = 3; return; } A.penso = false; haz(o, 'pone_ficha'); A.falta = 2.4 + A.r() * 2; A.toca = (A.toca + 1) % A.gente.length; if (x > 0.93) for (const q of A.gente) haz(q, q === o ? 'aplaude' : 'no_se'); } },
  cartas: { gusto: /p[oó]ker|juegos de mesa|domin[oó]/, sienta: 0.47, gente: [[0, -0.86, 0, 'cartas'], [0.86, 0, -90, 'cartas'], [0, 0.86, 180, 'cartas']], cosas: [['mesa_juego', 0, 0], ['banco', 0, -0.86], ['banco', 0.86, 0], ['banco', 0, 0.86], ['banco', -0.86, 0]],
    empieza(A) { A.toca = 0; A.falta = 2; }, sigue(A, dt) { if ((A.falta -= dt) > 0) return; const o = A.gente[A.toca]; haz(o, A.r() < 0.4 ? 'piensa_jugada' : 'pone_ficha', { dura: 2.2 }); A.falta = 2.5 + A.r() * 2; A.toca = (A.toca + 1) % A.gente.length; } },

  guitarra: { gusto: /guitarra|boleros|m[uú]sica en vivo|rock|karaoke/, sienta: 0.38, soloSienta: 1, gente: [[0, -0.05, 0, 'guitarra'], [-1.5, 1.35, 130, 'en_el_suelo'], [0.1, 2.0, 180, 'en_el_suelo'], [1.6, 1.3, -130, 'tomando_el_sol']], cosas: [['tronco', 0, 0]], suena: 'guitarra',
    sigue(A, dt) { if ((A.falta = (A.falta || 4) - dt) > 0) return; A.falta = 7 + A.r() * 8; const x = A.r(); for (let i = 1; i < A.gente.length; i++) haz(A.gente[i], x < 0.35 ? 'aplaude' : ['asiente', 'rie', 'mira_arriba', 'ladea'][(x * 40 + i | 0) % 4]); haz(A.gente[0], 'asiente_poco'); } },
  picnic: { gusto: /cocinar|vino|caf[eé]|hornear|atardeceres/, gente: [[-0.62, 0.05, 90, 'en_el_suelo'], [0.98, -0.1, -90, 'tomando_el_sol']], cosas: [['manta', 0, 0]], pareja: true,
    sigue: ratos(['bebe', 'come_suelo', 'rie', 'explica', 'brinda', 'mira_alrededor'], 6) },
  pintura: { gusto: /pintar|arte moderno/, gente: [[0.10, 0, 0, 'pinta'], [1.0, -0.7, -20, 'manos_atras']], cosas: [['caballete', 0, 0.62, 180]], sigue: ratos(['ladea', 'asiente', 'piensa', 'mira_alrededor'], 7) },
  castillo: { gusto: /arquitectura|acampar|escribir/, gente: [[-0.72, 0.1, 90, 'siembra'], [0.15, -0.95, 0, 'siembra']], cosas: [['castillo', 0, 0]], sigue: ratos(['rie', 'asiente', 'senala_alla', 'piensa'], 8) },
  conchas: { gusto: /snorkel|bucear|perros|levantarse temprano/, gente: [[0, 0, 90]],
    empieza(A) { A.gente[0].casa = A.gente[0].pos.clone(); A.dir = 1; A.x = 0; A.falta = 1; },
    sigue(A, dt) { const o = A.gente[0]; if (A.falta > 0) { A.falta -= dt; va(o, o.pos, 1, dt, o.giro); return; } if (va(o, A.punto(A.x, Math.sin(A.x * 0.7) * 0.5, A.v), 0.85, dt)) { A.x += A.dir * (2.2 + A.r() * 2); if (Math.abs(A.x) > 11) A.dir = -Math.sign(A.x); haz(o, 'junta_conchas'); A.falta = 6; } } },
  atardecer: { gusto: /atardeceres/, pareja: true, gente: [[-0.36, 0, 0, 'brazo_hombro'], [0.36, 0, 0, null]], sigue: ratos([null, 'respira_hondo', 'senala_alla'], 9) },
  foto: { gusto: /moda|viajar|fotograf/, gente: [[0, 3.2, 180, null], [-0.95, 0, 0, 'mano_cintura'], [-0.32, -0.08, 0, 'brazo_hombro'], [0.32, -0.08, 0, 'brazo_hombro'], [0.95, 0, 0, 'mano_cintura']],
    empieza(A) { A.falta = 1; }, sigue(A, dt) { if ((A.falta -= dt) > 0) return; const x = A.r(); if (x < 0.6) { haz(A.gente[0], x < 0.3 ? 'toma_foto' : 'foto_celular'); if (x < 0.2) for (let i = 1; i < 5; i++) A.gente[i] && haz(A.gente[i], 'celebra'); A.falta = 5.5; } else { haz(A.gente[0], ['pulgar_arriba', 'explica_ambas', 'saluda'][x * 100 % 3 | 0]); A.gente[2] && haz(A.gente[2], 'rie'); A.falta = 4; } } },
  estrellas: { gusto: /astronom|ver estrellas/, gente: [[0, -0.72, 0, 'mira_telescopio'], [1.1, -0.5, -20, 'manos_bolsillos'], [-1.2, -0.3, 25, 'brazos_cruzados']], cosas: [['telescopio', 0, 0]], sigue: ratos(['mira_arriba', 'mira_arriba', 'senala_cielo', 'asiente', 'sorpresa'], 7, 1) },
  cata: { gusto: /vino|mezcal|chocolate/, gente: [[0, 0.75, 180, 'trae_copa'], [-0.8, -0.2, 40, 'trae_copa'], [0.05, -0.75, 0, 'trae_copa'], [0.85, -0.15, -45, 'trae_copa']],
    sigue(A, dt) { if ((A.falta = (A.falta || 3) - dt) > 0) return; const x = A.r(); if (x < 0.22) { for (const o of A.gente) haz(o, 'brinda_todos'); A.falta = 8; } else { haz(A.gente[x * 50 % A.gente.length | 0], x < 0.7 ? 'bebe' : 'piensa'); A.falta = 3 + x * 4; } } },
  trio: { gusto: /boleros|jazz|karaoke|guitarra/, gente: [[0, 0.1, 0, 'canta'], [-0.95, -0.25, 12, 'guitarra'], [0.95, -0.25, -12, 'guitarra']], cosas: [['microfono', 0, 0.52, 180]], suena: 'guitarra', sigue: ratos(['ladea', 'asiente_poco', 'mira_alrededor'], 6, 1) },
  estira: { gusto: /correr|yoga|tenis|escalar/, gente: [[-0.8, 0, 0, null], [0.8, 0.2, 0, null]], sigue: ratos(['estira_pierna', 'se_estira', 'estira_cuello', 'respira_hondo', 'cambia_peso'], 7.5) },
  baile: { gusto: /salsa|bailar/, gente: [[-1.3, 0, 90, 'baila_pareja_guia', 1], [-0.84, 0, -90, 'baila_pareja_sigue', 0], [1.2, 0.6, 180, 'baila_salsa'], [2.2, -0.5, -120, 'baila_cumbia']], suena: 'fiesta',
    sigue(A, dt) { if ((A.falta = (A.falta || 8) - dt) > 0) return; A.falta = 10 + A.r() * 6; for (let i = 2; i < A.gente.length; i++) haz(A.gente[i], ['baila_salsa', 'baila_cumbia', 'baila_palmas', 'baila_brazos'][A.r() * 4 | 0]); } },
};
const marcador = A => { const [a, b] = A.puntos, n = Math.max(a, b), m = Math.min(a, b); return n >= 21 ? `¡Veintiuno! Ganamos.` : a === b ? `¡Iguales a ${a}!` : `¡${n} a ${m}!`; };
/** Cada tantos segundos, a alguien del grupo le toca uno de esos gestos. `desde`: a partir de quién (el telescopio no se suelta). */
function ratos(l, cada, desde = 0) { return (A, dt) => { if ((A.falta = (A.falta ?? 2) - dt) > 0) return; A.falta = cada * (0.6 + A.r() * 0.8); const o = A.gente[desde + (A.r() * (A.gente.length - desde) | 0)], g = l[A.r() * l.length | 0], con = A.gente[(A.gente.indexOf(o) + 1) % A.gente.length]; if (g === 'brinda' && A.gente.length > 1) haz(con, g, { con: o }); if (g) haz(o, g, { con, punto: g === 'senala_cielo' ? A.cielo : A.lejos }); }; }

// ── Caminar dentro del juego ─────────────────────────────────────────────────────────────────────────────────────────────────────────
const rumboDe = (p, q) => Math.atan2(q.x - p.x, q.z - p.z);
/** Un paso hacia `meta`. Al llegar voltea a `giro`. Devuelve si ya está ahí. */
function va(o, meta, vel, dt, giro) {
  const dx = meta.x - o.pos.x, dz = meta.z - o.pos.z, d = Math.hypot(dx, dz);
  if (o.atento || d < 0.06) { o.anda = false; o.fijoPies = true; o.vel = vel; if (giro !== undefined && !o.atento) o.giro = giro; return !o.atento; }
  const paso = Math.min(d, vel * Math.min(1, d * 1.6 + 0.25) * dt); o.pos.x += dx / d * paso; o.pos.z += dz / d * paso; if (!o.tarima) o.pos.y = (o.actua?.suelo ? o.actua.suelo(o.pos.x, o.pos.z) : altura(o.pos.x, -o.pos.z)) + 0.03;
  o.anda = d > 0.25 || vel < 1.5; o.fijoPies = !o.anda; o.vel = vel; o.giro = d > 0.5 || giro === undefined ? Math.atan2(dx, dz) : giro; return false;
}
/** Por las rayas del tablero (entre casilla y casilla), para no tirar nada: de donde está a la esquina junto a la casilla (c, f), o de regreso a su orilla. */
function ruta(A, o, c, f, k) {
  const L = A.pasos, y0 = k ? 8.9 : -0.9; L.length = 0; const x = o.rayaX ?? (k ? 5 : 3), y = o.rayaY ?? y0;
  if (c == null) { L.push([x, y0]); o.rayaX = undefined; o.rayaY = undefined; L.push(null); }
  else { const tx = c < 7 ? c + 1 : c, ty = k ? f + 1 : f; if (o.rayaX === undefined) { L.push([tx, y0], [tx, ty]); } else { if (y !== ty) L.push([x, ty]); L.push([tx, ty]); } o.rayaX = tx; o.rayaY = ty; A.ve = [c + 0.5, f + 0.5]; }
  A.paso = 0; A.vuelta = c == null;
}
function camina(A, o, dt) {
  const q = A.pasos[A.paso]; if (A.paso >= A.pasos.length) return true;
  const m = q ? A.punto((q[0] - 4) * CASILLA, (q[1] - 4) * CASILLA, A.v2) : A.v2.copy(o.casa);
  const ult = A.paso === A.pasos.length - 1, w = ult && !A.vuelta ? rumboDe(m, A.punto((A.ve[0] - 4) * CASILLA, (A.ve[1] - 4) * CASILLA, A.v3)) : undefined;
  if (va(o, m, 1.05, dt, w)) A.paso++; return A.paso >= A.pasos.length;
}
/** Donde lleva la pieza: abrazada al frente. */
const frente = (A, o) => A.v.set(o.pos.x + Math.sin(o.obj?.rotation.y ?? o.giro) * 0.36, o.pos.y + 0.80, o.pos.z + Math.cos(o.obj?.rotation.y ?? o.giro) * 0.36);

const _q = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ');
export function creaActividades(mundo, { vida, util, nueva, eligeRuta, r }) {
  const nivel = TAMAÑO[mundo.calidad.nombre] ?? 2, pide = new Set((mundo.q.get('juega') || '').split(',')), lista = [];
  let espera = 0;
  for (const d of D.actividades || []) {
    const J = JUEGOS[d.tipo]; if (!J || TAMAÑO[d.desde || 'baja'] > nivel) continue;
    const p = d.en ? D.piezas.find(x => x.id === d.en) : null, a0 = (p ? p.mira : 0) / G, s0 = Math.sin(a0), c0 = Math.cos(a0), e0 = p ? p.e + d.e * c0 + d.n * s0 : d.e, n0 = p ? p.n - d.e * s0 + d.n * c0 : d.n;      // «en»: amarrada a un edificio, se mueve con él
    const mira = (p ? p.mira : 0) + (d.mira || 0), a = mira / G, sa = Math.sin(a), ca = Math.cos(a), a4 = J.plano || 0, alto = (x, y) => altura(e0 + x * ca + y * sa, n0 - x * sa + y * ca);
    const h = d.sube != null ? (p ? p.h : 0) + d.sube : null, piso = a4 ? Math.max(alto(-a4, -a4), alto(a4, -a4), alto(a4, a4), alto(-a4, a4), alto(0, 0)) + 0.03 : 0;      // «plano»: una tarima a nivel de esos metros por lado
    const A = { ...d, J, gente: [], cosas: [], activo: null, util, r, v: new THREE.Vector3(), v2: new THREE.Vector3(), v3: new THREE.Vector3(), centro: new THREE.Vector3(e0, h ?? altura(e0, n0), -n0), lejos: new THREE.Vector3(e0 + sa * 400, 4, -n0 - ca * 400), cielo: new THREE.Vector3(e0 + sa * 300, 420, -n0 - ca * 300) };
    A.y = A.centro.y;
    A.punto = (x, y, v) => { const e = e0 + x * ca + y * sa, n = n0 - x * sa + y * ca; return v.set(e, (h ?? (a4 && Math.abs(x) < a4 && Math.abs(y) < a4 ? piso + 0.03 : altura(e, n))) + 0.03, -n); };
    if (a4) A.suelo = (x, z) => { const dx = x - e0, dn = -z - n0, lx = dx * ca - dn * sa, ly = dx * sa + dn * ca; return Math.abs(lx) < a4 && Math.abs(ly) < a4 ? piso + 0.03 : altura(x, -z); };
    A.giroA = g => Math.PI - (mira + g) / G;
    A.pon = (s, q, giro = 0, lado = 0, rumbo = 0) => s.pon(q, _q.setFromEuler(_e.set(lado, Math.PI - (mira + rumbo) / G + giro, 0)));
    A.anuncia = (o, texto) => { if (mundo.jugador.pos.distanceToSquared(A.centro) < 400) mundo.capas.entre_ellos?.dice?.(o, texto); };
    J.gente.forEach(([x, y, g, pose], i) => {
      const o = nueva('pie', { actua: A, gusto: J.gusto, tarima: h != null, meta: new THREE.Vector3(), casaY: y, pose: pose || null, staff: false }); o.quieto = false;
      o.puesto0 = A.punto(x, y, new THREE.Vector3()); o.giroP = A.giroA(g); o.sienta0 = J.sienta && (!J.soloSienta || i < J.soloSienta) ? J.sienta : 0;
      A.gente.push(o); if (!o.sienta0 || true) { o.pos.copy(o.puesto0); o.giro = o.giroP; }
    });
    if (J.pareja) { A.gente[0].companero = A.gente[1]; A.gente[1].companero = A.gente[0]; }
    for (const [que, x, y, g = 0, sube = 0] of J.cosas || []) { const s = util.suelto(que), q = A.punto(x, y, new THREE.Vector3()); if (d.tipo === 'voli') q.y = A.y; q.y += sube - 0.03; A.pon(s, q, 0, 0, g); A.cosas.push(s); }
    if (J.suena) { A.fuente = { pos: A.centro.clone().setY(A.y + 1), tipo: J.suena, radio: 34, vol: 0.8, activa: () => A.activo }; }
    A.grupo = vida.grupo(A.gente, { juego: d.tipo, lugar: d.lugar || 'playa', pareja: J.pareja });
    lista.push(A);
  }
  /** Llega la hora: cada quien a su lugar. Se acaba: a pasear. */
  function arma(A, si) {
    A.activo = si;
    for (const o of A.gente) {
      if (o.modo === 'acompana') continue; if (o.obj) suelta(o, true);
      if (si) { o.actua = A; o.modo = o.sienta0 ? 'sentado' : 'pie'; o.sienta = o.sienta0; o.quieto = false; o.anda = false; o.fijoPies = true; o.vel = 1.2; o.ruta = null; o.grupo = A.grupo; o.pos.copy(o.puesto0); o.giro = o.giro0 = o.giroP; o.frente.set(Math.sin(o.giro), 0, Math.cos(o.giro)); if (o.sienta) o.pos.y += o.sienta; o.casa = o.pos.clone(); if (o.obj) { o.obj.rotation.set(0, o.giro, 0); } }
      else { o.actua = null; o.modo = 'camina'; o.sienta = 0; o.vive = null; o.ruta = eligeRuta(); o.s = r() * o.ruta.largo; o.dir = r() < 0.5 ? 1 : -1; o.lado = 0.55 + r() * 0.6; o.vel = 0.92 + r() * 0.22; o.rapidez = o.vel * 1.25; if (o.velClip) o.ritmo = o.rapidez / o.velClip; if (o.obj) o.obj.rotation.set(0, o.giro, 0); }
    }
    for (const s of A.cosas) s.ve(false); A.vistoso = false; A.nace = false;
  }
  const api = {
    lista, get cuantos() { return lista.reduce((s, A) => s + A.gente.length, 0); },
    fuentes: lista.filter(A => A.fuente).map(A => A.fuente),
    /** Alguien se va del juego (con el visitante): los demás siguen, y si eran necesarios, el juego se detiene. */
    sale(o) { const A = o.actua; if (!A) return; o.actua = null; o.sienta = 0; o.vive = null; A.gente.splice(A.gente.indexOf(o), 1); A.faltan = true; for (const x of A.gente) if (x.obj && x.modo !== 'sentado') { suelta(x, true); haz(x, 'manos_cintura'); } if (A.pelota) A.pelota.ve(false); if (A.disco) A.disco.ve(false); },
    actualiza(dt, t, hora) {
      if ((espera -= dt) < 0) {
        espera = 0.8;
        for (const A of lista) { const si = pide.has(A.tipo) || pide.has('todo') || dentro(hora, A.hora || [0, 24]); if (A.activo === null) arma(A, si); else if (si !== A.activo && (mundo.jugador.pos.distanceToSquared(A.centro) > 70 * 70 || A.saltaHora !== undefined && Math.abs(hora - A.saltaHora) > 0.2)) arma(A, si); A.saltaHora = hora; }
      }
      if (dt > 0.1) dt = 0.1;
      const c = mundo.camara.position;
      for (let i = 0; i < lista.length; i++) {
        const A = lista[i], J = A.J, d2 = c.distanceToSquared(A.centro), ver = A.activo && d2 < 110 * 110;
        if (ver !== A.vistoso) { A.vistoso = ver; for (const s of A.cosas) s.ve(ver); for (const s of [A.pelota, A.disco]) s?.ve(ver && !A.faltan); if (A.piezas) for (const z of A.piezas) z.s.ve(ver); }
        if (!ver || A.faltan) continue;
        if (!A.nace) {
          if (!A.gente.every(o => o.obj)) continue; A.nace = true;
          for (const o of A.gente) if (o.pose) haz(o, o.pose, { con: o.companero || (A.tipo === 'foto' ? A.gente[2] === o ? A.gente[3] : A.gente[2] : A.tipo === 'baile' ? A.gente[o.pose.includes('guia') ? 1 : 0] : null), espejo: A.tipo === 'foto' && o === A.gente[4] });
          J.empieza?.(A); for (const s of [A.pelota, A.disco]) s?.ve(true); if (A.piezas) for (const z of A.piezas) z.s.ve(true);
        }
        if (d2 < (J.cerca || 75) ** 2) { if (!A.gente.some(o => o.atento && !J.sienta && J.empieza)) J.sigue?.(A, dt, t); if (J.siempre) J.siempre(A); }
      }
    },
  };
  return api;
}
