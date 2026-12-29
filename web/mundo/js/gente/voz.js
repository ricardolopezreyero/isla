// RLR · Isla La Encantada — Ricardo López Reyero
// La voz de los habitantes. Primero la de ElevenLabs (la sirve /api/voz, conforme se genera: se empieza a oír antes de que
// termine de hablar); si no hay llave, se acabó el tope del día o falla la red, la del navegador, que no cuesta.
//   const l = voz.locutor(persona, { alHablar, alCallar })   una persona que va a decir algo
//   l.mas(textoHastaAhora)      se le va pasando lo que ya se escribió: dice cada oración en cuanto está completa
//   l.fin(textoCompleto)        lo que falte, y al terminar avisa con alCallar
//   voz.calla() · voz.despierta() (dentro de un toque: los celulares lo exigen) · voz.activa · voz.cambia()
//   voz.cual → 'elevenlabs' | 'navegador' | null (aún no se sabe)
const HZ = 24000, CORTA = 24;                     // oraciones más cortas que esto se juntan con la siguiente
const DE_MUJER = /paulina|m[oó]nica|sabina|helena|elena|laura|marisol|dalia|elvira|paloma|angelica|ang[eé]lica|francisca|isabela|soledad|female|mujer/i;
const DE_HOMBRE = /jorge|diego|juan|ra[uú]l|pablo|carlos|andr[eé]s|enrique|eddy|reed|rocko|grandpa|male|hombre/i;
const entre = (x, a, b) => Math.min(b, Math.max(a, x));

export function creaVoz(mundo) {
  const sintesis = 'speechSynthesis' in window ? window.speechSynthesis : null;
  let activa = localStorage.getItem('isla-voz') !== '0', voces = [], ctx = null, turno = 0, suenan = new Set(), corta = new AbortController(), libre = 0;
  let remota = mundo.q.get('voz') === 'navegador' ? false : null, primera = null, fallos = 0;       // null = aún no se sabe si hay
  const cargaVoces = () => { voces = sintesis ? sintesis.getVoices().filter(v => /^es/i.test(v.lang)) : []; };
  if (sintesis) { cargaVoces(); sintesis.addEventListener?.('voiceschanged', cargaVoces); }

  // ── ElevenLabs ──
  async function pide(p, texto) {
    if (remota === false) return null;
    const t0 = performance.now();
    try {
      const r = await fetch('/api/voz', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ id: p.id, texto }), signal: corta.signal });
      if (!r.ok || !r.body) { if ([401, 403, 404, 405, 429, 501, 503].includes(r.status) || ++fallos > 2) remota = false; return null; }
      remota = true; fallos = 0; if (primera == null) primera = performance.now() - t0;
      return r.body.getReader();
    } catch (err) { if (err?.name !== 'AbortError' && ++fallos > 2) remota = false; return null; }
  }
  /** Va encolando los pedazos de audio uno tras otro; se resuelve cuando se deja de oír. */
  async function suena(lector, mio, alEmpezar) {
    let resto = null, ultimo = null, empezo = false;
    for (;;) {
      let r; try { r = await lector.read(); } catch { break; }
      if (mio !== turno) return true; if (r.done) break;
      let b = r.value; if (resto != null) { const j = new Uint8Array(b.length + 1); j[0] = resto; j.set(b, 1); b = j; resto = null; }
      if (b.length & 1) { resto = b[b.length - 1]; b = b.subarray(0, b.length - 1); } if (!b.length) continue;
      const n = b.length >> 1, vista = new DataView(b.buffer, b.byteOffset, b.length), audio = ctx.createBuffer(1, n, HZ), x = audio.getChannelData(0);
      for (let i = 0; i < n; i++) x[i] = vista.getInt16(i * 2, true) / 32768;
      const f = ctx.createBufferSource(); f.buffer = audio; f.connect(ctx.destination);
      const t = Math.max(ctx.currentTime + (empezo ? 0.01 : 0.05), libre); f.start(t); libre = t + n / HZ; suenan.add(f); f.onended = () => suenan.delete(f); ultimo = libre;
      if (!empezo) { empezo = true; setTimeout(() => mio === turno && alEmpezar(), Math.max(0, (t - ctx.currentTime) * 1000)); }
    }
    if (ultimo == null) return false;
    while (mio === turno && ctx.currentTime < ultimo - 0.03) await new Promise(ok => setTimeout(ok, Math.min(400, Math.max(20, (ultimo - ctx.currentTime) * 1000))));
    return true;
  }

  // ── La del navegador ──
  function vozDe(p) {
    if (!voces.length) return { voz: null, propia: false };
    const suyas = voces.filter(v => (p.sexo === 'f' ? DE_MUJER : DE_HOMBRE).test(v.name) && !(p.sexo === 'f' ? DE_HOMBRE : DE_MUJER).test(v.name));
    const mx = (suyas.length ? suyas : voces).filter(v => /MX|US|419/i.test(v.lang)), de = mx.length ? mx : suyas.length ? suyas : voces;
    return { voz: de[p.id % de.length], propia: suyas.length > 0 };
  }
  const lee = (p, texto, alEmpezar) => new Promise(ok => {
    if (!sintesis) return ok();
    const { voz, propia } = vozDe(p), u = new SpeechSynthesisUtterance(texto);
    if (voz) { u.voice = voz; u.lang = voz.lang; } else u.lang = 'es-MX';
    u.pitch = entre((p.voz?.tono ?? 1) * (propia ? 1 : p.sexo === 'f' ? 1.12 : 0.82), 0.5, 1.6);      // si no hay voz de su sexo, al menos el tono la distingue
    u.rate = entre((p.voz?.ritmo ?? 1) * 1.04, 0.8, 1.3);
    u.onstart = alEmpezar; u.onend = u.onerror = () => ok();
    sintesis.speak(u);
  });

  const voz = {
    get activa() { return activa; }, get hay() { return !!sintesis || remota !== false; },
    get cual() { return remota ? 'elevenlabs' : remota === false ? 'navegador' : null; }, get primera() { return primera; },
    cambia() { activa = !activa; localStorage.setItem('isla-voz', activa ? '1' : '0'); if (!activa) voz.calla(); return activa; },
    despierta() {
      if (!activa || remota === false) return;
      try { ctx ||= new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); if (ctx.state === 'suspended') ctx.resume(); } catch { remota = false; }
    },
    calla() {
      turno++; corta.abort(); corta = new AbortController(); libre = 0;
      for (const f of suenan) { try { f.stop(); } catch { /* ya terminó */ } } suenan.clear();
      try { sintesis?.cancel(); } catch { /* nada */ }
    },
    locutor(p, { alHablar, alCallar } = {}) {
      const mio = turno; let dicho = 0, cola = Promise.resolve();
      const di = texto => {
        texto = texto.trim(); if (!texto || !activa || !/[\p{L}\d]/u.test(texto)) return;
        const flujo = ctx ? pide(p, texto) : Promise.resolve(null);              // se pide ya; se oye cuando le toque
        cola = cola.then(async () => {
          if (mio !== turno) return;
          const lector = await flujo; if (mio !== turno) return;
          if (!(lector && await suena(lector, mio, () => alHablar?.())) && mio === turno) await lee(p, texto, () => mio === turno && alHablar?.());
        });
      };
      return {
        mas(texto) {
          for (;;) { const m = /^[\s\S]*?[.!?…]+["»)]?(?=\s)/.exec(texto.slice(dicho)); if (!m) return;
            let l = m[0].length; while (l < CORTA) { const q = /^[\s\S]*?[.!?…]+["»)]?(?=\s)/.exec(texto.slice(dicho + l)); if (!q) return; l += q[0].length; }
            di(texto.slice(dicho, dicho + l)); dicho += l; }
        },
        fin(texto) { this.mas(texto); di(texto.slice(dicho)); dicho = texto.length; cola.then(() => { if (mio === turno) alCallar?.(); }); },
      };
    },
  };
  return voz;
}
