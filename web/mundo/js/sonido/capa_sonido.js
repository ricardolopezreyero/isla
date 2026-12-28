// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de sonido: la isla se oye desde donde estás parado. Todo está sintetizado aquí mismo (ni un archivo de
// audio, nada de red): ruido filtrado, osciladores, FM y envolventes. Cada fuente pasa por un PannerNode HRTF y
// el oyente sigue a la cámara cuadro por cuadro, así que al girar la cabeza el mar cambia de oído.
//   · Mar: olas que rompen y se retiran en la orilla más cercana, rompiente grave en el arrecife, laguna quieta.
//   · Viento en palmas y hojas (más arriba, más viento). Aves: cada especie con su frase; el canto sale del
//     animal que la capa de fauna tiene ahí. De noche: grillos, ranitas junto al agua dulce y un búho.
//   · Lugares: albercas, braseros, murmullo y copas en restaurante y bares, cabos y drizas en la marina, fiesta.
//   · Bajo el agua todo se apaga y entra el arrecife; en una cueva crece la reverberación. Pasos según el piso.
// Otras capas registran fuentes con `mundo.capas.sonido.agrega({ pos, tipo, radio, vol })` o dejando una lista
// `fuentes` en lo que devuelve su `monta`. Arranca con el primer gesto del visitante (regla de los navegadores).
import * as THREE from 'three';
import { D, altura } from '../nucleo/datos.js';

const TAU = Math.PI * 2, SR = 44100;
const CR = 400;                                                      // puntos por segundo de las curvas de canto
const GAN = 1.5;                                                     // ganancia general de la mezcla del mundo
const lerp = (a, b, t) => a + (b - a) * t;
const lim = (x, a, b) => Math.min(b, Math.max(a, x));
const suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const dado = (a, b = 0) => { let h = Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ═══ 1 · Taller de texturas: sonidos continuos calculados una vez y repetidos sin costura ═══════════════════
function blanco(n, r) { const x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = r() * 2 - 1; return x; }
function rosa(n, r) {
  const x = new Float32Array(n); let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
  for (let i = 0; i < n; i++) {
    const w = r() * 2 - 1;
    b0 = 0.99886 * b0 + w * 0.0555179; b1 = 0.99332 * b1 + w * 0.0750759; b2 = 0.96900 * b2 + w * 0.1538520;
    b3 = 0.86650 * b3 + w * 0.3104856; b4 = 0.55000 * b4 + w * 0.5329522; b5 = -0.7616 * b5 - w * 0.0168980;
    x[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.11; b6 = w * 0.115926;
  }
  return x;
}
function marron(n, r) { const x = new Float32Array(n); let y = 0; for (let i = 0; i < n; i++) { y = (y + 0.02 * (r() * 2 - 1)) / 1.02; x[i] = y * 3.5; } return x; }
function coef(tipo, f, q = 0.707) {
  const w = TAU * lim(f, 10, SR * 0.45) / SR, cs = Math.cos(w), al = Math.sin(w) / (2 * q), a0 = 1 + al;
  const b = tipo === 'lp' ? [(1 - cs) / 2, 1 - cs, (1 - cs) / 2] : tipo === 'hp' ? [(1 + cs) / 2, -(1 + cs), (1 + cs) / 2] : [al, 0, -al];
  return [b[0] / a0, b[1] / a0, b[2] / a0, -2 * cs / a0, (1 - al) / a0];
}
function pasa(x, tipo, f, q) {
  const [b0, b1, b2, a1, a2] = coef(tipo, f, q); let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  for (let i = 0; i < x.length; i++) { const v = x[i], y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = v; y2 = y1; y1 = y; x[i] = y; }
  return x;
}
/** Vaivén lento e irregular entre 0 y 1 (rachas de viento, respiración del agua). */
function vaiven(r, hz) { const p = [r() * TAU, r() * TAU, r() * TAU]; return t => 0.5 + 0.28 * Math.sin(TAU * hz * t + p[0]) + 0.14 * Math.sin(TAU * hz * 2.3 * t + p[1]) + 0.08 * Math.sin(TAU * hz * 0.43 * t + p[2]); }
/** Funde la cola sobre el principio: el bucle no tiene costura. */
function cose(x, n) { const F = x.length - n, y = new Float32Array(n); y.set(x.subarray(0, n)); for (let i = 0; i < F; i++) { const a = i / F; y[i] = x[i] * Math.sin(a * Math.PI / 2) + x[n + i] * Math.cos(a * Math.PI / 2); } return y; }
function nivela(x, rms, pico = 0.85) {
  let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i];
  const k = rms / (Math.sqrt(s / x.length) || 1);
  for (let i = 0; i < x.length; i++) { const v = x[i] * k; x[i] = Math.abs(v) > pico * 0.7 ? Math.sign(v) * pico * (0.7 + 0.3 * Math.tanh((Math.abs(v) / pico - 0.7) / 0.3)) : v; }
  return x;
}
/** Suma en círculo (lo que se sale por el final entra por el principio): eventos que no rompen el bucle. */
function chirrido(o, t, f0, f1, d, amp, { atk = 0.002, cae = 5, curva = 2, arm = 0 } = {}) {
  const n = o.length, m = Math.max(8, d * SR | 0), i0 = (t * SR | 0) % n; let ph = 0;
  for (let j = 0; j < m; j++) {
    const u = j / m, f = f0 + (f1 - f0) * u ** curva; ph += TAU * f / SR;
    const env = (1 - Math.exp(-j / (atk * SR))) * Math.exp(-u * cae) * (1 - u);
    o[(i0 + j) % n] += (Math.sin(ph) + arm * Math.sin(ph * 2.76)) * env * amp;
  }
}
function soplo(o, x, t, d, amp, { atk = 0.001, cae = 5 } = {}) {      // trocito de ruido `x` con envolvente
  const n = o.length, m = Math.max(4, d * SR | 0), i0 = (t * SR | 0) % n, k0 = (Math.abs(i0 * 7919) % (x.length - m - 1)) | 0;
  for (let j = 0; j < m; j++) { const u = j / m; o[(i0 + j) % n] += x[k0 + j] * (1 - Math.exp(-j / (atk * SR))) * Math.exp(-u * cae) * (1 - u) * amp; }
}

/** Cuerda pulsada (Karplus–Strong): un pellizco de ruido que da vueltas en una línea de retardo y se va apagando. */
function cuerda(o, t, f, amp, dur, r, brillo = 0.5) {
  const n = o.length, L = Math.max(2, Math.round(SR / f)), buf = new Float32Array(L), m = dur * SR | 0, i0 = (t * SR | 0) % n;
  let ant = 0; for (let i = 0; i < L; i++) { const w = r() * 2 - 1; ant += (w - ant) * brillo; buf[i] = ant; }      // nailon: pellizco suave
  const cae = 0.5 * Math.exp(-6.9 / (f * dur * 1.3));                                                             // que dure lo que dura la nota
  for (let j = 0, k = 0; j < m; j++) {
    const k1 = k + 1 === L ? 0 : k + 1, v = buf[k];
    buf[k] = (v + buf[k1]) * cae; k = k1;
    o[(i0 + j) % n] += v * amp * Math.min(1, j / 110) * Math.min(1, (m - j) / 900);
  }
}

/** Murmullo de gente sin palabras: voces con tono, sílabas y vocales que cambian, cada quien a su ritmo. */
function charla(r, dur, voces, copas) {
  const n = dur * SR | 0, o = new Float32Array(n), sil = pasa(blanco(SR, r), 'bp', 4200, 1.2);
  for (let v = 0; v < voces; v++) {
    const mujer = r() < 0.5, base = mujer ? 175 + r() * 55 : 98 + r() * 40, gan = 0.5 + r() * 0.5, voz = new Float32Array(n);
    let t = r() * 1.5, ph = 0, tilt = 0;
    const F = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]];             // estado de los tres formantes
    F[2].c = coef('bp', mujer ? 2950 : 2600, 6);
    while (t < dur) {
      const frase = 1.0 + r() * 2.6, fin = Math.min(dur, t + frase), t0f = t;
      let f1a = 500, f2a = 1500;
      while (t < fin) {
        const d = 0.11 + r() * 0.17, m = d * SR | 0, i0 = t * SR | 0, av = (t - t0f) / frase;
        const f0 = base * (1 + 0.20 * (r() - 0.5) - 0.12 * av), f1b = 320 + r() * 460, f2b = 950 + r() * 1350, amp = 0.45 + r() * 0.55;
        if (r() < 0.42) soplo(o, sil, t, 0.04, 0.05 * gan);
        for (let j = 0; j < m && i0 + j < n; j++) {
          const u = j / m;
          if (j % 48 === 0) { const c1 = coef('bp', lerp(f1a, f1b, Math.min(1, u * 2.5)), 5), c2 = coef('bp', lerp(f2a, f2b, Math.min(1, u * 2.5)), 7); F[0].c = c1; F[1].c = c2; }
          ph += f0 * (1 + 0.012 * Math.sin(j * 0.0009)) / SR; ph -= Math.floor(ph);
          tilt += ((2 * ph - 1) - tilt) * 0.3;                       // diente de sierra suavizado: la fuente glotal
          let y = 0;
          for (let q = 0; q < 3; q++) { const s = F[q], c = s.c, yy = c[0] * tilt + c[1] * s[0] + c[2] * s[1] - c[3] * s[2] - c[4] * s[3]; s[1] = s[0]; s[0] = tilt; s[3] = s[2]; s[2] = yy; y += yy * (q === 0 ? 1 : q === 1 ? 1.7 : 1.3); }
          voz[i0 + j] = y * Math.sin(Math.PI * u) ** 1.3 * amp;
        }
        f1a = f1b; f2a = f2b;
        t += d * (0.82 + r() * 0.3);
      }
      t += 0.35 + r() * r() * 3.2;                                    // pausa: escucha al otro
    }
    for (let i = 0; i < n; i++) o[i] += voz[i] * gan;
  }
  pasa(o, 'lp', 4800, 0.7); pasa(o, 'hp', 130, 0.7);
  nivela(o, 0.085);
  for (let i = 0, F2 = 0.3 * SR | 0; i < F2; i++) { const a = i / F2; o[i] *= a; o[n - 1 - i] *= a; }     // las frases no cruzan la costura
  if (copas) {
    for (let k = 0; k < dur / 2.4; k++) {                             // copas que chocan y cubiertos sobre loza
      const t = r() * dur, f = 1700 + r() * 1700;
      if (r() < 0.55) { chirrido(o, t, f, f * 0.998, 0.5 + r() * 0.4, 0.035 + r() * 0.03, { atk: 0.0006, cae: 7, curva: 1, arm: 0.5 }); if (r() < 0.6) chirrido(o, t + 0.07 + r() * 0.05, f * 1.12, f * 1.118, 0.45, 0.025, { atk: 0.0006, cae: 8, curva: 1, arm: 0.4 }); }
      else for (let q = 0; q < 1 + r() * 3; q++) chirrido(o, t + q * (0.09 + r() * 0.1), 4800 + r() * 2500, 4700 + r() * 2000, 0.05, 0.012 + r() * 0.012, { atk: 0.0004, cae: 6, curva: 1 });
    }
  }
  return o;
}

/** Música suave de fiesta en la playa: cajón y bongó a 100 pulsos, bajo redondo y marimba (Do–Sol–La m–Fa). */
function fiesta(r) {
  const pulso = 0.6, semi = pulso / 4, compases = 8, dur = compases * 4 * pulso, n = dur * SR | 0, o = new Float32Array(n);
  const rb = blanco(SR, r), agudo = pasa(blanco(SR, r), 'hp', 6500, 0.8), medio = pasa(blanco(SR, r), 'bp', 2300, 1.1);
  const hum = () => (r() - 0.5) * 0.012;                               // manos humanas: nadie cae exacto
  const nota = m => 440 * 2 ** ((m - 69) / 12);
  const ACORDES = [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]];           // Do, Sol, La menor, Fa
  const marimba = (t, m, v) => { const f = nota(m), d = lim(260 / f, 0.25, 0.8); chirrido(o, t, f, f, d, v * 0.8, { atk: 0.003, cae: 4.2, curva: 1 }); chirrido(o, t, f * 4, f * 4, d * 0.35, v * 0.5, { atk: 0.002, cae: 6, curva: 1 }); chirrido(o, t, f * 10, f * 10, 0.05, v * 0.08, { atk: 0.001, cae: 6, curva: 1 }); };
  for (let c = 0; c < compases; c++) {
    const t0 = c * 4 * pulso, ac = ACORDES[c % 4], vuelta = c >= 4;
    for (let s = 0; s < 16; s++) {
      const t = t0 + s * semi + (s % 2 ? 0.018 : 0) + hum() + 0.02;   // un pelín atrasadas las débiles: columpio
      // cajón: grave en 1 y «y de 3», palmada en 2 y 4, toques fantasma entre medio
      if (s === 0 || s === 10 || (s === 7 && c % 2)) { chirrido(o, t, 92, 52, 0.20, 0.21, { atk: 0.002, cae: 5, curva: 0.5 }); soplo(o, rb, t, 0.008, 0.16); }
      else if (s === 4 || s === 12) { soplo(o, medio, t, 0.07, 0.95, { cae: 6 }); chirrido(o, t, 200, 170, 0.05, 0.10, { cae: 6 }); }
      else if (r() < 0.45) soplo(o, medio, t, 0.03, 0.18 + r() * 0.12, { cae: 7 });
      // bongó: respuestas al final de cada dos compases
      if (c % 2 === 1 && s >= 10 && r() < 0.75) { const f = s % 3 === 0 ? 300 : 410; chirrido(o, t, f * 1.06, f, 0.11, 0.16 + r() * 0.08, { atk: 0.001, cae: 5, curva: 0.4, arm: 0.12 }); }
      if (s % 2 === 0) soplo(o, agudo, t, 0.045, s % 4 === 2 ? 0.26 : 0.15, { atk: 0.004, cae: 5 });      // sonaja
      // bajo redondo
      const raiz = ac[0] - 12, bn = s === 0 ? raiz : s === 6 ? raiz + 7 : s === 8 ? raiz : s === 11 ? raiz + (ac[1] - ac[0]) : s === 14 ? raiz + 7 : null;
      if (bn !== null) { const f = nota(bn); chirrido(o, t, f, f, s === 0 ? 0.45 : 0.28, 0.15, { atk: 0.008, cae: 2.6, curva: 1 }); chirrido(o, t, f * 2, f * 2, 0.22, 0.08, { atk: 0.006, cae: 4, curva: 1 }); chirrido(o, t, f * 3, f * 3, 0.15, 0.03, { atk: 0.005, cae: 5, curva: 1 }); }
      // marimba: arpegio en corcheas, con una respuesta más aguda en la segunda vuelta
      if (s % 2 === 0) { const k = [0, 1, 2, 3, 2, 1, 2, 3][s / 2], m = (k < 3 ? ac[k] : ac[0] + 12) + 12; marimba(t, m, 0.17 + (s % 8 === 0 ? 0.05 : 0) + r() * 0.03); }
      if (vuelta && (s === 3 || s === 9 || s === 13) && r() < 0.8) marimba(t, ac[(s + c) % 3] + 24, 0.12);
      // guitarra: rasgueo a contratiempo, hacia abajo y hacia arriba
      if (s === 2 || s === 6 || s === 10 || s === 14 || (s === 15 && c % 2)) {
        const sube = s === 15, notas = [ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[0] + 24];
        for (let q = 0; q < 4; q++) cuerda(o, t + (sube ? 3 - q : q) * 0.011, nota(notas[q]), (s === 15 ? 0.14 : 0.2) * (0.8 + r() * 0.3), s % 4 === 2 ? 0.34 : 0.5, r, 0.62);
      }
    }
  }
  const gente = charla(r, dur, 5, false);
  for (let i = 0; i < n; i++) o[i] += gente[i] * 0.35;
  return nivela(o, 0.12, 0.9);
}

const TEX = {
  alberca(r) {                                                         // agua quieta que lame la orilla, con alguna burbuja
    const dur = 10, n = dur * SR, N = n + SR / 2 | 0, a = pasa(rosa(N, r), 'bp', 430, 0.6), b = pasa(rosa(N, r), 'bp', 1700, 0.8), e1 = vaiven(r, 0.21), e2 = vaiven(r, 0.33);
    for (let i = 0; i < N; i++) { const t = i / SR; a[i] = a[i] * (0.25 + 0.75 * e1(t) ** 2) + b[i] * 0.32 * e2(t) ** 3; }
    const o = cose(a, n);
    for (let k = 0; k < 20; k++) { const f = 320 + r() * 650; chirrido(o, r() * dur, f, f * (1.25 + r() * 0.5), 0.05 + r() * 0.07, 0.05 + r() * r() * 0.22); }
    return nivela(o, 0.075);
  },
  fuente(r) {                                                          // hilo de agua: borde infinito, fuente de patio
    const dur = 8, n = dur * SR, N = n + SR / 2 | 0, a = pasa(blanco(N, r), 'bp', 3200, 0.6), e = vaiven(r, 0.7);
    for (let i = 0; i < N; i++) a[i] *= 0.10 * (0.6 + 0.4 * e(i / SR));
    const o = cose(a, n);
    for (let k = 0; k < dur * 42; k++) { const f = 650 + r() * r() * 3200; chirrido(o, r() * dur, f, f * (1.2 + r() * 0.6), 0.012 + r() * 0.04, 0.03 + r() * 0.07); }
    return nivela(o, 0.08);
  },
  cascada(r) {
    const dur = 9, n = dur * SR, N = n + SR / 2 | 0, a = pasa(rosa(N, r), 'hp', 160, 0.7), g = pasa(marron(N, r), 'lp', 140, 0.7), c = pasa(blanco(N, r), 'bp', 2600, 0.5), j = pasa(blanco(N, r), 'lp', 11, 0.7), e = vaiven(r, 0.17);
    for (let i = 0; i < N; i++) a[i] = (a[i] * 1.6 + g[i] * 1.5 + c[i] * 0.22) * (1 + j[i] * 9) * (0.85 + 0.15 * e(i / SR));
    const o = cose(a, n);
    for (let k = 0; k < dur * 22; k++) { const f = 180 + r() * 700; chirrido(o, r() * dur, f, f * (1.3 + r() * 0.6), 0.03 + r() * 0.06, 0.04 + r() * 0.08); }
    return nivela(o, 0.15);
  },
  gotas(r) {                                                           // gotas que caen en un charco de cueva
    const dur = 9.5, n = dur * SR | 0, o = new Float32Array(n), rb = blanco(SR / 4 | 0, r);
    for (let t = 0.2; t < dur - 0.3;) {
      const f = 700 + r() * 1300, a = 0.25 + r() * 0.4;
      soplo(o, rb, t, 0.002, a * 0.25);
      chirrido(o, t, f, f * (1.5 + r() * 0.7), 0.10 + r() * 0.07, a, { atk: 0.0015, cae: 6, curva: 0.6 });
      if (r() < 0.4) chirrido(o, t + 0.07 + r() * 0.06, f * 1.4, f * 2.3, 0.07, a * 0.45, { atk: 0.0015, cae: 6, curva: 0.6 });
      t += 0.45 + r() * r() * 2.4;
    }
    return nivela(o, 0.05, 0.6);
  },
  fuego(r) {                                                           // brasero: rugido bajo que tiembla y chasquidos de leña
    const dur = 8.5, n = dur * SR | 0, N = n + (SR / 2 | 0), a = pasa(marron(N, r), 'lp', 240, 0.7), m = pasa(rosa(N, r), 'bp', 850, 0.6), j1 = pasa(blanco(N, r), 'lp', 6, 0.7), j2 = pasa(blanco(N, r), 'lp', 13, 0.7);
    for (let i = 0; i < N; i++) a[i] = a[i] * 1.1 * (1 + j1[i] * 14) + m[i] * 0.33 * (1 + j2[i] * 12);
    const o = cose(a, n), ch = new Float32Array(n), rb = blanco(SR / 2 | 0, r);
    for (let k = 0; k < dur * 9; k++) soplo(ch, rb, r() * dur, 0.0008 + r() * 0.005, 0.12 + 0.9 * r() ** 4, { atk: 0.0002, cae: 4 });
    pasa(ch, 'hp', 1300, 0.7); pasa(ch, 'lp', 7500, 0.7);
    for (let i = 0; i < n; i++) o[i] += ch[i];
    for (let k = 0; k < dur * 0.45; k++) { const t = r() * dur; chirrido(o, t, 150, 70, 0.04, 0.12, { cae: 5 }); soplo(o, rb, t, 0.012, 0.22, { cae: 5 }); }
    return nivela(o, 0.085);
  },
  grillos0(r) {                                                        // grillo de campo: chirridos de tres o cuatro pulsos
    const dur = 7.3, n = dur * SR | 0, o = new Float32Array(n), fc = 4550;
    for (let t = 0.05; t < dur - 0.2;) {
      const np = r() < 0.6 ? 3 : 4, a = 0.30 + r() * 0.08;
      for (let p = 0; p < np; p++) { const m = 0.012 * SR | 0, i0 = (t + p * 0.0175) * SR | 0; let ph = 0; for (let j = 0; j < m; j++) { const u = j / m; ph += TAU * fc * (1 - 0.025 * u) / SR; o[(i0 + j) % n] += Math.sin(ph) * Math.sin(Math.PI * u) ** 2 * a * (0.7 + 0.3 * p / np); } }
      t += 0.44 * (0.97 + r() * 0.06);
    }
    return o;
  },
  grillos1(r) {                                                        // grillo de árbol: trino largo que sube y baja
    const dur = 8.9, n = dur * SR | 0, o = new Float32Array(n), e = vaiven(r, 0.11); let ph = 0;
    for (let i = 0; i < n; i++) { const t = i / SR, u = (t * 41) % 1, b = Math.min(1, t / 0.6, (dur - t) / 0.6); ph += TAU * 3150 * (1 - 0.02 * u) / SR; o[i] = Math.sin(ph) * Math.sin(Math.PI * u) ** 2 * 0.22 * suave(0.25, 0.7, e(t)) * b * b * (3 - 2 * b); }
    return o;
  },
  grillos2(r) {                                                        // esperanza: tics suaves y altos, en grupos
    const dur = 6.1, n = dur * SR | 0, o = new Float32Array(n), x = pasa(blanco(SR, r), 'bp', 6300, 7);
    for (let t = 0.1; t < dur - 0.6;) { const k = 2 + (r() * 2 | 0); for (let q = 0; q < k; q++) soplo(o, x, t + q * 0.19, 0.03, 2.4, { atk: 0.006, cae: 3 }); t += 0.95 + r() * 0.5; }
    return o;
  },
  hojas(r) {                                                           // viento en palmas y hojas: racimos de roces
    const dur = 11, n = dur * SR, N = n + SR / 2 | 0, a = pasa(pasa(blanco(N, r), 'hp', 1700, 0.7), 'lp', 6500, 0.7), b = pasa(rosa(N, r), 'bp', 1000, 0.5), j = pasa(blanco(N, r), 'lp', 14, 0.7), g = vaiven(r, 0.13);
    for (let i = 0; i < N; i++) { const t = i / SR, racha = g(t) ** 2, tiembla = Math.min(1, Math.abs(j[i]) * 26); a[i] = (a[i] * 0.5 + b[i] * 1.1) * racha * (0.3 + 0.7 * tiembla); }
    return nivela(cose(a, n), 0.06, 0.5);
  },
  viento(r) {                                                          // viento abierto (cumbre, mirador)
    const dur = 13, n = dur * SR, N = n + SR / 2 | 0, a = pasa(rosa(N, r), 'bp', 360, 0.8), b = pasa(rosa(N, r), 'bp', 900, 1.2), s = pasa(blanco(N, r), 'bp', 1500, 7), g = vaiven(r, 0.09), g2 = vaiven(r, 0.23);
    for (let i = 0; i < N; i++) { const t = i / SR, k = g(t); a[i] = a[i] * 2.2 * (0.35 + 0.65 * k) + b[i] * 1.0 * g2(t) * k + s[i] * 0.10 * suave(0.6, 0.95, k); }
    return nivela(cose(a, n), 0.09);
  },
  submarino(r) {                                                       // bajo el agua: rumor grave, burbujas y crujidos de arrecife
    const dur = 12, n = dur * SR, N = n + SR / 2 | 0, a = pasa(marron(N, r), 'lp', 170, 0.7), e = vaiven(r, 0.15);
    for (let i = 0; i < N; i++) a[i] *= 1.3 * (0.65 + 0.35 * e(i / SR));
    const o = cose(a, n), ch = new Float32Array(n), rb = blanco(SR / 2 | 0, r);
    for (let t = 0.3; t < dur;) { const k = 2 + r() * 5 | 0; for (let q = 0; q < k; q++) { const f = 260 + r() * 500; chirrido(o, t + q * (0.05 + r() * 0.07), f, f * (1.7 + r() * 0.7), 0.06 + r() * 0.08, 0.05 + r() * 0.12, { cae: 4 }); } t += 0.5 + r() * 1.6; }
    for (let k = 0; k < dur * 16; k++) soplo(ch, rb, r() * dur, 0.0005 + r() * 0.0012, 0.2 + 1.2 * r() ** 4, { atk: 0.0001, cae: 4 });
    pasa(ch, 'hp', 2200, 0.7); pasa(ch, 'lp', 7000, 0.6);
    for (let i = 0; i < n; i++) o[i] += ch[i];
    return nivela(o, 0.10);
  },
  arrecife(r) {                                                        // camarones chasqueadores y un pez loro que raspa coral
    const dur = 9, n = dur * SR | 0, o = new Float32Array(n), rb = blanco(SR / 2 | 0, r), ras = pasa(blanco(SR, r), 'bp', 1900, 2.5);
    for (let k = 0; k < dur * 26; k++) soplo(o, rb, r() * dur, 0.0005 + r() * 0.0012, 0.08 + 0.7 * r() ** 4, { atk: 0.0001, cae: 4 });
    pasa(o, 'hp', 2400, 0.7);
    for (let t = 1; t < dur - 1; t += 1.6 + r() * 2.5) for (let q = 0; q < 2 + r() * 3; q++) soplo(o, ras, t + q * 0.16, 0.07 + r() * 0.05, 0.5, { atk: 0.01, cae: 3 });
    pasa(o, 'lp', 7000, 0.6);
    return nivela(o, 0.05, 0.45);
  },
  burbujas(r) {
    const dur = 7, n = dur * SR | 0, o = new Float32Array(n);
    for (let k = 0; k < dur * 11; k++) { const f = 300 + r() * r() * 1500; chirrido(o, r() * dur, f, f * (1.6 + r() * 0.8), 0.04 + r() * 0.08, 0.06 + r() * 0.16, { cae: 4 }); }
    return nivela(o, 0.07);
  },
  marina(r) {                                                          // drizas contra los mástiles, cabos que crujen, agua contra el casco
    const dur = 11.5, n = dur * SR | 0, o = new Float32Array(n), cr = pasa(blanco(SR * 2, r), 'bp', 380, 9);
    for (let t = 0.3; t < dur - 1;) { const k = 2 + r() * 5 | 0, f = 2300 + r() * 1900, d = 0.24 + r() * 0.2; for (let q = 0; q < k; q++) chirrido(o, t + q * d * (0.9 + r() * 0.2), f, f * 0.997, 0.16 + r() * 0.1, 0.05 + r() * 0.07, { atk: 0.0005, cae: 6, curva: 1, arm: 0.45 }); t += 1.2 + r() * 2.6; }
    for (let k = 0; k < 5; k++) soplo(o, cr, r() * dur, 0.35 + r() * 0.5, 1.6 + r(), { atk: 0.08, cae: 2 });
    for (let k = 0; k < 9; k++) { const t = r() * dur, f = 120 + r() * 160; chirrido(o, t, f, f * 1.6, 0.09, 0.18 + r() * 0.15, { cae: 4 }); }
    const ag = TEX.alberca(r); for (let i = 0; i < n; i++) o[i] += ag[i % ag.length] * 1.1;
    return nivela(o, 0.08);
  },
  murmullo: r => charla(r, 12, 7, true),
  charla: r => charla(r, 9, 3, false),
  fiesta,
  rosa: r => cose(rosa(SR * 5 + (SR / 2 | 0), r), SR * 5), blanco: r => blanco(SR * 2, r), marron: r => { const x = marron(SR * 6 + SR / 2 | 0, r); return cose(pasa(x, 'hp', 25, 0.7), SR * 6); },
  // ── Agua de casa (capa_agua.js): van al final para no mover el azar de las demás ──
  regadera(r) {                                                        // lluvia de regadera sobre azulejo: siseo parejo, golpeteo fino y el hueco del baño
    const dur = 8, n = dur * SR, N = n + SR / 2 | 0, a = pasa(blanco(N, r), 'bp', 4300, 0.45), b = pasa(rosa(N, r), 'bp', 950, 0.6), c = pasa(rosa(N, r), 'bp', 260, 1.1), e = vaiven(r, 0.4), j = pasa(blanco(N, r), 'lp', 30, 0.7);
    for (let i = 0; i < N; i++) a[i] = (a[i] * 0.42 + b[i] * 1.0 + c[i] * 0.55) * (0.90 + 0.10 * e(i / SR)) * (1 + j[i] * 5);
    const o = cose(a, n), rb = blanco(SR / 4 | 0, r);
    for (let k = 0; k < dur * 240; k++) soplo(o, rb, r() * dur, 0.0008 + r() * 0.0025, 0.02 + 0.16 * r() ** 3, { atk: 0.0002, cae: 4 });
    for (let k = 0; k < dur * 30; k++) { const f = 700 + r() * r() * 2600; chirrido(o, r() * dur, f, f * (1.2 + r() * 0.5), 0.010 + r() * 0.03, 0.02 + r() * 0.06); }
    return nivela(o, 0.11);
  },
  llave(r) {                                                           // chorro sobre porcelana: hilo claro, burbujas chicas y un zumbido del ovalín
    const dur = 7, n = dur * SR, N = n + SR / 2 | 0, a = pasa(blanco(N, r), 'bp', 2700, 0.7), b = pasa(rosa(N, r), 'bp', 640, 2.2), e = vaiven(r, 0.9);
    for (let i = 0; i < N; i++) a[i] = a[i] * 0.16 * (0.75 + 0.25 * e(i / SR)) + b[i] * 0.55;
    const o = cose(a, n);
    for (let k = 0; k < dur * 120; k++) { const f = 900 + r() * r() * 3600; chirrido(o, r() * dur, f, f * (1.15 + r() * 0.5), 0.006 + r() * 0.022, 0.03 + r() * 0.08); }
    return nivela(o, 0.08);
  },
  llenado(r) {                                                         // chorro grueso en agua honda: glogloteo grave con burbujas
    const dur = 9, n = dur * SR, N = n + SR / 2 | 0, a = pasa(rosa(N, r), 'bp', 520, 0.6), b = pasa(blanco(N, r), 'bp', 2100, 0.6), e = vaiven(r, 0.6);
    for (let i = 0; i < N; i++) a[i] = a[i] * 1.1 * (0.7 + 0.3 * e(i / SR)) + b[i] * 0.09;
    const o = cose(a, n);
    for (let k = 0; k < dur * 90; k++) { const f = 220 + r() * r() * 1500; chirrido(o, r() * dur, f, f * (1.3 + r() * 0.7), 0.02 + r() * 0.06, 0.05 + r() * 0.13, { cae: 4 }); }
    return nivela(o, 0.10);
  },
  desague(r) {                                                         // se va por la coladera: hilo que baja por el tubo, sorbos y glugluteo
    const dur = 6.5, n = dur * SR | 0, N = n + (SR / 2 | 0), a = pasa(rosa(N, r), 'bp', 380, 3.2), e = vaiven(r, 1.3);
    for (let i = 0; i < N; i++) a[i] *= 0.9 * e(i / SR) ** 2;
    const o = cose(a, n);
    for (let t = 0.1; t < dur - 0.6;) { const k = 3 + r() * 6 | 0, f0 = 150 + r() * 170; for (let q = 0; q < k; q++) chirrido(o, t + q * (0.055 + r() * 0.03), f0 * (1 + q * 0.05), f0 * (1.9 + r() * 0.6), 0.05 + r() * 0.03, 0.16 + r() * 0.16, { cae: 4 }); t += 0.35 + r() * 0.7; }
    for (let k = 0; k < dur * 26; k++) { const f = 500 + r() * 1300; chirrido(o, r() * dur, f, f * 1.5, 0.02 + r() * 0.03, 0.02 + r() * 0.06); }
    return nivela(o, 0.085);
  },
};
const texturas = new Map();
function textura(nombre) {
  if (!texturas.has(nombre)) { const i = Object.keys(TEX).indexOf(nombre); texturas.set(nombre, TEX[nombre](azarDe(7001 + i * 131))); }
  return texturas.get(nombre);
}

// ═══ 2 · Cantos: cada especie arma su frase (curvas de tono y volumen) y nunca la repite igual ═══════════════
class Frase {
  constructor() { this.f = []; this.a = []; }
  silencio(d) { const n = Math.max(1, Math.round(d * CR)), f = this.f.length ? this.f[this.f.length - 1] : 1000; for (let i = 0; i < n; i++) { this.f.push(f); this.a.push(0); } return this; }
  /** Nota que resbala de f0 a f1. arco: joroba de tono a media nota; vib/trem: temblor de tono/volumen. */
  nota(d, f0, f1, amp, { curva = 1, arco = 0, vib = 0, vibHz = 0, trem = 0, tremHz = 0, atk = 0.014, rel = 0.03 } = {}) {
    const n = Math.max(4, Math.round(d * CR));
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), t = u * d;
      let f = f0 * (f1 / f0) ** (u ** curva) * (1 + arco * Math.sin(Math.PI * u)); if (vib) f *= 1 + vib * Math.sin(TAU * vibHz * t);
      let e = Math.min(1, t / atk, (d - t) / rel); e = e <= 0 ? 0 : Math.sin(e * Math.PI / 2) ** 2; if (trem) e *= 1 - trem * (0.5 + 0.5 * Math.sin(TAU * tremHz * t));
      this.f.push(f); this.a.push(e * amp);
    }
    this.a[this.a.length - 1] = 0; this.a[this.a.length - n] = 0;
    return this;
  }
  get dur() { return this.f.length / CR; }
}
const entre = (r, a, b) => a + r() * (b - a);
/** radio: hasta dónde se oye · ref: distancia de referencia · cada: segundos entre frases · cuando(h, noche) → actividad */
const diurno = (h, noche) => (1 - noche) * (0.35 + 1.25 * Math.exp(-((h - 6.7) ** 2) / 2.2) + 0.45 * Math.exp(-((h - 18.2) ** 2) / 3) - 0.15 * Math.exp(-((h - 13.5) ** 2) / 5));
const CANTOS = {
  zorzal: { radio: 140, ref: 6, cada: [9, 20], cuando: diurno, vol: 0.5, hace(r) {      // flauta dulce, frases que suben y bajan
    const F = new Frase(), n = 3 + (r() * 4 | 0), base = entre(r, 1900, 2500);
    for (let i = 0; i < n; i++) { const f = base * entre(r, 0.8, 1.3), s = i % 2 ? entre(r, 0.72, 0.9) : entre(r, 1.12, 1.4); F.nota(entre(r, 0.18, 0.36), f, f * s, entre(r, 0.6, 1), { curva: entre(r, 0.6, 1.6), arco: entre(r, -0.05, 0.08), atk: 0.03, rel: 0.06 }).silencio(entre(r, 0.07, 0.22)); }
    return { F, arm2: 0.07 }; } },
  calandria: { radio: 140, ref: 6, cada: [10, 22], cuando: diurno, vol: 0.5, hace(r) {   // silbidos ricos y resbalados
    const F = new Frase(), n = 4 + (r() * 4 | 0); let f = entre(r, 1500, 2300);
    for (let i = 0; i < n; i++) { const g = f * entre(r, 0.7, 1.45); F.nota(entre(r, 0.11, 0.28), f, g, entre(r, 0.6, 1), { curva: entre(r, 0.5, 2), arco: entre(r, -0.1, 0.16), atk: 0.02, rel: 0.045 }).silencio(entre(r, 0.04, 0.16)); f = lim(g * entre(r, 0.85, 1.2), 1300, 3000); }
    return { F, arm2: 0.14, arm3: 0.04 }; } },
  cardenal: { radio: 140, ref: 6, cada: [9, 18], cuando: diurno, vol: 0.45, hace(r) {    // «chiir, chiir» y luego «uit-uit-uit-uit»
    const F = new Frase(), a = entre(r, 3500, 4100), b = entre(r, 1900, 2300);
    for (let i = 0, n = 2 + (r() * 2 | 0); i < n; i++) F.nota(entre(r, 0.3, 0.42), a, b, 0.9, { curva: 0.7, atk: 0.03, rel: 0.05 }).silencio(entre(r, 0.09, 0.15));
    for (let i = 0, n = 4 + (r() * 5 | 0); i < n; i++) F.nota(0.085, b * 1.05, a * 0.9, 0.8 - i * 0.03, { curva: 1.4, atk: 0.012, rel: 0.02 }).silencio(0.05);
    return { F, arm2: 0.06 }; } },
  reinita: { radio: 100, ref: 5, cada: [12, 24], cuando: diurno, vol: 0.26, hace(r) {       // trino agudo que se acelera
    const F = new Frase(), n = 8 + (r() * 8 | 0), f = entre(r, 5200, 6800); let g = entre(r, 0.085, 0.11);
    for (let i = 0; i < n; i++) { F.nota(entre(r, 0.035, 0.055), f * 1.12, f * 0.86, 0.5 + 0.5 * i / n, { atk: 0.008, rel: 0.012 }).silencio(g); g *= 0.9; }
    F.nota(0.16, f * 0.9, f * 1.25, 0.9, { vib: 0.03, vibHz: 45, atk: 0.02, rel: 0.05 });
    return { F }; } },
  chipe: { radio: 100, ref: 5, cada: [10, 22], cuando: diurno, vol: 0.26, hace(r) {         // «suit-suit-suit-suiter»
    const F = new Frase(), n = 4 + (r() * 4 | 0), f = entre(r, 4200, 5200);
    for (let i = 0; i < n; i++) F.nota(0.10, f * (1 - 0.02 * i), f * 1.35, 0.8, { curva: 1.5, atk: 0.015, rel: 0.03 }).silencio(entre(r, 0.06, 0.09));
    F.nota(0.2, f * 1.3, f * 0.95, 0.9, { arco: 0.12, atk: 0.02, rel: 0.06 });
    return { F }; } },
  paloma: { radio: 140, ref: 6, pausa: 9, cada: [24, 50], cuando: (h, n) => (1 - n) * (0.5 + 0.4 * Math.exp(-((h - 12) ** 2) / 14)), vol: 0.26, hace(r) {     // «cu-cuúu-cu… cuuu»
    const F = new Frase(), f = entre(r, 470, 540);
    F.nota(0.17, f * 0.96, f, 0.6, { atk: 0.05, rel: 0.07 }).silencio(0.09).nota(0.40, f * 1.02, f * 1.07, 1, { arco: 0.05, atk: 0.08, rel: 0.12 }).silencio(0.10).nota(0.2, f, f * 0.97, 0.7, { atk: 0.05, rel: 0.08 }).silencio(0.22).nota(entre(r, 0.5, 0.7), f * 1.02, f * 0.93, 0.9, { atk: 0.1, rel: 0.25 });
    return { F, arm2: 0.22, arm3: 0.06, ruido: 0.05 }; } },
  momoto: { radio: 160, ref: 7, cada: [16, 34], cuando: (h, n) => (1 - n) * (0.3 + Math.exp(-((h - 6.3) ** 2) / 2) + 0.8 * Math.exp(-((h - 19) ** 2) / 2)), vol: 0.55, hace(r) {     // «jup-jup», grave y hueco
    const F = new Frase(), f = entre(r, 500, 570);
    for (let k = 0, n = 1 + (r() * 2 | 0); k < n; k++) { F.nota(0.15, f * 0.94, f, 0.9, { arco: 0.07, atk: 0.03, rel: 0.06 }).silencio(0.10).nota(0.17, f * 0.96, f * 0.9, 1, { arco: 0.06, atk: 0.03, rel: 0.08 }); if (k < n - 1) F.silencio(entre(r, 0.9, 1.6)); }
    return { F, arm2: 0.18, ruido: 0.03 }; } },
  cenzontle: { radio: 140, ref: 6, cada: [12, 26], cuando: diurno, vol: 0.42, hace(r) {  // inventa un motivo, lo repite, inventa otro
    const F = new Frase();
    for (let m = 0, nm = 2 + (r() * 2 | 0); m < nm; m++) {
      const notas = []; for (let i = 0, n = 2 + (r() * 2 | 0); i < n; i++) { const f = entre(r, 1900, 4300); notas.push([entre(r, 0.06, 0.16), f, f * entre(r, 0.75, 1.35), entre(r, 0.6, 1), entre(r, 0.5, 1.8), entre(r, 0.03, 0.07)]); }
      for (let k = 0, rep = 2 + (r() * 3 | 0); k < rep; k++) { for (const [d, f0, f1, a, c, g] of notas) F.nota(d, f0, f1, a, { curva: c, atk: 0.012, rel: 0.025 }).silencio(g); F.silencio(0.05); }
      F.silencio(entre(r, 0.15, 0.35));
    }
    return { F, arm2: 0.08 }; } },
  colibri: { radio: 16, ref: 0.8, cada: [5, 11], cuando: (h, n) => 1 - n, vol: 0.10, hace(r) {     // chips finísimos y el zumbido de las alas
    const F = new Frase(), f = entre(r, 6500, 8200);
    for (let i = 0, n = 3 + (r() * 4 | 0); i < n; i++) F.nota(0.03, f * 1.1, f * 0.9, entre(r, 0.6, 1), { atk: 0.006, rel: 0.012 }).silencio(entre(r, 0.07, 0.2));
    return { F, zumbido: entre(r, 42, 52) }; } },
  guacamaya: { radio: 380, ref: 14, pausa: 3.5, cada: [5, 10], cuando: (h, n) => 1 - n, vol: 0.34, hace(r) {   // graznido ronco, de lejos
    const F = new Frase(), f = entre(r, 360, 430);
    for (let i = 0, n = 1 + (r() * 3 | 0); i < n; i++) F.nota(entre(r, 0.28, 0.5), f * 1.1, f * 0.86, entre(r, 0.7, 1), { arco: 0.12, trem: 0.5, tremHz: entre(r, 55, 75), atk: 0.03, rel: 0.09 }).silencio(entre(r, 0.18, 0.4));
    return { F, gan: 2.4, onda: 'sawtooth', aspero: { hz: entre(r, 58, 72), prof: 70 }, formantes: [[1350, 1.6, 1], [2700, 2.5, 0.5]] }; } },
  loro: { radio: 260, ref: 9, cada: [3, 7], cuando: (h, n) => 1 - n, vol: 0.22, hace(r) {          // parloteo en vuelo
    const F = new Frase();
    for (let i = 0, n = 3 + (r() * 6 | 0); i < n; i++) { const f = entre(r, 850, 1400); F.nota(entre(r, 0.07, 0.15), f, f * entre(r, 0.8, 1.25), entre(r, 0.5, 1), { arco: 0.1, trem: 0.4, tremHz: 95, atk: 0.012, rel: 0.03 }).silencio(entre(r, 0.05, 0.22)); }
    return { F, gan: 4, onda: 'sawtooth', aspero: { hz: 105, prof: 120 }, formantes: [[2300, 2.2, 1], [3800, 3, 0.35]] }; } },
  gaviota: { radio: 300, ref: 10, pausa: 11, cada: [22, 55], cuando: (h, n) => 1 - n, vol: 0.25, hace(r) {     // «kiii-aa, kiaa kiaa kiaa»
    const F = new Frase(), f = entre(r, 780, 920);
    F.nota(entre(r, 0.45, 0.65), f * 0.85, f * 0.8, 1, { arco: 0.38, curva: 1.5, atk: 0.05, rel: 0.15 }).silencio(0.14);
    for (let i = 0, n = 2 + (r() * 5 | 0); i < n; i++) F.nota(0.2, f * 0.95, f * 0.72, 0.9 - i * 0.1, { arco: 0.3, atk: 0.025, rel: 0.07 }).silencio(entre(r, 0.08, 0.13));
    return { F, gan: 3.2, onda: 'sawtooth', formantes: [[1900, 2.4, 1], [3100, 3, 0.4]] }; } },
  buho: { radio: 240, ref: 10, cada: [13, 28], cuando: (h, n) => suave(0.55, 0.95, n), vol: 0.46, hace(r) {     // «juu… ju-júu… juuu»
    const F = new Frase(), f = entre(r, 320, 365), o = { arco: 0.025, atk: 0.06, rel: 0.12 };
    F.nota(0.32, f, f * 0.97, 0.8, o).silencio(0.42).nota(0.16, f, f, 0.6, o).silencio(0.10).nota(0.36, f * 1.03, f * 0.96, 1, o).silencio(0.5).nota(0.5, f, f * 0.93, 0.8, { ...o, rel: 0.25 });
    return { F, arm2: 0.10, ruido: 0.04 }; } },
  rana: { radio: 75, ref: 3.5, pausa: 0.25, cada: [1.6, 4.5], cuando: (h, n) => suave(0.35, 0.8, n), vol: 0.3, hace(r, e) {     // ranita: «co-quí»
    const F = new Frase(), k = 0.9 + dado(e?.n ?? 0, 5) * 0.25;                     // cada rana tiene su tono
    for (let i = 0, n = 1 + (r() * 3 | 0); i < n; i++) F.nota(0.09, 1230 * k, 1250 * k, 0.6, { atk: 0.012, rel: 0.03 }).silencio(0.055).nota(0.17, 1850 * k, 2600 * k, 1, { curva: 0.8, atk: 0.02, rel: 0.05 }).silencio(entre(r, 0.5, 0.9));
    return { F, arm2: 0.05 }; } },
};

/** Convierte una frase en nodos de audio que empiezan en t0. Devuelve cuándo termina. */
function emite(ctx, banco, destino, t0, c, vol) {
  const { F } = c, dur = F.dur, env = ctx.createGain(), fc = Float32Array.from(F.f), ac = Float32Array.from(F.a, v => v * vol * (c.gan || 1));
  env.gain.value = 0; env.gain.setValueCurveAtTime(ac, t0, dur);
  const osc = ctx.createOscillator(); osc.type = c.onda || 'sine'; osc.frequency.value = fc[0]; osc.frequency.setValueCurveAtTime(fc, t0, dur);
  const mezcla = ctx.createGain(); mezcla.gain.value = c.onda ? 0.5 : 1;
  osc.connect(mezcla);
  const vivos = [osc];
  for (const [k, g] of [[2, c.arm2], [3, c.arm3]]) if (g) { const o = ctx.createOscillator(), gg = ctx.createGain(); o.frequency.value = fc[0] * k; o.frequency.setValueCurveAtTime(fc.map(v => v * k), t0, dur); gg.gain.value = g; o.connect(gg).connect(mezcla); vivos.push(o); }
  if (c.aspero) { const m = ctx.createOscillator(), gm = ctx.createGain(); m.type = 'sawtooth'; m.frequency.value = c.aspero.hz; gm.gain.value = c.aspero.prof; m.connect(gm).connect(osc.frequency); vivos.push(m); }
  let cola = mezcla;
  if (c.formantes) { const suma = ctx.createGain(); for (const [f, q, g] of c.formantes) { const b = ctx.createBiquadFilter(), gg = ctx.createGain(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; gg.gain.value = g * 1.6; mezcla.connect(b).connect(gg).connect(suma); } cola = suma; }
  if (c.ruido) { const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = banco.blanco; s.loop = true; b.type = 'bandpass'; b.frequency.value = fc[fc.length >> 1] * 1.5; b.Q.value = 1.5; g.gain.value = c.ruido * 6; s.connect(b).connect(g).connect(env); s.start(t0, Math.random()); s.stop(t0 + dur + 0.05); }
  if (c.zumbido) {                                                    // alas del colibrí: sólo se oye muy de cerca
    const z = ctx.createOscillator(), lp = ctx.createBiquadFilter(), g = ctx.createGain(), d = dur + 0.8;
    z.type = 'sawtooth'; z.frequency.value = c.zumbido; z.frequency.setTargetAtTime(c.zumbido * 1.12, t0 + d * 0.4, 0.2); lp.type = 'lowpass'; lp.frequency.value = 900;
    g.gain.value = 0; g.gain.setTargetAtTime(vol * 0.7, t0, 0.12); g.gain.setTargetAtTime(0, t0 + d - 0.35, 0.1);
    z.connect(lp).connect(g).connect(destino); z.start(t0); z.stop(t0 + d + 0.3);
  }
  cola.connect(env).connect(destino);
  for (const o of vivos) { o.start(t0); o.stop(t0 + dur + 0.05); }
  return { fin: t0 + dur + (c.zumbido ? 1.1 : 0.08), osc };
}

// ═══ 3 · Mar que rompe: una ola es ruido que crece, revienta y se retira silbando ═══════════════════════════
function creaOla(ctx, banco, destino) {
  const s1 = ctx.createBufferSource(), lp = ctx.createBiquadFilter(), g1 = ctx.createGain(), s2 = ctx.createBufferSource(), hp = ctx.createBiquadFilter(), g2 = ctx.createGain();
  s1.buffer = banco.rosa; s1.loop = true; s2.buffer = banco.blanco; s2.loop = true;
  lp.type = 'lowpass'; lp.frequency.value = 420; lp.Q.value = 0.5; hp.type = 'bandpass'; hp.frequency.value = 4200; hp.Q.value = 0.45;
  g1.gain.value = 0; g2.gain.value = 0;
  s1.connect(lp).connect(g1).connect(destino); s2.connect(hp).connect(g2).connect(destino);
  s1.start(0, Math.random() * 4); s2.start(0, Math.random() * 1.5);
  return {
    para(t) { g1.gain.setTargetAtTime(0, t, 0.1); g2.gain.setTargetAtTime(0, t, 0.1); s1.stop(t + 0.8); s2.stop(t + 0.8); },
    /** Programa una ola que empieza a crecer en t0; devuelve cuándo debe empezar la siguiente. */
    ola(t0, fuerza, r) {
      const sube = 1.5 + r() * 1.3, tC = t0 + sube, cae = 2.6 + r() * 2.4, brillo = 2200 + r() * 2600;
      g1.gain.setTargetAtTime(0.75 * fuerza, t0, sube / 2.4);                   // el lomo que se acerca
      lp.frequency.setTargetAtTime(brillo * 0.55, t0 + sube * 0.4, sube / 3.5);
      g1.gain.setTargetAtTime(1.25 * fuerza, tC - 0.10, 0.06);                  // revienta
      lp.frequency.setTargetAtTime(brillo, tC - 0.12, 0.08);
      g1.gain.setTargetAtTime(0.07 * fuerza, tC + 0.22, cae / 3.2);             // se deshace
      lp.frequency.setTargetAtTime(360 + r() * 160, tC + 0.3, cae / 2.6);
      g2.gain.setTargetAtTime(0.6 * fuerza, tC - 0.08, 0.16);                  // espuma que sisea al retirarse
      g2.gain.setTargetAtTime(0, tC + 0.55, cae / 2.3);
      return tC + cae + r() * 2.6;
    },
  };
}

// ═══ 4 · Pasos ══════════════════════════════════════════════════════════════════════════════════════════════
function paso(ctx, banco, destino, t, piso, fuerza, r) {
  const grano = (buf, tipo, f, q, t0, atk, cae, amp) => {
    const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = buf; b.type = tipo; b.frequency.value = f; b.Q.value = q;
    g.gain.value = 0; g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(amp * fuerza, t0 + atk); g.gain.setTargetAtTime(0, t0 + atk, cae / 3);
    s.connect(b).connect(g).connect(destino); s.start(t0, r() * (buf.duration - 0.6), cae * 2.5 + atk + 0.1);
  };
  const golpe = (f0, f1, d, amp) => { const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + d); g.gain.value = 0; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(amp * fuerza, t + 0.004); g.gain.setTargetAtTime(0, t + 0.004, d / 3); o.connect(g).connect(destino); o.start(t); o.stop(t + d * 2.5); };
  if (piso === 'arena') { grano(banco.rosa, 'bandpass', 700 + r() * 300, 0.7, t, 0.018, 0.13, 0.55); grano(banco.blanco, 'bandpass', 2300 + r() * 800, 0.8, t + 0.05 + r() * 0.02, 0.03, 0.12, 0.045); }
  else if (piso === 'pasto') { grano(banco.rosa, 'bandpass', 1100 + r() * 400, 0.7, t, 0.01, 0.07, 0.6); for (let k = 0; k < 3; k++) grano(banco.blanco, 'bandpass', 3200 + r() * 2500, 1.2, t + 0.012 + r() * 0.08, 0.004, 0.025 + r() * 0.03, 0.07); }
  else if (piso === 'madera') { golpe(190 + r() * 50, 120, 0.07, 0.10); grano(banco.rosa, 'bandpass', 700 + r() * 250, 1.6, t, 0.003, 0.06, 1.1); grano(banco.blanco, 'bandpass', 2600, 1.2, t, 0.001, 0.014, 0.05); if (r() < 0.12) grano(banco.rosa, 'bandpass', 520 + r() * 300, 14, t + 0.03, 0.05, 0.2, 0.5); }
  else if (piso === 'agua') { grano(banco.rosa, 'bandpass', 900 + r() * 500, 0.6, t, 0.025, 0.28, 0.55); grano(banco.blanco, 'highpass', 3000, 0.6, t + 0.03, 0.03, 0.2, 0.03); golpe(380 + r() * 300, 800 + r() * 400, 0.07, 0.05); }
  else { golpe(140, 90, 0.04, 0.035); grano(banco.rosa, 'bandpass', 1300 + r() * 600, 0.9, t, 0.002, 0.035, 0.9); grano(banco.blanco, 'bandpass', 3600, 1.5, t + 0.002, 0.001, 0.014, 0.07); }   // piedra
}

// ═══ 5 · Medición (para las pruebas: no se puede oír, pero sí medir) ════════════════════════════════════════
function mide(x, bucle = false) {
  let pico = 0, s = 0, dc = 0, salto = 0, clics = 0, callado = 0;
  for (let i = 0; i < x.length; i++) { const v = x[i], a = Math.abs(v); if (a > pico) pico = a; s += v * v; dc += v; if (a < 1e-4) callado++; if (i) { const d = Math.abs(v - x[i - 1]); if (d > salto) salto = d; if (d > 0.5) clics++; } }
  const res = { seg: +(x.length / SR).toFixed(2), pico: +pico.toFixed(4), rms: +Math.sqrt(s / x.length).toFixed(4), rmsDb: +(10 * Math.log10(s / x.length + 1e-12)).toFixed(1), dc: +(dc / x.length).toFixed(5), saltoMax: +salto.toFixed(4), saltosDeClic: clics, silencio: +(callado / x.length).toFixed(3), inicio: +Math.abs(x[0]).toFixed(4), fin: +Math.abs(x[x.length - 1]).toFixed(4) };
  if (bucle) res.costura = +Math.abs(x[0] - x[x.length - 1]).toFixed(4);
  return res;
}

async function pixeles(url) {
  const img = new Image(); img.src = url; await img.decode();
  const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
  const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
  return { w: img.width, h: img.height, d: g.getImageData(0, 0, img.width, img.height).data };
}

// Qué textura usa cada tipo de fuente. ref: distancia de referencia (m); tope: cuántas a la vez; sub: sólo bajo el agua
const TIPOS = {
  agua: { tex: 'alberca', ref: 4, vol: 0.55, tope: 3 }, fuente: { tex: 'fuente', ref: 2.5, vol: 0.40, tope: 2 }, cascada: { tex: 'cascada', ref: 7, vol: 0.8, tope: 2, aire: true },
  gotas: { tex: 'gotas', ref: 4, vol: 0.42, tope: 2 }, fuego: { tex: 'fuego', ref: 2.2, vol: 0.55, tope: 3 }, viento: { tex: 'viento', ref: 12, vol: 0.5, tope: 2 },
  hojas: { tex: 'hojas', ref: 9, vol: 0.55, tope: 3 }, grillos: { tex: 'grillos', ref: 5, vol: 0.34, tope: 4 }, murmullo: { tex: 'murmullo', ref: 6, vol: 0.40, tope: 2, aire: true },
  charla: { tex: 'charla', ref: 2.5, vol: 0.30, tope: 2 }, marina: { tex: 'marina', ref: 7, vol: 0.6, tope: 2 }, fiesta: { tex: 'fiesta', ref: 9, vol: 0.32, tope: 1, aire: true },
  regadera: { tex: 'regadera', ref: 1.6, vol: 0.55, tope: 2 }, llave: { tex: 'llave', ref: 1.0, vol: 0.42, tope: 2 }, llenado: { tex: 'llenado', ref: 1.3, vol: 0.5, tope: 1 }, desague: { tex: 'desague', ref: 1.0, vol: 0.42, tope: 2 },
  laguna: { tex: 'alberca', ref: 6, vol: 0.5, tope: 1, tono: 0.78 }, burbujas: { tex: 'burbujas', ref: 3, vol: 0.3, tope: 2, sub: true }, arrecife: { tex: 'arrecife', ref: 6, vol: 0.35, tope: 2, sub: true },
};
const DE_CUEVA = new Set(['gotas', 'agua', 'cascada', 'fuente', 'viento']);
const ALIAS = { alberca: 'agua', chorro: 'fuente', brasero: 'fuego', fogata: 'fuego', antorcha: 'fuego', gente: 'murmullo', bar: 'murmullo', musica: 'fiesta', gota: 'gotas', crujido: 'arrecife', coral: 'arrecife', burbuja: 'burbujas', arroyo: 'fuente', rio: 'cascada', palmas: 'hojas' };

export async function monta(mundo) {
  const { camara, amb, calidad } = mundo;
  const R = azarDe((Date.now() ^ 0x5eed) >>> 0);                       // el azar del sonido sí cambia en cada visita
  const baja = calidad.nombre === 'baja', MAX_BUCLES = { alta: 14, media: 11, baja: 7 }[calidad.nombre] ?? 12, MAX_CANTOS = { alta: 7, media: 6, baja: 4 }[calidad.nombre] ?? 6;
  const [mk, sv] = await Promise.all([pixeles('./datos/mascaras.png'), pixeles('./datos/selva.png')]);
  const { media } = D.meta, lado = 2 * media;
  const px = (im, x, z, canal) => im.d[(Math.min(im.h - 1, Math.max(0, Math.round((media + z) / lado * (im.h - 1)))) * im.w + Math.min(im.w - 1, Math.max(0, Math.round((x + media) / lado * (im.w - 1))))) * 4 + canal] / 255;
  const arena = (x, z) => px(mk, x, z, 0), jardin = (x, z) => px(mk, x, z, 2), selva = (x, z) => px(sv, x, z, 0), suelo = (x, z) => altura(x, -z);

  // ── Fuentes fijas del mundo ───────────────────────────────────────────────────────────────
  const CEL = 120, rejilla = new Map(), grandes = [], moviles = [];
  let nFuentes = 0;
  const clave = (x, z) => (Math.floor(x / CEL) + 512) * 1024 + Math.floor(z / CEL) + 512;
  /** Registra una fuente de sonido espacial: { pos: Vector3, tipo, radio (m), vol (0…1), horario?: 'noche'|'dia', movil? }. */
  function agrega(f) {
    if (!f || !f.pos) return null;
    const tipo = TIPOS[f.tipo] ? f.tipo : ALIAS[f.tipo];
    if (!tipo) return null;                                            // tipo desconocido: se ignora sin error
    const g = { pos: f.movil ? f.pos : new THREE.Vector3(f.pos.x, f.pos.y, f.pos.z), tipo, T: TIPOS[tipo], radio: f.radio ?? 30, vol: f.vol ?? 0.6, horario: f.horario || null, n: ++nFuentes, voz: null, movil: !!f.movil, viva: true, origen: f };
    if (g.movil) moviles.push(g); else if (g.radio > CEL) grandes.push(g);
    else { const k = clave(g.pos.x, g.pos.z); let l = rejilla.get(k); if (!l) rejilla.set(k, l = []); l.push(g); }
    return { quita() { g.viva = false; } };
  }
  const local = (p, x, y, z = 0) => { const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a); return new THREE.Vector3(p.e + x * c + y * s, p.h + z, -(p.n - x * s + y * c)); };
  const ranas = [];                                                    // sitios con agua dulce: ahí cantan las ranitas
  const dulce = (pos, n = 2) => { for (let i = 0; i < n; i++) { const a = dado(ranas.length, 3) * TAU, d = 4 + dado(ranas.length, 4) * 7, x = pos.x + Math.cos(a) * d, z = pos.z + Math.sin(a) * d; ranas.push({ id: 'rana' + ranas.length, n: ranas.length, voz: 'rana', pos: new THREE.Vector3(x, Math.max(suelo(x, z), pos.y - 1) + 0.2, z) }); } };
  for (const p of D.piezas) {
    const esp = p.tipo === 'villa' && p.variante === 1 ? -1 : 1, A = (x, y, z, tipo, radio, vol, extra) => { const pos = local(p, x * esp, y, z); agrega({ pos, tipo, radio, vol, ...extra }); return pos; };
    if (p.tipo === 'villa') dulce(A(-1.75, 7.5, 0.2, 'agua', 26, 0.55), 1), A(-1.75, 11, 0, 'fuente', 12, 0.5);
    else if (p.tipo === 'alberca') { for (const x of [-20, -2, 16]) A(x, 1, 0.1, 'agua', 45, 0.75); dulce(A(29, 3, 0.4, 'fuente', 16, 0.5), 3); A(-13, 0, 1.2, 'murmullo', 40, 0.55); A(-35, 0, 1.4, 'murmullo', 34, 0.5); }
    else if (p.tipo === 'horizonte') { A(-12, 22, 0.2, 'agua', 45, 0.7); A(12, 22, 0.2, 'agua', 45, 0.7); A(0, 28.2, -0.3, 'fuente', 22, 0.6); dulce(A(-29, 22, 0.5, 'fuente', 16, 0.5), 3); A(29, 22, 0.7, 'fuego', 26, 1); for (const x of [-40, -30, 30, 40]) A(x, 37.5, 0.6, 'fuego', 20, 0.8); A(0, 34, 1.2, 'murmullo', 36, 0.4); }
    else if (p.tipo === 'restaurante') { for (const a of [0.5, 1.2, Math.PI - 1.2, Math.PI - 0.5]) A(49.5 * Math.cos(a), -2 + 49.5 * Math.sin(a), -1.2, 'fuego', 22, 0.85); A(0, -15, 1.3, 'murmullo', 42, 0.75); A(-14, 22, 0.6, 'murmullo', 40, 0.6); A(15, 24, 0.2, 'murmullo', 40, 0.6); }
    else if (p.tipo === 'lobby') dulce(A(0, 8.5, 0.1, 'agua', 30, 0.5), 3), A(0, 14.5, 0.1, 'fuente', 16, 0.45);
    else if (p.tipo === 'spa') dulce(A(0, 7, 0.1, 'fuente', 26, 0.6), 3);
    else if (p.tipo === 'suite') { dulce(A(4, 6.6, 0.1, 'agua', 16, 0.4), 1); A(0.9, 7.1, 0.6, 'fuego', 14, 0.7); }
    else if (p.tipo === 'club_playa') A(0, 0, 1.6, 'murmullo', 36, 0.6);
    else if (p.tipo === 'club_nautico') A(0, 5, 1.5, 'murmullo', 30, 0.35);
    else if (p.tipo === 'marina') for (const y of [20, 75, 130]) A(0, y, 2.2, 'marina', 75, 0.36);
    else if (p.tipo === 'ala') A(0, -4, 16.5, 'murmullo', 26, 0.3);
    else if (p.tipo === 'mirador') A(0, 0, 3, 'viento', 90, 0.6);
    else if (p.tipo === 'cabina_spa') A(0, 3, 0.3, 'fuente', 9, 0.3);
  }
  // Hojas que suenan con el viento y grillos de noche, repartidos por donde hay vegetación
  for (let z = -media + 80, k = 0; z < media - 80; z += 46) for (let x = -media + 80; x < media - 80; x += 46, k++) {
    const qx = x + (dado(k, 1) - 0.5) * 30, qz = z + (dado(k, 2) - 0.5) * 30, h = suelo(qx, qz);
    if (h < 1.2) continue;
    const se = selva(qx, qz), ja = jardin(qx, qz), ar = arena(qx, qz), verde = Math.max(se, ja * 0.8, ar > 0.12 && ar < 0.9 && h > 1.7 ? 0.6 : 0);
    if (verde < 0.25) continue;
    agrega({ pos: { x: qx, y: h + (se > 0.3 ? 7 : 8), z: qz }, tipo: 'hojas', radio: 60, vol: 0.45 + 0.5 * verde });
    if (dado(k, 3) < 0.8) agrega({ pos: { x: qx + 11, y: h + 0.3, z: qz - 9 }, tipo: 'grillos', radio: 42, vol: 0.5 + 0.5 * dado(k, 4), horario: 'noche' });
    if (dado(k, 5) < 0.35) agrega({ pos: { x: qx - 14, y: h + 2.5, z: qz + 12 }, tipo: 'grillos', radio: 50, vol: 0.4 + 0.4 * dado(k, 6), horario: 'noche' });
  }
  // La orilla (donde rompen las olas) y el borde del arrecife (donde rompe el mar abierto), ángulo por ángulo
  const NC = 720, costa = [];
  for (let k = 0; k < NC; k++) {
    const th = k / NC * TAU, s = Math.sin(th), c = Math.cos(th);
    let r = 2560, rf = 2560; for (; r > 300; r -= 4) { const h = altura(s * r, c * r); if (h > -7 && rf === 2560) rf = r; if (h > 0) break; }
    costa.push({ s, c, r, rf });
  }
  const puntoCosta = (kf, v, campo = 'r', mas = 0) => { const k0 = Math.floor(kf), t = kf - k0, a = costa[((k0 % NC) + NC) % NC], b = costa[(((k0 + 1) % NC) + NC) % NC], r = lerp(a[campo], b[campo], t) + mas; return v.set(lerp(a.s, b.s, t) * r, 0.3, -lerp(a.c, b.c, t) * r); };
  // Calles (para el paso sobre adoquín) y muelles (madera)
  const calle = new Set();
  for (const r of mundo.capas.caminos?.rutas || []) {
    const k = Math.ceil(((r.ancho || 3) / 2 + 0.4) / 2), marca = (e, n) => { const i = Math.round(e / 2), j = Math.round(n / 2); for (let a = -k; a <= k; a++) for (let b = -k; b <= k; b++) calle.add((i + a) * 8192 + (j + b)); };
    for (let q = 0; q + 1 < r.pts.length; q++) { const [e0, n0] = r.pts[q], [e1, n1] = r.pts[q + 1], m = Math.max(1, Math.ceil(Math.hypot(e1 - e0, n1 - n0) / 1.5)); for (let u = 0; u <= m; u++) marca(lerp(e0, e1, u / m), lerp(n0, n1, u / m)); }
  }
  const madera = D.piezas.filter(p => ['marina', 'club_nautico', 'club_playa'].includes(p.tipo));

  // Texturas: se calculan de a poco mientras termina de cargar el mundo, para que el primer sonido no espere
  const cola = ['rosa', 'blanco', 'marron', 'hojas', 'alberca', 'fuente', 'fuego', 'grillos0', 'grillos1', 'grillos2', 'viento', 'murmullo', 'charla', 'marina', 'submarino', 'gotas', 'cascada', 'arrecife', 'burbujas', 'fiesta'];
  const adelanta = () => { const n = cola.shift(); if (n) { textura(n); setTimeout(adelanta, 60); } };
  setTimeout(adelanta, 400);

  // ── Motor (se crea con el primer gesto) ───────────────────────────────────────────────────
  let ctx = null, M = null, mudo = mundo.q?.get('sonido') === '0', vol = 0.85, fallo = null;
  const bufs = new Map();
  const bufer = nombre => { if (!bufs.has(nombre)) { const x = textura(nombre), b = ctx.createBuffer(1, x.length, SR); b.copyToChannel(x, 0); bufs.set(nombre, b); } return bufs.get(nombre); };
  const lista = nombre => texturas.has(nombre);
  const panner = (ref, x, y, z, cono) => { const p = ctx.createPanner(); p.panningModel = baja ? 'equalpower' : 'HRTF'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = 1; p.maxDistance = 10000; p.positionX.value = x; p.positionY.value = y; p.positionZ.value = z; return p; };

  function arranca() {
    if (ctx || fallo) return ctx;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      ctx = new AC({ latencyHint: 'interactive' });
    } catch (err) { fallo = err; console.warn('[sonido] este navegador no deja crear el audio:', err); return null; }
    const g = () => ctx.createGain();
    M = { mundo: g(), filtro: ctx.createBiquadFilter(), aire: g(), sub: g(), subEsp: g(), propio: g(), envio: g(), rev: ctx.createConvolver(), revG: g(), comp: ctx.createDynamicsCompressor(), tope: ctx.createDynamicsCompressor(), maestro: g(), ambiente: g() };
    M.filtro.type = 'lowpass'; M.filtro.frequency.value = 20000; M.filtro.Q.value = 0.4;
    // Reverberación: un impulso inventado (ruido que se apaga y se va opacando, con unos primeros rebotes)
    const nI = 2.6 * ctx.sampleRate | 0, imp = ctx.createBuffer(2, nI, ctx.sampleRate), ri = azarDe(99);
    for (let c = 0; c < 2; c++) {
      const d = imp.getChannelData(c); let lpv = 0, e = 0;
      for (let i = 0; i < nI; i++) { const t = i / ctx.sampleRate, k = 0.5 * Math.exp(-t * 6) + 0.06; lpv += ((ri() * 2 - 1) - lpv) * k; d[i] = lpv * Math.exp(-t / 0.42) * Math.min(1, t / 0.012); e += d[i] * d[i]; }
      for (const [ms, a] of [[11, 0.5], [19 + c * 4, -0.38], [31 - c * 3, 0.3], [47 + c * 5, -0.22]]) d[ms * ctx.sampleRate / 1000 | 0] += a * 0.05;
      const kk = 1 / Math.sqrt(e); for (let i = 0; i < nI; i++) d[i] *= kk;
    }
    M.rev.buffer = imp; M.envio.gain.value = 0.07; M.revG.gain.value = 0.9;
    M.mundo.gain.value = GAN; M.sub.gain.value = 0; M.subEsp.gain.value = 0; M.propio.gain.value = 0.8; M.ambiente.gain.value = GAN;
    M.comp.threshold.value = -15; M.comp.knee.value = 12; M.comp.ratio.value = 6; M.comp.attack.value = 0.004; M.comp.release.value = 0.22;
    M.maestro.gain.value = 0;
    M.mundo.connect(M.filtro); M.ambiente.connect(M.filtro); M.filtro.connect(M.aire).connect(M.comp);
    M.filtro.connect(M.envio).connect(M.rev).connect(M.revG).connect(M.comp);
    M.sub.connect(M.comp); M.subEsp.connect(M.sub); M.propio.connect(M.comp);
    M.tope.threshold.value = -5; M.tope.knee.value = 3; M.tope.ratio.value = 20; M.tope.attack.value = 0.001; M.tope.release.value = 0.12;      // tope final: nada satura
    M.comp.connect(M.tope).connect(M.maestro).connect(ctx.destination);
    banco = { rosa: bufer('rosa'), blanco: bufer('blanco'), marron: bufer('marron') };
    // Camas que siempre están: viento (estéreo, sin posición), mar abierto y fondo submarino
    const cama = (nombre, tipo, f, q, pan) => { const s = ctx.createBufferSource(), b = ctx.createBiquadFilter(), gg = g(), p = ctx.createStereoPanner(); s.buffer = bufer(nombre); s.loop = true; b.type = tipo; b.frequency.value = f; b.Q.value = q; gg.gain.value = 0; p.pan.value = pan; s.connect(b).connect(gg).connect(p); s.start(0, R() * 4); return { s, b, g: gg, p }; };
    camas = { vI: cama('rosa', 'bandpass', 420, 0.7, -0.65), vD: cama('rosa', 'bandpass', 470, 0.7, 0.65), silbo: cama('rosa', 'bandpass', 1300, 5, 0.1) };
    for (const c of Object.values(camas)) c.p.connect(M.ambiente);
    const sm = ctx.createBufferSource(), lpm = ctx.createBiquadFilter(), gm = g(); sm.buffer = banco.marron; sm.loop = true; lpm.type = 'lowpass'; lpm.frequency.value = 230; gm.gain.value = 0;
    marAbierto = { g: gm, pan: panner(70, 0, 0, 0) }; sm.connect(lpm).connect(gm).connect(marAbierto.pan).connect(M.mundo); sm.start(0, R() * 3);
    for (let i = 0; i < 3; i++) { const pan = panner(11, 0, 0, 0); pan.connect(M.mundo); olas.push({ pan, ola: creaOla(ctx, banco, pan), prox: ctx.currentTime + 0.4 + i * 2.3 + R(), des: (i - 1) * 3.1, v: new THREE.Vector3() }); }
    M.maestro.gain.setTargetAtTime(mudo ? 0 : vol, ctx.currentTime + 0.05, 0.6);                // entra suave
    ctx.onstatechange = () => { if (ctx.state === 'running') pasosAnt = mundo.jugador?.pasos ?? 0; };
    return ctx;
  }
  let banco = null, camas = null, marAbierto = null, subVoz = null;
  const olas = [];
  const gesto = () => { arranca(); if (ctx && ctx.state === 'suspended') ctx.resume(); };
  for (const ev of ['pointerdown', 'keydown', 'touchend', 'click']) addEventListener(ev, gesto, { capture: true, passive: true });
  document.addEventListener('visibilitychange', () => { if (!ctx) return; if (document.hidden) ctx.suspend(); else ctx.resume(); });      // pestaña oculta: silencio
  if (mundo.q?.get('audio') === 'auto') gesto();                        // pruebas automáticas (Chromium con autoplay permitido)

  // ── Voces en bucle: las fuentes fijas más presentes alrededor del oyente ──────────────────
  const voces = new Set(), cand = [];
  function abreVoz(f, ahora) {
    const T = f.T, nombre = T.tex === 'grillos' ? 'grillos' + (f.n % 3) : T.tex;
    if (!lista(nombre)) { if (!cola.includes(nombre)) textura(nombre); else return; }
    const s = ctx.createBufferSource(), g = ctx.createGain(), pan = panner(T.ref, f.pos.x, f.pos.y, f.pos.z);
    s.buffer = bufer(nombre); s.loop = true; s.playbackRate.value = (T.tono || 1) * (T.tex === 'fiesta' ? 1 : 0.93 + dado(f.n, 9) * 0.14);
    g.gain.value = 0;
    let lp = null;
    if (T.aire) { lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900; lp.Q.value = 0.4; s.connect(lp).connect(g); } else s.connect(g);
    g.connect(pan).connect(T.sub ? M.subEsp : M.mundo);
    s.start(ahora, dado(f.n, 8) * (s.buffer.duration - 0.1));
    f.voz = { f, s, g, pan, lp, nivel: 0 };
    voces.add(f.voz);
  }
  function cierraVoz(v, ahora) { v.g.gain.setTargetAtTime(0, ahora, 0.14); v.s.stop(ahora + 1); v.s.onended = () => v.pan.disconnect(); voces.delete(v); v.f.voz = null; }

  // ── Cantores ──────────────────────────────────────────────────────────────────────────────
  const agenda = new Map(), cantando = new Set(), conteo = {}, calla = {};
  let fichas = 1;
  function canta(e, C, d, ahora) {
    const c = C.hace(R, e), v = C.vol * (0.65 + R() * 0.35) * (Z.cueva ? 0.25 : 1);
    const pan = panner(C.ref, e.pos.x, e.pos.y, e.pos.z); pan.connect(M.mundo);
    const { fin } = emite(ctx, banco, pan, ahora + 0.03, c, v);
    conteo[e.voz] = (conteo[e.voz] || 0) + 1;
    const voz = { e, pan, fin, mueve: !e.oculto && !/^(rana|oc|col)/.test(e.id) };
    cantando.add(voz);
    return voz;
  }

  // ── Estado del oyente ─────────────────────────────────────────────────────────────────────
  const Z = { h: 0, costa: 999, selva: 0, jardin: 0, arena: 0, cueva: 0, sub: 0, noche: 0, hora: 12, viento: 0, act: 0 };
  const v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), adelante = new THREE.Vector3(), arriba = new THREE.Vector3();
  const vLaguna = new THREE.Vector3(0, 0.2, 0);
  agrega({ pos: vLaguna, tipo: 'laguna', radio: 55, vol: 0.8, movil: true });
  let tLento = 0, tCanto = 0, uLento = 0, uCanto = 0, pasosAnt = 0, pie = 1, enSueloAnt = true, ultimoPaso = 0, fuentesVistas = new WeakSet(), tFuentes = 0, charlas = new Map(), racha = 0.5, rachaObj = 0.5;
  const param = (p, v, t, tau) => p.setTargetAtTime(v, t, tau);

  function leeFuentesAjenas() {                                         // otras capas pueden llenar sus listas después de montar
    for (const [nombre, capa] of Object.entries(mundo.capas)) {
      if (!capa || nombre === 'sonido' || !Array.isArray(capa.fuentes)) continue;
      for (const f of capa.fuentes) if (f && typeof f === 'object' && !fuentesVistas.has(f)) { fuentesVistas.add(f); try { agrega(f); } catch (err) { /* una fuente mal hecha no detiene a las demás */ } }
    }
  }
  function actualizaCharlas(cam) {                                      // murmullo tenue junto a grupos de gente que platica
    const ps = mundo.capas.gente?.personas; if (!Array.isArray(ps)) return;
    const cerca = [];
    for (const p of ps) if (p?.pos && p.visible !== false && p.modo !== 'camina' && p.modo !== 'yoga' && p.modo !== 'recostado') { const d = p.pos.distanceToSquared(cam); if (d < 30 * 30) cerca.push([d, p]); }
    cerca.sort((a, b) => a[0] - b[0]);
    const usados = new Set();
    for (const [, p] of cerca) {
      if (usados.size >= 3) break;
      const junto = cerca.some(([, q]) => q !== p && q.pos.distanceToSquared(p.pos) < 3.2 * 3.2);
      if (!junto || [...usados].some(q => q.pos.distanceToSquared(p.pos) < 6 * 6)) continue;
      usados.add(p);
      if (!charlas.has(p)) { const pos = new THREE.Vector3(); charlas.set(p, { pos, h: agrega({ pos, tipo: 'charla', radio: 22, vol: 0.55, movil: true }) }); }
      charlas.get(p).pos.set(p.pos.x, p.pos.y + 1.5, p.pos.z);
    }
    for (const [p, c] of charlas) if (!usados.has(p)) { c.h.quita(); charlas.delete(p); }
  }

  function lento(cam, ahora, dt) {
    // Dónde está el oyente
    const hora = amb.hora ?? 12, elev = amb.elev ?? (amb.noche > 0.5 ? -20 : 30);
    Z.hora = hora; Z.noche = suave(13, -3, elev); Z.h = cam.y;
    Z.selva = selva(cam.x, cam.z); Z.jardin = jardin(cam.x, cam.z); Z.arena = arena(cam.x, cam.z);
    const kf = ((Math.atan2(cam.x, -cam.z) / TAU * NC) % NC + NC) % NC, ck = costa[Math.round(kf) % NC], rj = Math.hypot(cam.x, cam.z);
    Z.costa = Math.abs(rj - ck.r);
    if (suelo(cam.x, cam.z) < -0.2) vLaguna.set(cam.x + 2.5 * ck.c, 0.1, cam.z + 2.5 * ck.s);      // en el agua: te lame alrededor
    else puntoCosta(kf, vLaguna, 'r', 9);                                                       // en tierra: la laguna quieta, pasada la rompiente
    const jug = mundo.jugador;
    const sub = (jug?.sumergido ?? (cam.y < -0.1 && suelo(cam.x, cam.z) < cam.y - 0.05)) && cam.y < 0.05 ? 1 : 0;
    // Cueva: lo dice la capa de cuevas si sabe; si no, una fuente de gotas muy cerca
    let cueva = 0, sabe = false;
    const cv = mundo.capas.cuevas;
    if (cv && 'dentro' in cv && !jug?.libre) { sabe = true; try { cueva = (typeof cv.dentro === 'function' ? cv.dentro(cam) : cv.dentro) ? 1 : 0; } catch (err) { sabe = false; } }
    if (ahora > tFuentes) { tFuentes = ahora + 1.5; leeFuentesAjenas(); actualizaCharlas(cam); }

    // Candidatas: fuentes fijas cerca + las de radio grande + las móviles
    cand.length = 0;
    const junta = f => {
      if (!f.viva) return;
      const d = Math.hypot(f.pos.x - cam.x, f.pos.y - cam.y, f.pos.z - cam.z);
      if (!sabe && f.tipo === 'gotas' && d < Math.min(26, f.radio * 0.6)) cueva = 1;
      if (d > f.radio) return;
      let k = f.horario === 'noche' ? (f.tipo === 'fiesta' ? suave(18.9, 19.3, hora) + (hora < 2.5 ? 1 : 0) - (hora >= 2.5 && hora < 12 ? 1 : 0) : Z.noche) : f.horario === 'dia' ? 1 - Z.noche : 1;
      k = lim(k, 0, 1);
      if (f.T.sub && !sub) k = 0;
      if (Z.cueva && !DE_CUEVA.has(f.tipo)) k *= 0.22;                 // dentro de la cueva, lo de afuera llega apagado
      if (f.tipo === 'hojas') k *= 0.35 + 0.65 * racha;
      if (sub && f.tipo === 'laguna') k *= 0.3;
      f._d = d; f._g = f.vol * f.T.vol * k * suave(f.radio, f.radio * 0.55, d);
      f._p = f._g * f.T.ref / (f.T.ref + d) * (f.voz ? 1.3 : 1);
      if (f._p > 0.0006) cand.push(f);
    };
    const r = 100;
    for (let ix = Math.floor((cam.x - r) / CEL); ix <= Math.floor((cam.x + r) / CEL); ix++) for (let iz = Math.floor((cam.z - r) / CEL); iz <= Math.floor((cam.z + r) / CEL); iz++) { const l = rejilla.get((ix + 512) * 1024 + iz + 512); if (l) for (const f of l) junta(f); }
    for (const f of grandes) junta(f);
    for (let i = moviles.length - 1; i >= 0; i--) { const f = moviles[i]; if (!f.viva) { if (f.voz) cierraVoz(f.voz, ahora); moviles.splice(i, 1); } else junta(f); }
    cand.sort((a, b) => b._p - a._p);
    const cuenta = {}, elegidas = new Set();
    for (const f of cand) { if (elegidas.size >= MAX_BUCLES) break; const c = cuenta[f.tipo] || 0; if (c >= f.T.tope) continue; cuenta[f.tipo] = c + 1; elegidas.add(f); }
    for (const v of [...voces]) if (!elegidas.has(v.f)) cierraVoz(v, ahora);
    for (const f of elegidas) {
      if (!f.voz) abreVoz(f, ahora);
      const v = f.voz; if (!v) continue;
      param(v.g.gain, f._g, ahora, 0.25);
      if (v.lp) param(v.lp.frequency, lerp(16000, 450, suave(f.T.ref, f.radio * 0.8, f._d) ** 0.6), ahora, 0.3);     // de lejos, apagada y con graves
      if (f.movil) { param(v.pan.positionX, f.pos.x, ahora, 0.1); param(v.pan.positionY, f.pos.y, ahora, 0.1); param(v.pan.positionZ, f.pos.z, ahora, 0.1); }
    }

    // Cueva y agua: cuánto se apaga el mundo de afuera
    Z.cueva = cueva; Z.sub = sub;
    param(M.filtro.frequency, sub ? 420 : 20000, ahora, sub ? 0.08 : 0.2);
    param(M.aire.gain, sub ? 0.55 : 1, ahora, 0.15);
    param(M.envio.gain, sub ? 0.25 : cueva ? 0.6 : 0.07, ahora, 0.5);
    param(M.ambiente.gain, GAN * (cueva ? 0.22 : 1), ahora, 0.6);
    param(M.sub.gain, sub ? 1 : 0, ahora, sub ? 0.1 : 0.25);
    param(M.subEsp.gain, sub ? 1 : 0, ahora, 0.15);
    if (sub && !subVoz && lista('submarino')) { subVoz = ctx.createBufferSource(); subVoz.buffer = bufer('submarino'); subVoz.loop = true; const g = ctx.createGain(); g.gain.value = 0.36; subVoz.connect(g).connect(M.sub); subVoz.start(); }

    // Viento: rachas; más fuerte en lo alto y en la playa abierta, más quieto dentro de la selva
    if (R() < dt * 0.25) rachaObj = R();
    racha += (rachaObj - racha) * Math.min(1, dt * 0.35);
    const alto = suave(15, 330, cam.y), abierto = 1 - 0.55 * Z.selva;
    Z.viento = (0.022 + 0.05 * racha * abierto + alto * (0.07 + 0.11 * racha)) * (sub ? 0 : 1);
    param(camas.vI.g.gain, Z.viento * (0.8 + 0.4 * R()), ahora, 0.9); param(camas.vD.g.gain, Z.viento * (0.8 + 0.4 * R()), ahora, 0.9);
    param(camas.vI.b.frequency, 300 + 260 * racha + 250 * alto, ahora, 1.2); param(camas.vD.b.frequency, 340 + 240 * racha + 280 * alto, ahora, 1.5);
    param(camas.silbo.g.gain, alto * suave(0.55, 0.95, racha) * 0.12, ahora, 0.8); param(camas.silbo.b.frequency, 1100 + 500 * racha, ahora, 1.5);

    // Mar: tres rompientes en la orilla más cercana (resbalan contigo a lo largo de la playa) y el arrecife al fondo
    const arco = ck.r * TAU / NC;
    for (const o of olas) {
      puntoCosta(kf + o.des * 13 / arco, o.v, 'r', 2);
      param(o.pan.positionX, o.v.x, ahora, 0.3); param(o.pan.positionY, 0.3, ahora, 0.3); param(o.pan.positionZ, o.v.z, ahora, 0.3);
      if (ahora > o.prox - 0.25) o.prox = o.ola.ola(Math.max(ahora + 0.05, o.prox), 0.22 + 0.15 * R() + 0.07 * racha, R);
    }
    puntoCosta(kf, v1, 'rf', 30);
    param(marAbierto.pan.positionX, v1.x, ahora, 0.5); param(marAbierto.pan.positionY, 0, ahora, 0.5); param(marAbierto.pan.positionZ, v1.z, ahora, 0.5);
    param(marAbierto.g.gain, (Z.sub ? 0.10 : 0.40) * (1 - 0.7 * Z.selva) * (0.25 + 0.75 * suave(900, 120, Z.costa)) * (0.75 + 0.25 * Math.sin(ahora * 0.21) * Math.sin(ahora * 0.13 + 1)), ahora, 0.8);
  }

  function cantores(cam, ahora, dt) {
    // Actividad general: coro del amanecer, calma del atardecer, silencio de noche (salvo búho, ranas, grillos)
    const act = diurno(Z.hora, Z.noche);
    Z.act = act;
    fichas = Math.min(2.5, fichas + dt * (0.12 + 0.75 * act) * (Z.cueva ? 0.2 : 1));
    for (const v of [...cantando]) if (ahora > v.fin + 0.3) { v.pan.disconnect(); cantando.delete(v); }
    if (Z.sub) return;
    const E = mundo.capas.fauna?.emisores?.() || [];
    const revisa = (e, nocturno) => {
      const C = CANTOS[e.voz]; if (!C || !e.pos) return;
      const d = Math.hypot(e.pos.x - cam.x, e.pos.y - cam.y, e.pos.z - cam.z);
      if (d > C.radio) return;
      let a = agenda.get(e.id);
      if (!a) agenda.set(e.id, a = { prox: ahora + R() * C.cada[1] * 0.6, visto: ahora });
      a.visto = ahora;
      if (ahora < a.prox) return;
      const k = C.cuando(Z.hora, Z.noche);
      if (k < 0.03) { a.prox = ahora + 10 + R() * 20; return; }
      if (cantando.size >= MAX_CANTOS || (!nocturno && fichas < 1) || ahora < (calla[e.voz] || 0)) { a.prox = ahora + 0.6 + R() * 2.5; return; }
      calla[e.voz] = ahora + (C.pausa || 1.2) * (0.7 + R() * 0.6);
      if (!nocturno) fichas -= 1;
      const v = canta(e, C, d, ahora);
      a.prox = v.fin + entre(R, C.cada[0], C.cada[1]) / lim(k, 0.4, 1.5);
    };
    for (const e of E) revisa(e, e.voz === 'buho');
    if (Z.noche > 0.3) for (const e of ranas) if (Math.abs(e.pos.x - cam.x) < 70 && Math.abs(e.pos.z - cam.z) < 70) revisa(e, true);
    if (agenda.size > 400) for (const [k, a] of agenda) if (ahora - a.visto > 60) agenda.delete(k);
  }

  function pisa(cam, ahora) {
    const j = mundo.jugador; if (!j || j.libre) { pasosAnt = j?.pasos ?? 0; return; }
    const v = j.vel?.length?.() ?? 0, largo = v > 4 ? 1.15 : 0.74;
    let cae = false;
    if (j.enSuelo && !enSueloAnt && !j.nadando) cae = true;
    enSueloAnt = j.enSuelo;
    const anda = (j.pasos ?? 0) - pasosAnt >= largo && v > 0.3 && j.enSuelo;
    const brazada = j.nadando && v > 0.4 && ahora - ultimoPaso > 1.25;
    if (!anda && !cae && !brazada) { if ((j.pasos ?? 0) < pasosAnt) pasosAnt = j.pasos ?? 0; return; }
    pasosAnt = j.pasos ?? 0;
    if (ahora - ultimoPaso < 0.16) return;
    ultimoPaso = ahora;
    const x = j.pos.x, z = j.pos.z, h = suelo(x, z);
    let piso;
    if (j.nadando || (h < -0.08 && j.pos.y < 0.15)) piso = 'agua';
    else if (j.pos.y > h + 0.22) piso = madera.some(p => Math.hypot(p.e - x, -p.n - z) < (p.tipo === 'marina' ? 190 : 22)) && j.pos.y < 6 ? 'madera' : 'piedra';
    else if (calle.has(Math.round(x / 2) * 8192 + Math.round(-z / 2))) piso = 'piedra';
    else piso = arena(x, z) > 0.3 ? 'arena' : 'pasto';
    Z.piso = piso; Z.pasos = (Z.pasos || 0) + 1;
    const pan = ctx.createStereoPanner(); pie = -pie; pan.pan.value = pie * 0.14; pan.connect(Z.sub ? M.sub : M.propio);
    paso(ctx, banco, pan, ahora + 0.01, piso, (cae ? 1.5 : v > 4 ? 1.15 : 0.8 + R() * 0.25) * (j.nadando ? 0.7 : 1), R);
    setTimeout(() => pan.disconnect(), 1500);
  }

  return {
    agrega,
    /** true si el audio está sonando (ya hubo un gesto y no está silenciado). */
    get activo() { return !!ctx && ctx.state === 'running' && !mudo; },
    get listo() { return !!ctx && ctx.state === 'running'; },
    get silenciado() { return mudo; },
    /** Silencia (true) o devuelve el sonido (false). Llamarlo desde un botón también arranca el audio. */
    silencia(si = true) { mudo = !!si; if (!mudo) gesto(); if (ctx) M.maestro.gain.setTargetAtTime(mudo ? 0 : vol, ctx.currentTime, 0.12); return !mudo; },
    /** Volumen general 0…1. Sin argumento, lo devuelve. */
    volumen(v) { if (v === undefined) return vol; vol = lim(+v || 0, 0, 1); if (ctx && !mudo) M.maestro.gain.setTargetAtTime(vol, ctx.currentTime, 0.1); return vol; },
    arranca: gesto,
    // Para pruebas y para quien quiera colgar un analizador
    get ctx() { return ctx; },
    get salida() { return M?.maestro || null; },
    get buses() { return M; },
    estado: () => ({ corriendo: ctx?.state || 'sin crear', fuentes: nFuentes, voces: [...voces].map(v => ({ tipo: v.f.tipo, d: +v.f._d.toFixed(1), g: +v.f._g.toFixed(3), x: +v.f.pos.x.toFixed(1), y: +v.f.pos.y.toFixed(1), z: +v.f.pos.z.toFixed(1) })), cantando: [...cantando].map(v => ({ voz: v.e.voz, d: +Math.hypot(v.e.pos.x - camara.position.x, v.e.pos.z - camara.position.z).toFixed(0) })), zona: { ...Z }, ranas: ranas.length, cantos: { ...conteo } }),
    /** Renderiza fuera de línea `seg` segundos de un sonido y lo mide. nombre: textura, 'ola', 'viento', 'canto:<voz>', 'paso:<piso>'. */
    async laboratorio(nombre, seg = 4, crudo = false) {
      if (TEX[nombre]) { const x = textura(nombre); return crudo ? x : { nombre, bucle: true, ...mide(x, true) }; }
      const oc = new OfflineAudioContext(1, seg * SR | 0, SR), mk2 = n => { const x = textura(n), b = oc.createBuffer(1, x.length, SR); b.copyToChannel(x, 0); return b; };
      const b = { rosa: mk2('rosa'), blanco: mk2('blanco'), marron: mk2('marron') }, r = azarDe(4242);
      const [clase, cual] = nombre.split(':');
      if (clase === 'ola') { const o = creaOla(oc, b, oc.destination); let t = 0.2; while (t < seg - 1) t = o.ola(t, 0.5, r); }
      else if (clase === 'canto') { const C = CANTOS[cual]; let t = 0.15; while (t < seg - 0.3) { const c = C.hace(r, { n: 3 }); if (t + c.F.dur > seg - 0.1 && t > 0.2) break; t = emite(oc, b, oc.destination, t, c, C.vol).fin + 0.5; } }
      else if (clase === 'paso') { for (let t = 0.1, k = 0; t < seg - 0.6; t += 0.52, k++) paso(oc, b, oc.destination, t, cual, 0.9, r); }
      else return { nombre, error: 'no conozco ese sonido' };
      const buf = await oc.startRendering(), x = buf.getChannelData(0);
      return crudo ? x : { nombre, ...mide(x) };
    },
    sonidos: () => [...Object.keys(TEX).filter(k => !['rosa', 'blanco', 'marron'].includes(k)), 'ola', ...Object.keys(CANTOS).map(k => 'canto:' + k), ...['arena', 'pasto', 'madera', 'piedra', 'agua'].map(k => 'paso:' + k)],

    actualiza(dt) {
      if (!ctx || ctx.state !== 'running') return;
      const ahora = ctx.currentTime, cam = camara.position, L = ctx.listener;
      // El oyente es la cámara: posición y hacia dónde mira
      camara.getWorldDirection(adelante); arriba.set(0, 1, 0).applyQuaternion(camara.quaternion);
      const tf = ahora + Math.min(0.1, Math.max(0.016, dt));
      if (L.positionX) {
        L.positionX.linearRampToValueAtTime(cam.x, tf); L.positionY.linearRampToValueAtTime(cam.y, tf); L.positionZ.linearRampToValueAtTime(cam.z, tf);
        L.forwardX.linearRampToValueAtTime(adelante.x, tf); L.forwardY.linearRampToValueAtTime(adelante.y, tf); L.forwardZ.linearRampToValueAtTime(adelante.z, tf);
        L.upX.linearRampToValueAtTime(arriba.x, tf); L.upY.linearRampToValueAtTime(arriba.y, tf); L.upZ.linearRampToValueAtTime(arriba.z, tf);
      } else { L.setPosition(cam.x, cam.y, cam.z); L.setOrientation(adelante.x, adelante.y, adelante.z, arriba.x, arriba.y, arriba.z); }
      if (ahora >= tLento) { lento(cam, ahora, Math.min(2, ahora - uLento)); uLento = ahora; tLento = ahora + 0.25; }
      if (ahora >= tCanto) { cantores(cam, ahora, Math.min(2, ahora - uCanto)); uCanto = ahora; tCanto = ahora + 0.2; }
      for (const v of cantando) if (v.mueve && ahora < v.fin) { const p = v.e.pos; v.pan.positionX.linearRampToValueAtTime(p.x, tf); v.pan.positionY.linearRampToValueAtTime(p.y, tf); v.pan.positionZ.linearRampToValueAtTime(p.z, tf); }
      pisa(cam, ahora);
    },
  };
}
