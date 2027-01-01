// RLR · Isla La Encantada — Ricardo López Reyero
// Los sonidos de las cosas que se usan: cajones, llamas, campanas, tazas, el disco… Son recetas del taller (taller.js las suma a las
// suyas y las calcula en otro hilo); aquí sólo están las cuentas de cada una. Ni un archivo de audio: todo es ruido, senos y cuerdas.
//   mundo.capas.sonido.toca('campanilla', pos)       lo toca una vez         ?audio=auto en la dirección para oírlo sin tocar la página
// Las de arriba suenan una vez; las del final (disco, bocina, secadora, jacuzzi, hervor) se repiten sin costura y las usa TIPOS en capa_sonido.js.
export function toques({ SR, TAU, lim, blanco, rosa, pasa, cose, nivela, chirrido, soplo, cuerda, vaiven }) {
  const hoja = dur => new Float32Array(dur * SR | 0);
  /** Ruido filtrado con envolvente libre: f(u) de 0 a 1 a lo largo de la duración. */
  const roce = (o, r, t, d, tipo, hz, q, amp, f) => { const x = pasa(blanco(d * SR | 0, r), tipo, hz, q), i0 = t * SR | 0; for (let i = 0; i < x.length && i0 + i < o.length; i++) o[i0 + i] += x[i] * amp * f(i / x.length); };
  const loma = u => Math.sin(Math.PI * u) ** 1.4;
  /** Metal o vidrio que se queda vibrando: parciales [razón, volumen, segundos]. */
  const vibra = (o, t, f, amp, partes, late = 0) => { const i0 = t * SR | 0; for (const [k, a, d] of partes) { const n = Math.min(o.length - i0, d * 3 * SR | 0), w = TAU * f * k / SR; for (let i = 0; i < n; i++) o[i0 + i] += Math.sin(w * i) * a * amp * Math.exp(-i / (d * SR)) * Math.min(1, i / 40) * (late ? 1 - late * (0.5 + 0.5 * Math.sin(TAU * 4.1 * k * i / SR)) : 1); } };
  const apaga = (o, s = 0.02) => { const n = s * SR | 0; for (let i = 0; i < n; i++) o[o.length - 1 - i] *= i / n; return o; };
  const listo = (o, rms, pico) => apaga(nivela(o, rms, pico));
  const golpe = (o, r, t, hz, amp, d = 0.09) => { chirrido(o, t, hz * 1.5, hz, d, amp, { atk: 0.001, cae: 5 }); roce(o, r, t, 0.03, 'lp', 1800, 0.7, amp * 0.8, u => (1 - u) ** 3); };
  const madera = (r, dur, abre) => { const o = hoja(dur), d = dur - 0.16; roce(o, r, 0.01, d, 'bp', 520, 0.8, 0.5, u => loma(u) * (0.7 + 0.3 * Math.sin(u * 47))); roce(o, r, 0.01, d, 'bp', 1900, 1.4, 0.16, loma); golpe(o, r, abre ? 0.0 : d - 0.02, abre ? 210 : 120, abre ? 0.25 : 0.8); if (abre) golpe(o, r, d - 0.01, 150, 0.35); return o; };
  const vidrio = (o, t, f, a) => vibra(o, t, f, a, [[1, 1, 0.16], [2.32, 0.5, 0.10], [4.25, 0.28, 0.05]]);
  const gotea = (o, r, t0, d, f0, f1, amp) => { for (let t = t0; t < t0 + d;) { const u = (t - t0) / d, f = (f0 + (f1 - f0) * u) * (0.8 + r() * 0.5); chirrido(o, t, f, f * 1.7, 0.03 + r() * 0.03, amp * (0.4 + r() * 0.6), { cae: 4 }); t += 0.008 + r() * 0.022; } };

  /** Melodía de guitarra de nailon para el disco y la bocina: acordes en arpegio, bajo y una voz que canta encima. */
  const tonada = (r, { pulso, acordes, brillo, bajo }) => {
    const dur = acordes.length * 4 * pulso, o = hoja(dur), hz = n => 440 * 2 ** ((n - 69) / 12);
    acordes.forEach(([raiz, notas, canto], c) => {
      const t0 = c * 4 * pulso;
      cuerda(o, t0, hz(raiz - 12), bajo, pulso * 2.2, r, 0.3); cuerda(o, t0 + pulso * 2.5, hz(raiz - 5), bajo * 0.8, pulso * 1.5, r, 0.3);
      for (const [q, k] of [[0.5, 0], [1, 1], [1.5, 2], [2, 1], [2.5, 0], [3, 2], [3.5, 1]]) cuerda(o, t0 + q * pulso + r() * 0.012, hz(notas[k]), 0.30 + r() * 0.08, pulso * 1.6, r, brillo);
      canto.forEach((n, i) => { if (n) cuerda(o, t0 + i * 4 * pulso / canto.length + r() * 0.01, hz(n), 0.52, pulso * 2.4, r, brillo * 1.25); });
    });
    return o;
  };

  return {
    // Interruptores y llamas
    clic(r) { const o = hoja(0.12); golpe(o, r, 0.002, 950, 0.6, 0.02); golpe(o, r, 0.034, 620, 0.35, 0.025); return listo(o, 0.05, 0.5); },
    cerillo(r) { const o = hoja(1.0); roce(o, r, 0, 0.16, 'bp', 3800, 0.8, 0.5, u => u ** 0.5 * (1 - u * 0.3) * (0.6 + 0.4 * r())); roce(o, r, 0.13, 0.75, 'bp', 1300, 0.6, 0.9, u => Math.exp(-u * 5) * Math.min(1, u * 30)); return listo(o, 0.07, 0.6); },
    soplido(r) { const o = hoja(0.55); roce(o, r, 0, 0.45, 'bp', 900, 0.6, 0.9, u => loma(u ** 0.7)); roce(o, r, 0.05, 0.3, 'bp', 2600, 0.8, 0.25, loma); return listo(o, 0.06, 0.5); },
    fogon(r) { const o = hoja(1.6); roce(o, r, 0, 1.5, 'lp', 520, 0.7, 1.2, u => Math.min(1, u * 9) * Math.exp(-u * 3.2)); for (let k = 0; k < 16; k++) soplo(o, blanco(SR, r), 0.1 + r() * 1.2, 0.02, 0.3 + r() * 0.5, { cae: 9 }); return listo(o, 0.08, 0.7); },
    tele_clic(r) { const o = hoja(0.6); golpe(o, r, 0, 700, 0.3, 0.02); chirrido(o, 0.03, 420, 880, 0.3, 0.3, { atk: 0.02, cae: 2 }); return listo(o, 0.05, 0.5); },
    // Muebles
    cajon_abre: r => listo(madera(r, 0.75, true), 0.085, 0.7), cajon_cierra: r => listo(madera(r, 0.55, false), 0.10, 0.8),
    puerta_abre(r) { const o = hoja(0.8); roce(o, r, 0, 0.10, 'lp', 700, 0.7, 1.2, u => (1 - u) ** 2); golpe(o, r, 0.01, 90, 0.7, 0.12); roce(o, r, 0.08, 0.6, 'bp', 480, 0.6, 0.18, loma); for (let k = 0; k < 4; k++) vidrio(o, 0.25 + r() * 0.35, 2300 + r() * 1400, 0.10); return listo(o, 0.07, 0.7); },
    puerta_cierra(r) { const o = hoja(0.7); roce(o, r, 0, 0.3, 'bp', 420, 0.6, 0.16, loma); golpe(o, r, 0.28, 82, 1, 0.16); roce(o, r, 0.29, 0.12, 'lp', 500, 0.7, 1, u => (1 - u) ** 2); for (let k = 0; k < 5; k++) vidrio(o, 0.30 + r() * 0.12, 2300 + r() * 1700, 0.14); return listo(o, 0.08, 0.8); },
    puerta_mueble(r) { const o = hoja(0.8); golpe(o, r, 0.005, 420, 0.35, 0.03); roce(o, r, 0.04, 0.6, 'bp', 640, 0.8, 0.14, u => loma(u) * (0.7 + 0.3 * Math.sin(u * 31))); return listo(o, 0.045, 0.5); },
    puerta_mueble_c(r) { const o = hoja(0.6); roce(o, r, 0, 0.35, 'bp', 600, 0.8, 0.14, loma); golpe(o, r, 0.36, 150, 0.8, 0.09); golpe(o, r, 0.375, 520, 0.2, 0.02); return listo(o, 0.06, 0.6); },
    // Lo que se toma de un cajón (la ficha de cada cosa dice cuál le toca)
    tela_mano(r) { const o = hoja(0.32); roce(o, r, 0, 0.28, 'bp', 1600, 0.6, 0.5, loma); return listo(o, 0.03, 0.35); },
    abre_caja(r) { const o = hoja(0.4); golpe(o, r, 0.003, 1250, 0.4, 0.015); roce(o, r, 0.02, 0.2, 'bp', 900, 0.8, 0.18, loma); golpe(o, r, 0.24, 380, 0.25, 0.04); return listo(o, 0.04, 0.45); },
    cierra_caja(r) { const o = hoja(0.3); roce(o, r, 0, 0.12, 'bp', 900, 0.8, 0.15, loma); golpe(o, r, 0.13, 460, 0.6, 0.04); golpe(o, r, 0.135, 1500, 0.25, 0.012); return listo(o, 0.045, 0.5); },
    rocio(r) { const o = hoja(0.5); golpe(o, r, 0, 900, 0.2, 0.012); roce(o, r, 0.012, 0.34, 'hp', 4200, 0.6, 0.8, u => Math.min(1, u * 14) * Math.exp(-u * 3.2)); return listo(o, 0.045, 0.45); },
    reloj(r) { const o = hoja(4.1); for (let k = 0; k < 20; k++) vibra(o, 0.03 + k * 0.2, k % 2 ? 3100 : 3650, k % 2 ? 0.24 : 0.34, [[1, 1, 0.006], [1.62, 0.6, 0.004], [0.42, 0.5, 0.008]]); return listo(o, 0.018, 0.30); },
    cajita(r) { const o = hoja(6.4), hz = n => 440 * 2 ** ((n - 69) / 12), q = 0.29; [[79, 0], [84, 1], [88, 2], [86, 3], [84, 4], [83, 5], [84, 6], [79, 8], [76, 9], [81, 10], [84, 11], [83, 12], [81, 13], [79, 14], [84, 16]].forEach(([n, t]) => vibra(o, 0.05 + t * q + r() * 0.012, hz(n), 0.42, [[1, 1, 0.55], [3.01, 0.18, 0.12], [6.2, 0.08, 0.04]])); return listo(o, 0.05, 0.5); },
    tijeras(r) { const o = hoja(0.7); for (const t of [0.02, 0.30]) { roce(o, r, t, 0.15, 'bp', 5200, 1.6, 0.4, u => u * (1 - u) * 4); vibra(o, t + 0.15, 4100, 0.3, [[1, 1, 0.03], [1.5, 0.5, 0.02]]); } return listo(o, 0.04, 0.45); },
    cuchillo(r) { const o = hoja(0.9); roce(o, r, 0, 0.12, 'bp', 6200, 2, 0.25, loma); vibra(o, 0.05, 3350, 0.35, [[1, 1, 0.28], [2.71, 0.4, 0.12], [5.2, 0.15, 0.05]], 0.15); return listo(o, 0.03, 0.4); },
    llaves(r) { const o = hoja(0.8); for (let k = 0; k < 9; k++) vibra(o, 0.02 + r() * 0.45, 2700 + r() * 2600, 0.3 * (0.5 + r() * 0.5), [[1, 1, 0.05], [1.9, 0.5, 0.03]]); return listo(o, 0.04, 0.45); },
    cristal(r) { const o = hoja(1.1); vidrio(o, 0, 2100, 0.4); vibra(o, 0.002, 2640, 0.3, [[1, 1, 0.3], [2.3, 0.3, 0.12]]); return listo(o, 0.035, 0.4); },
    tela(r) { const o = hoja(0.6); roce(o, r, 0, 0.5, 'bp', 2300, 0.5, 0.5, u => loma(u) * (0.7 + 0.3 * Math.sin(u * 24))); return listo(o, 0.035, 0.4); },
    viento(r) { const o = hoja(0.8); for (let k = 0; k < 14; k++) golpe(o, r, 0.01 + k * 0.017, 1500 + r() * 500, 0.18, 0.01); roce(o, r, 0.24, 0.5, 'bp', 700, 0.6, 0.35, loma); return listo(o, 0.04, 0.4); },
    cartas(r) { const o = hoja(0.9); for (let k = 0; k < 24; k++) roce(o, r, 0.02 + k * 0.024, 0.02, 'bp', 2100 + k * 40, 1, 0.5, u => (1 - u) ** 3); golpe(o, r, 0.68, 600, 0.35, 0.03); golpe(o, r, 0.78, 560, 0.3, 0.03); return listo(o, 0.045, 0.5); },
    dados(r) { const o = hoja(1.0); for (let k = 0; k < 13; k++) golpe(o, r, 0.01 + k * 0.055 + r() * 0.03, 850 + r() * 900, 0.3 + r() * 0.3, 0.02); return listo(o, 0.05, 0.5); },
    fichas(r) { const o = hoja(0.7); for (let k = 0; k < 7; k++) { const t = 0.01 + r() * 0.5; golpe(o, r, t, 1250 + r() * 700, 0.4, 0.018); vibra(o, t, 2600 + r() * 600, 0.10, [[1, 1, 0.015]]); } return listo(o, 0.045, 0.5); },
    armonica(r) { const o = hoja(3.4), hz = n => 440 * 2 ** ((n - 69) / 12); [[[67, 72, 76], 0, 0.7], [[72, 76, 79], 0.7, 0.55], [[74, 77, 83], 1.25, 0.55], [[72, 76, 84], 1.8, 1.4]].forEach(([l, t, d]) => { for (const n of l) for (const [k, a] of [[1, 0.5], [2, 0.42], [3, 0.30], [4, 0.16], [5, 0.12]]) { const i0 = t * SR | 0, m = d * SR | 0; for (let i = 0; i < m; i++) { const s = i / SR; o[i0 + i] += Math.sin(TAU * hz(n) * k * s * 1.0015) * a * 0.10 * Math.min(1, i / 1400, (m - i) / 2200) * (0.84 + 0.16 * Math.sin(TAU * 5.2 * s)); } } }); return listo(o, 0.05, 0.4); },
    maraca(r) { const o = hoja(1.6); for (let k = 0; k < 8; k++) roce(o, r, 0.02 + k * 0.185, k % 2 ? 0.06 : 0.11, 'bp', 5200, 0.9, k % 2 ? 0.45 : 0.8, u => Math.min(1, u * 5) * (1 - u) ** 2); return listo(o, 0.05, 0.5); },
    muele(r) { const o = hoja(1.7); for (let k = 0; k < 46; k++) golpe(o, r, 0.02 + k * 0.034 + r() * 0.012, 420 + r() * 700, 0.14 + r() * 0.16, 0.015); roce(o, r, 0, 1.6, 'bp', 1500, 0.7, 0.16, u => loma(u) * (0.6 + 0.4 * Math.sin(u * 40))); return listo(o, 0.05, 0.5); },
    caja_teclas(r) { const o = hoja(1.25); [0, 0.13, 0.26, 0.39].forEach((t, i) => vibra(o, t, [1180, 1320, 1180, 1480][i], 0.4, [[1, 1, 0.035], [2, 0.2, 0.02]])); chirrido(o, 0.62, 140, 210, 0.34, 0.5, { atk: 0.02, cae: 1, arm: 0.5 }); golpe(o, r, 0.98, 170, 0.9); return listo(o, 0.08, 0.7); },
    caja_cierra(r) { const o = hoja(0.8); golpe(o, r, 0.02, 120, 1); vibra(o, 0.02, 640, 0.25, [[1, 1, 0.08], [2.7, 0.5, 0.05]]); chirrido(o, 0.25, 210, 140, 0.3, 0.45, { atk: 0.02, cae: 1, arm: 0.5 }); golpe(o, r, 0.56, 190, 0.5); return listo(o, 0.08, 0.8); },
    cortina(r) { const o = hoja(1.5); roce(o, r, 0, 1.4, 'bp', 1500, 0.5, 0.45, u => loma(u) * (0.75 + 0.25 * Math.sin(u * 60))); for (let k = 0; k < 24; k++) vibra(o, 0.05 + 1.2 * (k + r() * 0.6) / 24, 2600 + r() * 1500, 0.07, [[1, 1, 0.012], [1.7, 0.6, 0.008]]); return listo(o, 0.055, 0.5); },
    cojin(r) { const o = hoja(0.6); roce(o, r, 0, 0.5, 'lp', 620, 0.7, 1, u => Math.min(1, u * 14) * Math.exp(-u * 5)); roce(o, r, 0.02, 0.4, 'bp', 2200, 0.6, 0.12, loma); return listo(o, 0.05, 0.5); },
    aspas(r) { const o = hoja(0.9); golpe(o, r, 0, 800, 0.3, 0.02); roce(o, r, 0.03, 0.85, 'lp', 340, 0.7, 0.9, u => loma(u) * (0.6 + 0.4 * Math.sin(u * 26))); return listo(o, 0.05, 0.5); },
    // Servir y tomar
    servir(r) { const o = hoja(1.7); gotea(o, r, 0.05, 1.45, 420, 1050, 0.5); roce(o, r, 0.05, 1.45, 'bp', 1500, 0.8, 0.22, u => Math.min(1, u * 12) * (1 - u ** 6)); return listo(o, 0.08, 0.6); },
    cafetera(r) { const o = hoja(2.4); golpe(o, r, 0, 700, 0.3, 0.02); for (let t = 0.1; t < 2.1; t += 1 / 52) chirrido(o, t, 90, 70, 0.018, 0.4, { cae: 3 }); roce(o, r, 0.1, 2.0, 'bp', 2600, 0.6, 0.30, u => Math.min(1, u * 8) * (1 - u ** 5)); gotea(o, r, 0.7, 1.4, 700, 1200, 0.28); return listo(o, 0.07, 0.6); },
    hielos(r) { const o = hoja(1.3); for (let k = 0; k < 6; k++) vidrio(o, 0.03 + k * 0.11 + r() * 0.05, 1900 + r() * 1500, 0.4); gotea(o, r, 0.45, 0.8, 500, 1000, 0.35); return listo(o, 0.07, 0.6); },
    corcho(r) { const o = hoja(1.8); chirrido(o, 0, 260, 620, 0.07, 1.4, { atk: 0.001, cae: 3 }); roce(o, r, 0.01, 0.09, 'bp', 1200, 0.6, 0.9, u => (1 - u) ** 2); roce(o, r, 0.25, 1.5, 'hp', 4200, 0.7, 0.25, u => Math.min(1, u * 6) * Math.exp(-u * 2)); gotea(o, r, 0.3, 1.0, 600, 1300, 0.25); return listo(o, 0.07, 0.8); },
    // La fruta: el tirón que la suelta de su rama, la mordida que truena, la jugosa, la que no suena casi, la cáscara y el cuchillo
    arranca_fruta(r) { const o = hoja(0.8); roce(o, r, 0, 0.22, 'bp', 3200, 0.7, 0.35, loma); golpe(o, r, 0.20, 1500, 0.55, 0.012); roce(o, r, 0.21, 0.5, 'bp', 4200, 0.6, 0.55, u => Math.min(1, u * 9) * Math.exp(-u * 4.5) * (0.7 + 0.3 * Math.sin(u * 60))); return listo(o, 0.045, 0.45); },
    muerde_manzana(r) { const o = hoja(1.2); for (let k = 0; k < 9; k++) golpe(o, r, 0.01 + k * 0.016 + r() * 0.01, 1100 + r() * 1700, 0.5 - k * 0.03, 0.008); roce(o, r, 0, 0.17, 'bp', 2600, 0.7, 0.8, loma); for (const t of [0.42, 0.66, 0.88]) for (let k = 0; k < 4; k++) golpe(o, r, t + k * 0.022 + r() * 0.012, 700 + r() * 900, 0.13, 0.010); return listo(o, 0.045, 0.5); },
    muerde_jugosa(r) { const o = hoja(1.0); roce(o, r, 0, 0.16, 'bp', 1500, 0.9, 0.6, loma); gotea(o, r, 0.03, 0.22, 500, 1100, 0.35); roce(o, r, 0.24, 0.22, 'bp', 2100, 1.6, 0.4, u => loma(u) * (0.6 + 0.4 * Math.sin(u * 70))); for (const t of [0.56, 0.78]) roce(o, r, t, 0.10, 'bp', 1100, 0.9, 0.16, loma); return listo(o, 0.045, 0.45); },
    muerde_suave(r) { const o = hoja(0.8); roce(o, r, 0, 0.18, 'lp', 900, 0.8, 0.5, loma); for (const t of [0.34, 0.56]) roce(o, r, t, 0.12, 'bp', 1000, 0.9, 0.2, loma); return listo(o, 0.05, 0.32); },
    pela_fruta(r) { const o = hoja(1.1); for (const [t, d] of [[0, 0.28], [0.32, 0.24], [0.62, 0.32]]) { roce(o, r, t, d, 'bp', 2400, 0.9, 0.5, u => loma(u) * (0.75 + 0.25 * Math.sin(u * 130))); golpe(o, r, t, 1300, 0.12, 0.012); } return listo(o, 0.05, 0.4); },
    corta_fruta(r) { const o = hoja(0.7); roce(o, r, 0, 0.26, 'bp', 1900, 0.8, 0.5, u => u * (1 - u) * 4); golpe(o, r, 0.27, 420, 0.7, 0.03); gotea(o, r, 0.12, 0.2, 700, 1300, 0.15); return listo(o, 0.045, 0.45); },
    sorbo(r) { const o = hoja(0.75); roce(o, r, 0, 0.34, 'bp', 1700, 1.6, 0.6, u => loma(u) * (0.6 + 0.4 * Math.sin(u * 90))); chirrido(o, 0.44, 190, 120, 0.12, 0.6, { atk: 0.01, cae: 3 }); return listo(o, 0.045, 0.4); },
    mordida(r) { const o = hoja(0.5); for (let k = 0; k < 3; k++) roce(o, r, k * 0.13, 0.09, 'bp', 1500 - 330 * k, 1.1, 0.5 - 0.12 * k, u => loma(u) * (0.5 + 0.5 * Math.sin(u * 70))); return listo(o, 0.04, 0.4); },
    cubierto(r) { const o = hoja(0.4); golpe(o, r, 0, 900, 0.22, 0.02); chirrido(o, 0.01, 3100, 2850, 0.16, 0.16, { atk: 0.002, cae: 6 }); return listo(o, 0.03, 0.4); },
    copa_mesa(r) { const o = hoja(0.5); vidrio(o, 0, 1700, 0.3); golpe(o, r, 0, 300, 0.4, 0.04); return listo(o, 0.045, 0.5); },
    llave_agua(r) { const o = hoja(1.5); golpe(o, r, 0, 520, 0.3, 0.03); gotea(o, r, 0.08, 1.25, 600, 1250, 0.5); return listo(o, 0.07, 0.6); },
    riego(r) { const o = hoja(1.8); roce(o, r, 0.03, 1.7, 'bp', 3200, 0.5, 0.3, loma); for (let k = 0; k < 90; k++) chirrido(o, 0.1 + r() * 1.5, 1400 + r() * 2200, 900 + r() * 900, 0.012 + r() * 0.015, 0.2 + r() * 0.3, { cae: 5 }); return listo(o, 0.05, 0.5); },
    // Campanas y lo que se toca
    campanilla(r) { const o = hoja(2.2); for (let k = 0; k < 7; k++) vibra(o, k * 0.085 + r() * 0.02, 2350 * (k % 2 ? 1.004 : 1), 0.4 * (1 - k * 0.07), [[1, 1, 0.5], [2.76, 0.45, 0.25], [5.4, 0.2, 0.10]]); return listo(o, 0.06, 0.6); },
    toca_puerta(r) { const o = hoja(1.1); for (const [t, f] of [[0.02, 1], [0.24, 0.85], [0.46, 1]]) { golpe(o, r, t, 210, 0.9 * f, 0.05); golpe(o, r, t, 620, 0.3 * f, 0.02); } return listo(o, 0.06, 0.6); },   // tres nudillazos en madera
    timbre(r) { const o = hoja(2.4); golpe(o, r, 0, 1200, 0.3, 0.02); vibra(o, 0.004, 1975, 0.8, [[1, 1, 0.7], [2.01, 0.35, 0.4], [3.9, 0.3, 0.2], [6.2, 0.12, 0.08]]); return listo(o, 0.06, 0.65); },
    cuenco(r) { const o = hoja(7); golpe(o, r, 0, 240, 0.3, 0.05); vibra(o, 0.004, 236, 0.8, [[1, 1, 3.0], [1.006, 0.7, 3.0], [2.83, 0.5, 1.7], [5.4, 0.2, 0.8]], 0.25); return listo(o, 0.09, 0.6); },
    piano(r) { const o = hoja(2.6), f = 261.63; for (let k = 1; k < 9; k++) vibra(o, 0, f * k * (1 + 0.0004 * k * k), 0.9 / k ** 1.25, [[1, 1, 1.0 / k ** 0.55]]); roce(o, r, 0, 0.03, 'lp', 900, 0.7, 0.4, u => (1 - u) ** 2); return listo(o, 0.09, 0.7); },
    pagina(r) { const o = hoja(0.6); roce(o, r, 0, 0.42, 'bp', 2800, 0.6, 0.6, u => loma(u ** 0.8) * (0.5 + 0.5 * Math.abs(Math.sin(u * 21)))); roce(o, r, 0.36, 0.12, 'bp', 1500, 0.8, 0.6, u => (1 - u) ** 2); return listo(o, 0.05, 0.5); },
    globo(r) { const o = hoja(1.8); roce(o, r, 0, 1.7, 'bp', 700, 0.9, 0.5, u => Math.exp(-u * 2.4) * (0.6 + 0.4 * Math.sin(u * 60 * (1 - u * 0.5)))); return listo(o, 0.04, 0.4); },
    arena(r) { const o = hoja(1.6); golpe(o, r, 0.32, 320, 0.4, 0.05); roce(o, r, 0.35, 1.2, 'hp', 5200, 0.7, 0.3, u => Math.min(1, u * 10) * (1 - u)); return listo(o, 0.035, 0.45); },
    pelota(r) { const o = hoja(0.4); chirrido(o, 0, 330, 170, 0.2, 1, { atk: 0.001, cae: 5 }); vibra(o, 0, 610, 0.25, [[1, 1, 0.05]]); roce(o, r, 0, 0.04, 'bp', 1500, 0.8, 0.5, u => (1 - u) ** 2); return listo(o, 0.08, 0.7); },
    timon(r) { const o = hoja(1.5); for (let k = 0; k < 9; k++) golpe(o, r, 0.02 + 1.2 * (k / 9) ** 1.5, 260 + r() * 60, 0.35, 0.03); chirrido(o, 0.1, 190, 240, 0.9, 0.25, { atk: 0.1, cae: 1, arm: 0.7 }); return listo(o, 0.055, 0.6); },
    telefono(r) { const o = hoja(3.2); for (const t of [0.35, 1.75]) for (let i = 0, n = 0.8 * SR; i < n; i++) o[(t * SR | 0) + i] += (Math.sin(TAU * 440 * i / SR) + Math.sin(TAU * 480 * i / SR)) * 0.2 * Math.min(1, i / 300, (n - i) / 300); golpe(o, r, 0, 480, 0.35, 0.04); golpe(o, r, 2.9, 380, 0.4, 0.04); return listo(o, 0.045, 0.4); },
    lente(r) { const o = hoja(0.7); roce(o, r, 0, 0.5, 'bp', 1200, 1.1, 0.4, u => loma(u) * (0.7 + 0.3 * Math.sin(u * 70))); golpe(o, r, 0.5, 700, 0.35, 0.03); return listo(o, 0.045, 0.5); },
    aguja(r) { const o = hoja(1.1); golpe(o, r, 0.02, 180, 0.8, 0.06); for (let k = 0; k < 26; k++) soplo(o, blanco(SR, r), 0.1 + r() * 0.9, 0.006, 0.2 + r() * 0.5, { cae: 8 }); return listo(o, 0.045, 0.6); },
    encendido(r) { const o = hoja(0.8); vibra(o, 0, 660, 0.4, [[1, 1, 0.14]]); vibra(o, 0.14, 880, 0.4, [[1, 1, 0.16]]); vibra(o, 0.28, 1320, 0.4, [[1, 1, 0.22]]); return listo(o, 0.05, 0.5); },
    apagado(r) { const o = hoja(0.6); vibra(o, 0, 880, 0.4, [[1, 1, 0.12]]); vibra(o, 0.14, 587, 0.4, [[1, 1, 0.18]]); return listo(o, 0.05, 0.5); },

    // Se repiten sin costura
    disco(r) {                                                         // un disco viejo de guitarra, con su polvo en el surco
      const o = tonada(r, { pulso: 0.42, brillo: 0.42, bajo: 0.6, acordes: [[57, [64, 69, 72], [76, 0, 74, 72]], [62, [65, 69, 74], [77, 76, 74, 0]], [55, [62, 67, 71], [74, 0, 72, 71]], [60, [64, 67, 72], [72, 0, 67, 0]], [53, [60, 65, 69], [69, 72, 74, 0]], [59, [62, 65, 71], [74, 0, 71, 0]], [52, [59, 64, 68], [71, 0, 68, 71]], [57, [64, 69, 72], [69, 0, 0, 0]]] });
      const x = blanco(SR, r), n = o.length / SR; for (let k = 0; k < n * 9; k++) soplo(o, x, r() * n, 0.003 + r() * 0.004, 0.05 + r() * 0.16, { cae: 6 });
      return nivela(pasa(o, 'lp', 5200, 0.6), 0.10, 0.75);
    },
    bocina(r) {                                                        // para la azotea: compás de playa, guitarra clara, caja y shaker
      const pulso = 0.30, o = tonada(r, { pulso, brillo: 0.75, bajo: 0.75, acordes: [[60, [64, 67, 72], [79, 76, 0, 72]], [57, [64, 69, 72], [76, 0, 72, 74]], [65, [65, 69, 72], [77, 76, 74, 72]], [55, [62, 67, 71], [74, 0, 71, 74]], [60, [64, 67, 72], [76, 0, 79, 76]], [57, [64, 69, 72], [72, 74, 76, 0]], [62, [65, 69, 74], [77, 0, 74, 72]], [55, [62, 67, 71], [71, 74, 71, 0]]] });
      const x = pasa(blanco(SR, r), 'hp', 6000, 0.7), n = o.length / SR; for (let k = 0; k * pulso / 2 < n - 0.01; k++) { soplo(o, x, k * pulso / 2, 0.05, k % 2 ? 0.30 : 0.14, { atk: 0.006, cae: 6 }); if (k % 8 === 0) chirrido(o, k * pulso / 2, 120, 52, 0.18, 0.9, { cae: 4 }); if (k % 8 === 4 || k % 8 === 7) chirrido(o, k * pulso / 2, 420, 250, 0.08, 0.35, { cae: 5 }); }
      return nivela(o, 0.10, 0.75);
    },
    secadora(r) { const n = 2 * SR, o = pasa(rosa(n + SR / 4, r), 'bp', 900, 0.4); for (let i = 0; i < o.length; i++) o[i] = o[i] * 1.6 + 0.05 * Math.sin(TAU * 236 * i / SR) + 0.03 * Math.sin(TAU * 472 * i / SR); return nivela(cose(o, n), 0.10); },
    jacuzzi(r) { const n = 5 * SR, x = pasa(rosa(n + SR / 2, r), 'bp', 520, 0.45), v = vaiven(r, 0.4); for (let i = 0; i < x.length; i++) x[i] *= 0.8 + 0.4 * v(i / SR); const o = cose(x, n); for (let k = 0; k < 260; k++) { const f = 260 + r() * 700; chirrido(o, r() * 5, f, f * 1.6, 0.03 + r() * 0.04, 0.05 + r() * 0.10, { cae: 4 }); } return nivela(o, 0.10); },
    hervor(r) { const n = 4 * SR, o = cose(pasa(rosa(n + SR / 2, r), 'bp', 1400, 0.6), n); for (let k = 0; k < 220; k++) { const f = 300 + r() * 600; chirrido(o, r() * 4, f, f * 1.5, 0.02 + r() * 0.03, 0.05 + r() * 0.12, { cae: 5 }); } return nivela(o, 0.07); },

    // Buceo: el regulador, los broches y el propulsor (van al final: así las demás recetas conservan su azar)
    buceo_inhala(r) { const o = hoja(1.75); golpe(o, r, 0.0, 900, 0.12, 0.02); roce(o, r, 0.02, 1.55, 'bp', 1750, 0.9, 0.62, u => Math.min(1, u * 9) * (1 - u) ** 0.55); roce(o, r, 0.02, 1.5, 'hp', 4200, 0.7, 0.16, u => Math.min(1, u * 9) * (1 - u) ** 0.8); vibra(o, 0.03, 1240, 0.05, [[1, 1, 0.5], [1.51, 0.5, 0.3]]); return listo(o, 0.045, 0.5); },
    buceo_exhala(r) { const o = hoja(2.7); roce(o, r, 0, 0.8, 'lp', 520, 0.8, 0.55, u => Math.min(1, u * 14) * (1 - u)); for (let t = 0.02, k = 0; t < 2.45; k++) { const u = t / 2.45, f = 170 + r() * 420 + u * 260; chirrido(o, t, f, f * (1.5 + r() * 0.6), 0.03 + r() * 0.05, (0.75 - 0.6 * u) * (0.4 + r() * 0.6), { cae: 4 }); t += 0.010 + r() * (0.018 + 0.09 * u); } return listo(o, 0.075, 0.6); },
    buceo_broche(r) { const o = hoja(0.9); roce(o, r, 0, 0.42, 'bp', 2400, 0.7, 0.35, u => loma(u) * (0.6 + 0.4 * Math.sin(u * 90))); golpe(o, r, 0.46, 1500, 0.6, 0.02); golpe(o, r, 0.52, 1100, 0.45, 0.02); golpe(o, r, 0.74, 1700, 0.4, 0.02); return listo(o, 0.05, 0.6); },
    buceo_suelta(r) { const o = hoja(1.0); golpe(o, r, 0, 1600, 0.5, 0.02); roce(o, r, 0.05, 0.5, 'bp', 1500, 0.7, 0.35, loma); roce(o, r, 0.5, 0.4, 'hp', 3800, 0.7, 0.3, u => (1 - u) ** 2); golpe(o, r, 0.55, 260, 0.5, 0.05); return listo(o, 0.05, 0.6); },
    buceo_prende(r) { const o = hoja(1.1); golpe(o, r, 0, 700, 0.4, 0.02); chirrido(o, 0.06, 60, 210, 0.9, 0.5, { atk: 0.2, cae: 1.2 }); chirrido(o, 0.06, 121, 424, 0.9, 0.25, { atk: 0.2, cae: 1.2 }); vibra(o, 0.1, 1320, 0.12, [[1, 1, 0.2]]); return listo(o, 0.05, 0.5); },
    propulsor(r) { const n = 3 * SR, x = pasa(rosa(n + SR / 4, r), 'lp', 700, 0.6), v = vaiven(r, 0.35); for (let i = 0; i < x.length; i++) x[i] = x[i] * 0.55 * (0.75 + 0.25 * Math.sin(TAU * 21 * i / SR)) * (0.85 + 0.3 * v(i / SR)); const o = cose(x, n); for (let i = 0; i < n; i++) { const t = i / SR; o[i] += 0.10 * Math.sin(TAU * 84 * t) + 0.07 * Math.sin(TAU * 168 * t + 0.6) + 0.035 * Math.sin(TAU * 336 * t + 0.3 * Math.sin(TAU * 7 * t)) + 0.018 * Math.sin(TAU * 672 * t); } return nivela(o, 0.09); },
  };
}
