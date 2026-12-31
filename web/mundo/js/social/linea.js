// RLR · Isla La Encantada — Ricardo López Reyero
// La línea con la plaza (src/plaza.js): un WebSocket que se vuelve a conectar solo. Sin pantalla ni mundo.
//   const l = creaLinea({ enchufa, saludo, oye })   l.pide('di', {…}) → respuesta (truena con su motivo) · l.avisa([...]) sin esperar respuesta
//   l.viva · l.sube(sala, bytes) → id · l.baja(sala, id) → bytes · l.otra() vuelve a saludar (con otro avatar) · l.cuelga()
const _RLR = 'Ricardo López Reyero';
/** Ese avatar no es de esta cuenta, o ya no caben más: se entra con el de siempre. */
const DE_AVATAR = new Set(['perfil', 'muchos-avatares']);
/** Motivos por los que no tiene caso insistir. */
const NI_MODO = new Set(['cerrada', 'muchas-altas', 'muchos-aparatos', 'faltan-datos']);

export function creaLinea({ enchufa, api, saludo, oye, pase = () => '', alCambiar = () => {} }) {
  let ws = null, n = 0, vuelta = 0, reloj = 0, latido = 0, oido = 0, fin = false, vencido = null, ficha = ''; const esperan = new Map();
  const l = {
    viva: false,
    async conecta() {
      clearTimeout(reloj); if (fin || ws) return;
      if (vencido !== null) { if (pase() === vencido) { reloj = setTimeout(l.conecta, 3000); reloj.unref?.(); return; } vencido = null; vuelta = 0; }      // la sesión se venció: se espera a que vuelva a entrar (o a que salga de su cuenta)
      const mio = ws = enchufa(); oido = Date.now();
      mio.onmessage = e => {
        oido = Date.now(); if (e.data === 'pong') return; let m; try { m = JSON.parse(e.data); } catch { return; }
        if (m.t === 'r') { const x = esperan.get(m.n); esperan.delete(m.n); if (x) { clearTimeout(x.reloj); m.mal ? x.no(Object.assign(new Error(m.mal), { motivo: m.mal })) : x.si(m); } return; }
        try { oye(m); } catch (err) { console.error('[plaza]', err); }
      };
      mio.onclose = () => { if (ws === mio) caida(); }; mio.onerror = () => {};
      mio.onopen = async () => {
        const con = pase();
        try { const r = await pide('hola', await saludo()); if (ws !== mio) return; ficha = r.ficha; vuelta = 0; l.viva = true; oye({ ...r, t: 'dentro' }); alCambiar(true); }
        catch (err) { if (NI_MODO.has(err.motivo)) { fin = true; console.warn('[plaza] hoy no se entra:', err.motivo); alCambiar(false, err.motivo); } else if (err.motivo === 'pase') { vencido = con; alCambiar(false, 'pase'); } else if (DE_AVATAR.has(err.motivo)) await alCambiar(false, err.motivo); mio.close(); if (ws === mio) caida(); }
      };
      clearInterval(latido); latido = setInterval(() => { if (Date.now() - oido > 65000) { mio.close(); if (ws === mio) caida(); } else if (mio.readyState === 1) mio.send('ping'); }, 25000);
      latido.unref?.();
    },
    pide: (t, m) => pide(t, m), avisa(m) { if (l.viva && ws?.readyState === 1) ws.send(JSON.stringify(m)); },
    async sube(sala, bytes) { const r = await api(`/api/plaza/adjunto?sala=${sala}`, { method: 'POST', headers: { 'x-ficha': ficha }, body: bytes }); const j = await r.json(); if (j.mal) throw Object.assign(new Error(j.mal), { motivo: j.mal }); return j.id; },
    async baja(sala, id) { const r = await api(`/api/plaza/adjunto?sala=${sala}&id=${id}`, { headers: { 'x-ficha': ficha } }); if (!r.ok) throw Object.assign(new Error('adjunto'), { motivo: r.status === 404 ? 'no-existe' : 'red' }); return new Uint8Array(await r.arrayBuffer()); },
    otra() { const era = ws; if (era) { caida(); era.close(); } vuelta = 0; vencido = null; return l.conecta(); },
    cuelga() { fin = true; clearTimeout(reloj); clearInterval(latido); ws?.close(); },
  };
  function pide(t, m = {}) {
    return new Promise((si, no) => {
      if (ws?.readyState !== 1) return no(Object.assign(new Error('red'), { motivo: 'red' }));
      const i = ++n, reloj = setTimeout(() => { esperan.delete(i); no(Object.assign(new Error('red'), { motivo: 'red' })); }, 12000);
      esperan.set(i, { si, no, reloj }); ws.send(JSON.stringify({ ...m, t, n: i }));
    });
  }
  function caida() {
    const era = l.viva; ws = null; l.viva = false; clearInterval(latido); for (const x of esperan.values()) { clearTimeout(x.reloj); x.no(Object.assign(new Error('red'), { motivo: 'red' })); } esperan.clear(); if (era) { alCambiar(false); oye({ t: 'fuera' }); }
    if (!fin) { reloj = setTimeout(l.conecta, Math.min(30000, 800 * 2 ** vuelta++) * (0.7 + Math.random() * 0.6)); reloj.unref?.(); }
  }
  return l;
}
