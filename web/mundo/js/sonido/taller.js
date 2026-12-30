// RLR · Isla La Encantada — Ricardo López Reyero
// Taller de sonidos continuos (oleaje, fuego, murmullo, fiesta…): cada receta calcula sus muestras una vez y se repiten sin costura.
// Las cuentas son pesadas (hasta 0.2 s), así que corren en un hilo aparte: este mismo archivo es la página y el ayudante.
//   lista(nombre) ¿ya está?   pide(nombre) promesa   textura(nombre) la calcula aquí mismo si falta (pruebas)
import { toques } from './toques.js';
export const TAU = Math.PI * 2, SR = 44100;
export const lerp = (a, b, t) => a + (b - a) * t;
export const lim = (x, a, b) => Math.min(b, Math.max(a, x));
export const suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export function azarDe(semilla) {
  let s = semilla >>> 0 || 1;
  return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ═══ 1 · Taller de texturas: sonidos continuos calculados una vez y repetidos sin costura ═══════════════════
export function blanco(n, r) { const x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = r() * 2 - 1; return x; }
export function rosa(n, r) {
  const x = new Float32Array(n); let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
  for (let i = 0; i < n; i++) {
    const w = r() * 2 - 1;
    b0 = 0.99886 * b0 + w * 0.0555179; b1 = 0.99332 * b1 + w * 0.0750759; b2 = 0.96900 * b2 + w * 0.1538520;
    b3 = 0.86650 * b3 + w * 0.3104856; b4 = 0.55000 * b4 + w * 0.5329522; b5 = -0.7616 * b5 - w * 0.0168980;
    x[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.11; b6 = w * 0.115926;
  }
  return x;
}
export function marron(n, r) { const x = new Float32Array(n); let y = 0; for (let i = 0; i < n; i++) { y = (y + 0.02 * (r() * 2 - 1)) / 1.02; x[i] = y * 3.5; } return x; }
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

/** Guitarra de playa: arpegio despacito, original (La m – Fa – Do – Sol, y a la vuelta Re m – Mi). Cada cuerda se pulsa y se apaga sola (Karplus-Strong). */
function guitarra(r) {
  const paso = 0.27, compases = 12, dur = compases * 8 * paso, n = dur * SR | 0, o = new Float32Array(n), nota = m => 440 * 2 ** ((m - 69) / 12);
  const ACORDES = { Am: [45, 57, 60, 64, 69], F: [41, 57, 60, 65, 69], C: [48, 55, 60, 64, 67], G: [43, 55, 59, 62, 67], Dm: [50, 57, 62, 65, 69], E: [40, 56, 59, 64, 68] };
  const VUELTA = ['Am', 'F', 'C', 'G', 'Am', 'F', 'C', 'G', 'Dm', 'Am', 'E', 'E'], DEDOS = [[0, 2, 3, 4, 3, 2, 3, 2], [0, 2, 4, 3, 2, 3, 4, 3], [0, 1, 3, 2, 4, 2, 3, 1]], CANTO = [[69, 72], [72, 69], [67, 64], [62, 67], [69, 71], [72, 77], [76, 72], [74, 71], [74, 77], [76, 72], [71, 68], [64, 68]];
  const pulsa = (t, m, v, seg) => {                                      // un pellizco de ruido que da vueltas en la cuerda y se va redondeando
    const f = nota(m), P = SR / f - 0.5, L = P | 0, fr = P - L, c = new Float32Array(L + 1), N = Math.min(n, seg * SR | 0), i0 = t * SR | 0; let y = 0, k = 0;
    for (let i = 0; i <= L; i++) { y += 0.42 * ((r() * 2 - 1) - y); c[i] = y; }
    const pierde = 0.5 ** (1 / (f * (m < 52 ? 1.1 : 0.62)));
    for (let i = 0; i < N; i++) { const a = c[k], b = c[(k + 1) % (L + 1)], x = a + (b - a) * fr; c[k] = pierde * (0.5 * (a + b)); if (++k > L) k = 0; o[(i0 + i) % n] += x * v * (i > N - 2000 ? (N - i) / 2000 : 1); }
  };
  for (let c = 0; c < compases; c++) {
    const A = ACORDES[VUELTA[c]], D = DEDOS[(c * 5 + (c >> 2)) % 3], t0 = c * 8 * paso;
    for (let s = 0; s < 8; s++) pulsa(t0 + s * paso + (r() - 0.5) * 0.016 + 0.02, A[D[s]], (s === 0 ? 0.95 : 0.50) * (0.85 + r() * 0.3), s === 0 ? 2.6 : 1.8);
    for (let q = 0; q < 2; q++) if (r() < 0.86) pulsa(t0 + (q ? 4 : 0) * paso + 0.03 + r() * 0.012, CANTO[c][q], 0.80 * (0.9 + r() * 0.2), 2.4);
  }
  pasa(o, 'hp', 75, 0.7); pasa(o, 'lp', 5200, 0.6); return nivela(o, 0.10);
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

export const TEX = {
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
  fiesta, guitarra,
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
  // Lo de servicio (edificios/capa_servicios.js): parejo, suave y sin costura, porque está montado sobre neopreno
  ventila(r) {                                                         // ventilador y compresor: aire que pasa por las aletas y un tono grave que apenas late
    const dur = 6, n = dur * SR, N = n + SR / 2 | 0, a = pasa(rosa(N, r), 'bp', 420, 0.5), b = pasa(blanco(N, r), 'bp', 1500, 0.5), e = vaiven(r, 0.4);
    for (let i = 0; i < N; i++) a[i] = a[i] * (0.85 + 0.15 * e(i / SR)) + b[i] * 0.07;
    const o = cose(a, n); for (let i = 0; i < n; i++) { const t = i / SR; o[i] += 0.05 * Math.sin(TAU * 58 * t) * (1 + 0.25 * Math.sin(TAU * 1.5 * t)) + 0.030 * Math.sin(TAU * 116 * t) + 0.008 * Math.sin(TAU * 348 * t); }
    return nivela(o, 0.07);
  },
  trafo(r) {                                                           // transformador, inversores y racks: 120 Hz con sus armónicos, muy quedo
    const dur = 4, n = dur * SR, N = n + SR / 2 | 0, o = cose(pasa(rosa(N, r), 'lp', 500, 0.6), n);
    for (let i = 0; i < n; i++) { const t = i / SR; o[i] = o[i] * 0.18 + 0.10 * Math.sin(TAU * 120 * t) + 0.045 * Math.sin(TAU * 240 * t + 0.6) + 0.02 * Math.sin(TAU * 480 * t + 1.1) + 0.008 * Math.sin(TAU * 720 * t); }
    return nivela(o, 0.05);
  },
  bombeo(r) {                                                          // bomba de alta presión: tres pistones y agua que corre por el tubo
    const dur = 5, n = dur * SR, N = n + SR / 2 | 0, a = pasa(rosa(N, r), 'bp', 300, 0.8), b = pasa(blanco(N, r), 'bp', 2600, 0.7);
    for (let i = 0; i < N; i++) { const t = i / SR, p = 0.5 + 0.5 * Math.sin(TAU * 18 * t); a[i] = a[i] * (0.55 + 0.45 * p * p) + b[i] * 0.06; }
    const o = cose(a, n); for (let i = 0; i < n; i++) o[i] += 0.05 * Math.sin(TAU * 54 * i / SR) + 0.03 * Math.sin(TAU * 90 * i / SR);
    return nivela(o, 0.08);
  },
};
Object.assign(TEX, toques({ SR, TAU, lim, blanco, rosa, pasa, cose, nivela, chirrido, soplo, cuerda, vaiven }));      // al final: el azar de cada receta sale de su lugar en la lista
const texturas = new Map(), esperan = new Map();
const calcula = nombre => TEX[nombre](azarDe(7001 + Object.keys(TEX).indexOf(nombre) * 131));
export const lista = nombre => texturas.has(nombre);
export function textura(nombre) { if (!texturas.has(nombre)) texturas.set(nombre, calcula(nombre)); return texturas.get(nombre); }

const ayudante = typeof window === 'undefined';
let hilo = null;
if (ayudante) self.onmessage = e => { const x = calcula(e.data); self.postMessage([e.data, x], [x.buffer]); };
export function pide(nombre) {
  if (lista(nombre)) return Promise.resolve();
  if (!esperan.has(nombre)) {
    let listo; esperan.set(nombre, Object.assign(new Promise(r => { listo = r; }), { listo }));
    if (!hilo) { hilo = new Worker(import.meta.url, { type: 'module' }); hilo.onmessage = ({ data: [n, x] }) => { texturas.set(n, x); esperan.get(n)?.listo(); esperan.delete(n); }; hilo.onerror = err => console.error('[sonido] taller', err.message); }
    hilo.postMessage(nombre);
  }
  return esperan.get(nombre);
}
