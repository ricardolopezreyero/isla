// RLR · Isla La Encantada — Ricardo López Reyero
// El cerebro del chat entre visitantes: quién está, con quién se platica, qué se puede leer. Sin pantalla (la pinta chat.js) y sin mundo (capa_visitantes.js).
//
// La regla de lo que se ve: cuando están Ana y Beto, se ve lo que AMBOS oyeron. Lo de ellos dos, abierto; lo que platicaron con más gente
// delante, doblado en un renglón («Con Caro · 12 mensajes»), menos lo de la reunión de ahora, que sigue a la vista cuando Caro se va.
// Lo que Ana y Beto se dijeron a solas NO aparece mientras Caro esté: ella no estuvo.
//
// Cada AVATAR mío es otra persona para todo esto: tiene su nombre, sus pláticas y sus llaves (p.perfiles · p.usa(id) · p.estrena({ nombre, avatar })).
// Con los HABITANTES y el personal es igual que con cualquiera: una sala de dos, cifrada y para siempre (p.anota(hab, quién, texto); habDe(número) da su nombre de sala).
// Una REACCIÓN y una CITA viajan dentro del mensaje cerrado y sólo dicen el número del otro mensaje, nunca su texto: así, si alguien borra el suyo, no queda copia en ningún lado.
//
//   p.con → con quiénes se platica ahora · p.grupo → el grupo abierto en el chat · p.renglones(grupo) → lo que se pinta
//   p.manda(grupo, { texto, fotos, audio, animado, cita }) · p.reacciona(m, '❤️') · p.reacciones(m) · p.borra(m) · p.antes(grupo) trae más viejo · p.sin() mensajes sin leer
import * as K from './cifrado.js';
import { creaLinea } from './linea.js';

const _RLR = 'Ricardo López Reyero', PAGINA = 40;
const HAB = /^hab-\d{8}$/, SOLO_EMOJI = /^[^\p{L}\p{N}\s<>]{1,24}$|^[\d#*]\uFE0F?\u20E3$/u;
export const esHab = id => HAB.test(id), habDe = n => 'hab-' + String(n).padStart(8, '0');
export const claveDe = con => [...new Set(con)].sort().join(',');

export function creaPlatica({ enchufa, api, llavero, avatar, nombre, pase = () => '', acepto = () => '', pos, de = () => undefined, habitante = () => null, alCambiar = () => {}, alOir = () => {} }) {
  const gente = new Map(), aqui = new Map(), salas = new Map(), porGrupo = new Map(), msgs = new Map(), hojas = new Map(), escriben = new Map(), solicitudes = new Map(), piden = new Map(), reac = new Map(), avisos = [];
  let hora = 0;                                                             // la última hora (del servidor) de la que se supo algo
  let yo = null, propuesto = null, corro = null, con = [], desde = Infinity, conoce = {}, listo; const ya = new Promise(r => { listo = r; });
  const cambia = que => { try { alCambiar(que); } catch (err) { console.error('[plática]', err); } };
  const anotaGente = l => { for (const g of l || []) gente.set(g.id, { ...gente.get(g.id), ...g }); };
  const linea = creaLinea({ enchufa, api, oye, pase, alCambiar: async (si, motivo) => { if (motivo === 'perfil' || motivo === 'muchos-avatares') { propuesto = null; await llavero.descarta(); return cambia(motivo); } cambia(motivo === 'pase' ? 'vencida' : motivo ? 'cerrada' : 'red'); }, saludo: async () => ({ ...(hora ? { desde: hora } : {}), invitado: llavero.invitado, pase: pase(), acepto: acepto() || undefined, nombre: propuesto?.nombre || nombre(), avatar: propuesto?.avatar || avatar(), yo: llavero.yo || undefined, nuevo: llavero.nuevo || undefined, de: de() || undefined, publica: llavero.actual.publica, pos: pos() }) });

  // ── Llaves ──
  const ponSala = s => { const x = { epoca: 0, leido: 0, ultimo: 0, sin: 0, crudas: new Map(), llaves: new Map(), ...salas.get(s.id), ...s }; x.con = x.con.slice().sort(); salas.set(x.id, x); porGrupo.set(claveDe(x.con), x.id); for (const h of x.con) if (HAB.test(h)) nombraHab(h); return x; };
  /** Cómo se llama un habitante: lo dice el censo de la isla; si ya no está ahí, como firmó lo último que dijo. */
  function nombraHab(id, firma) { const g = habitante(id) || (firma && !gente.get(id)?.nombre ? { nombre: firma } : null); if (g) gente.set(id, { ...gente.get(id), ...g, id, hab: true }); }
  /** Abre los sobres que le tocan a este aparato. Uno mal hecho, o con otra llave, no cuenta: se prueba el siguiente. */
  async function abreSobres(s, sobres) {
    for (const l of sobres || []) { const priv = llavero.privadas.get(l.kid); if (!priv || s.crudas.has(l.epoca)) continue; try { const c = await K.abreSobre(l.sobre, priv, K.amarreSobre(s.con, l.epoca, yo.id, l.kid)); if (await K.pruebaDe(c) !== l.prueba) throw new Error('otra llave'); const k = await K.paraUsar(c); s.crudas.set(l.epoca, c); s.llaves.set(l.epoca, k); } catch { /* no era para abrirse aquí */ } }
  }
  /** Pide las llaves de esas épocas, las que falten. */
  async function traeLlaves(s, epocas) { const l = [...new Set(epocas)].filter(e => e > 0 && !s.crudas.has(e)); for (let i = 0; i < l.length; i += 60) await abreSobres(s, (await calma('llaves', { sala: s.id, epocas: l.slice(i, i + 60) })).llaves); }
  const todas = s => Array.from({ length: Math.min(1200, s.epoca) }, (_, i) => s.epoca - i);
  /** Para lo que se pide en montón: si el servidor dice «muy seguido», se espera y se insiste. */
  async function calma(t, m) { for (let i = 0; ; i++) try { return await linea.pide(t, m); } catch (err) { if (err.motivo !== 'muy-seguido' || i > 5) throw err; await new Promise(r => setTimeout(r, 2600)); } }
  /** La sala de este grupo exacto, con llave buena para todos sus aparatos. La estrena si no existe. */
  async function salaDe(grupo) {
    const con = grupo.split(',');
    for (let i = 0; i < 4; i++) {
      const r = await linea.pide('abre', { con }); let s = r.sala && ponSala({ id: r.sala, con, epoca: r.epoca });
      if (s) await abreSobres(s, r.llaves); if (s && r.completa && s.llaves.has(r.epoca)) return s;
      const aparatos = r.aparatos || []; if (!aparatos.length) throw Object.assign(new Error('llave'), { motivo: 'llave' });
      revisaAparatos(aparatos); const cruda = K.llaveNueva(), epoca = r.epoca + 1, prueba = await K.pruebaDe(cruda), rota = !!s && r.completa;      // rota: está completa, pero lo que me tocó no abre
      const sobres = await Promise.all(aparatos.map(async a => { if (await K.kidDe(a.u) !== a.k) throw new Error('llave ajena'); return { p: a.p, k: a.k, s: await K.sobre(cruda, a.u, K.amarreSobre(con.slice().sort(), epoca, a.p, a.k)) }; }));
      try { const q = await linea.pide('sella', { con, epoca, sobres, prueba, rota }); if (!q.sala) continue; s = ponSala({ id: q.sala, con, epoca: q.epoca }); await abreSobres(s, q.llaves); if (q.completa && s.llaves.has(q.epoca)) return s; } catch (err) { if (err.motivo !== 'cambio' && err.motivo !== 'epoca') throw err; }
    }
    throw Object.assign(new Error('llave'), { motivo: 'llave' });
  }
  /** Si alguien conocido aparece con un aparato nuevo, se dice: es la única señal de que podría no ser esa persona. */
  function revisaAparatos(l) {
    for (const a of l) { if (a.p === yo.id) continue; const c = conoce[a.p]; if (!c) { conoce[a.p] = l.filter(x => x.p === a.p).map(x => x.k); } else if (!c.includes(a.k)) { c.push(a.k); avisos.push({ t: Date.now(), con: a.p, texto: `${gente.get(a.p)?.nombre || 'Alguien'} entró desde otro aparato` }); } }
    llavero.guardaConoce(conoce);
  }

  // ── Mensajes ──
  /** Lo que trae un mensaje abierto lo escribió otro aparato, y podría ser uno tramposo: se copia sólo lo conocido y con su forma. Nunca `bytes`: eso es de lo propio por mandar. */
  const num = (n, a, b, si = 0) => Number.isFinite(n) ? Math.min(b, Math.max(a, n)) : si, LLAVE = /^[\w+/]{43}=$/, IDA = /^[\w-]{16}$/;
  const limpiaFoto = f => f && typeof f === 'object' && IDA.test(f.id) && LLAVE.test(f.llave) && /^image\/(webp|jpeg|png|gif)$/.test(f.tipo) ? { id: f.id, ...(f.anima ? { anima: true } : {}), llave: f.llave, tipo: f.tipo, w: num(f.w, 1, 8000, 4), h: num(f.h, 1, 8000, 3), mini: typeof f.mini === 'string' && /^data:image\/(jpeg|webp|png);base64,[\w+/=]{1,3000}$/.test(f.mini) ? f.mini : '' } : null;
  const limpiaAudio = a => a && typeof a === 'object' && IDA.test(a.id) && LLAVE.test(a.llave) && /^audio\/(webm|ogg|mp4|mpeg|aac|wav)(;[\w.+=, -]{0,40})?$/.test(a.tipo) ? { id: a.id, llave: a.llave, tipo: a.tipo, dura: num(a.dura, 0, 600), ondas: (Array.isArray(a.ondas) ? a.ondas : []).slice(0, 48).map(n => num(n, 0, 9)) } : null;
  /** Varios a la vez: primero todas las llaves que falten y luego los mensajes, para no pedirlas de una en una. */
  async function abreLista(lista) {
    const faltan = new Map(); for (const m of lista) { const s = salas.get(m.sala); if (s && !m.borrado && !s.llaves.has(m.epoca)) faltan.set(s, (faltan.get(s) || new Set()).add(m.epoca)); }
    await Promise.all([...faltan].map(([s, e]) => traeLlaves(s, e).catch(() => {}))); for (const m of lista) if (salas.has(m.sala)) await abreMensaje(m);
  }
  async function abreMensaje(m) {
    const s = salas.get(m.sala), ya = msgs.get(m.id); if (ya?.borrado || (ya?.listo && !m.borrado)) return ya;
    const x = Object.assign(ya || { id: m.id, sala: m.sala, de: m.de, cid: m.cid, creado: m.creado, epoca: m.epoca, mudo: !!m.mudo }, { borrado: m.borrado || null, listo: false }); msgs.set(m.id, x); s.ultimo = Math.max(s.ultimo, m.id);
    if (x.borrado) { x.texto = x.fotos = x.audio = x.animado = x.cita = null; x.listo = true; return x; }
    if (!s.llaves.has(m.epoca)) await traeLlaves(s, [m.epoca]).catch(() => {}); const k = s.llaves.get(m.epoca);
    if (!k) { x.cerrado = true; x.dato = m.dato; s.cerrada = true; return x; }
    try { const c = await K.descifra(k, m.dato, K.amarreMensaje(s.con, m.epoca, m.de, m.cid)); if (x.borrado) return x; x.texto = typeof c.t === 'string' ? c.t.slice(0, 4000) : ''; x.fotos = (Array.isArray(c.f) ? c.f : []).slice(0, 10).map(limpiaFoto).filter(Boolean); x.audio = limpiaAudio(c.a); x.animado = typeof c.s === 'string' && /^[a-z_]{2,20}$/.test(c.s) ? c.s : null; x.cita = Number.isSafeInteger(c.c) && c.c > 0 && c.c < m.id ? c.c : null;
      if (HAB.test(m.de) && typeof c.h === 'string') nombraHab(m.de, c.h.slice(0, 60)); if (c.r && Number.isSafeInteger(c.r.a) && typeof c.r.e === 'string' && (!c.r.e || SOLO_EMOJI.test(c.r.e))) { x.reaccion = { a: c.r.a, e: c.r.e }; x.mudo = true; ponReaccion(x); } x.cerrado = false; x.dato = null; x.listo = true; }
    catch { x.roto = true; x.listo = true; }
    return x;
  }
  /** De cada quien vale la última que puso; vacía = la quitó. Sólo cuenta si las dos cosas pasaron en la misma sala. */
  function ponReaccion(x) { const r = reac.get(x.reaccion.a) || new Map(), ya = r.get(x.de); if (!ya || ya.id <= x.id) r.set(x.de, { e: x.reaccion.e, id: x.id, sala: x.sala }); reac.set(x.reaccion.a, r); }
  /** Lo que le han puesto a un mensaje: [{ e: '❤️', de: [ids], mia }] */
  function reacciones(m) { const l = new Map(); if (!m.borrado) for (const [de, x] of reac.get(m.id) || []) if (x.e && x.sala === m.sala) { const y = l.get(x.e) || { e: x.e, de: [], mia: false }; y.de.push(de); y.mia ||= de === yo.id; l.set(x.e, y); } return [...l.values()]; }
  async function reacciona(m, e) {
    if (!m.sala || m.borrado) return; const antes = reac.get(m.id)?.get(yo.id), va = antes?.e === e ? '' : e, x = { de: yo.id, sala: m.sala, id: 1e15 + Date.now(), reaccion: { a: m.id, e: va } }; ponReaccion(x); cambia('mensajes');
    const r = await sale({ id: x.id, cid: K.azar(9), grupo: claveDe(salas.get(m.sala).con), de: yo.id, creado: Date.now(), texto: '', fotos: [], audio: null, reaccion: x.reaccion, mudo: true, listo: true, local: true }); const suyas = reac.get(m.id);
    if (r) ponReaccion({ ...r, id: Math.max(r.id, x.id) }); else if (suyas?.get(yo.id)?.id === x.id) { antes ? suyas.set(yo.id, antes) : suyas.delete(yo.id); cambia('mensajes'); throw Object.assign(new Error('red'), { motivo: 'red' }); }
  }
  /** Las salas donde estuvieron TODOS los de este grupo (y quizá más). */
  const salasDe = grupo => { const g = grupo.split(','); return [...salas.values()].filter(s => g.every(x => s.con.includes(x))); };
  const hoja = grupo => { if (!hojas.has(grupo)) hojas.set(grupo, { mas: true, cargando: null, vista: false }); return hojas.get(grupo); };
  /** Trae lo más viejo de este grupo. La sala propia va siempre; luego las de menos gente, y de ésas las más recientes. */
  function antes(grupo) {
    const h = hoja(grupo); if (h.cargando || !h.mas) return h.cargando;
    h.cargando = (async () => { try {
      if (!porGrupo.has(grupo) && !h.busque && (corro || HAB.test(grupo.split(',').find(x => HAB.test(x)) || ''))) { h.busque = true; await linea.pide('abre', { con: grupo.split(',') }).then(r => { if (r.sala) ponSala({ id: r.sala, con: grupo.split(','), epoca: r.epoca }); }, () => {}); }      // de hace tanto que ya no venía en la lista
      const propia = porGrupo.get(grupo), l = salasDe(grupo).filter(s => s.id === propia || s.ultimo).sort((a, b) => (b.id === propia) - (a.id === propia) || a.con.length - b.con.length || b.ultimo - a.ultimo).slice(0, 200).map(s => s.id), tandas = []; for (let i = 0; i < l.length; i += 40) tandas.push(l.slice(i, i + 40));
      const rs = await Promise.all(tandas.map(salas => calma('historia', { salas, antes: h.antes, cuantos: PAGINA }))); await abreLista(rs.flatMap(r => r.lista));
      // más abajo de `piso` hay tandas que todavía no se traen completas: eso no se enseña, para que nunca falte un renglón en medio
      const piso = Math.max(0, ...rs.filter(r => r.mas && r.lista.length).map(r => r.lista[0].id)); h.mas = piso > 0; h.antes = piso || Math.min(h.antes ?? Infinity, ...rs.flatMap(r => r.lista.length ? [r.lista[0].id] : [])); if (h.antes === Infinity) h.antes = undefined; h.vista = true; } finally { h.cargando = null; cambia('mensajes'); } })().catch(err => { if (err.motivo !== 'red') console.error('[plática]', err); });
    return h.cargando;
  }
  function renglones(grupo) {
    const son = new Set(salasDe(grupo).map(s => s.id)), propia = porGrupo.get(grupo), h = hoja(grupo), l = [...msgs.values()].filter(m => son.has(m.sala) && !m.mudo && (!h.antes || !h.mas || m.id >= h.antes)).sort((a, b) => a.id - b.id), r = []; let doblez = null;
    for (const m of l) {
      if (m.sala === propia || m.id >= desde) { doblez = null; r.push({ tipo: 'msg', m, otros: m.sala === propia ? null : demas(m.sala, grupo) }); continue; }
      if (doblez?.sala !== m.sala) r.push(doblez = { tipo: 'doblez', sala: m.sala, con: demas(m.sala, grupo), lista: [], clave: m.sala + ':' + m.id }); doblez.lista.push(m);
    }
    for (const p of pendientes) if (p.grupo === grupo && !p.mudo) r.push({ tipo: 'msg', m: p }); return r;
  }
  const demas = (sala, grupo) => { const g = grupo.split(','); return salas.get(sala).con.filter(x => !g.includes(x)).map(x => gente.get(x)?.nombre || '…'); };
  const pendientes = [], previas = []; let guardando = 0;
  /** Lo que falta por mandar se apunta en el aparato: si se cierra la página, sale en la siguiente visita. */
  function apunta() { if (!yo || guardando) return; const de = yo.id; guardando = setTimeout(() => { guardando = 0; if (yo?.id !== de) return; let n = 6e6; llavero.ponCola?.(de, pendientes.filter(p => !p.mudo && (n -= [...p.fotos, ...(p.audio ? [p.audio] : [])].reduce((k, f) => k + (f.bytes?.length || 0), 500)) > 0).map(({ cid, grupo, como, firma, creado, texto, fotos, audio, animado, cita }) => ({ cid, grupo, como, firma, creado, texto, fotos: fotos.map(({ ver, ...f }) => f), audio, animado, cita }))); }, 150); }
  const nace = x => ({ id: 1e15 + Date.now(), cid: K.azar(9), de: x.como || yo.id, creado: Date.now(), texto: '', fotos: [], audio: null, animado: null, cita: null, listo: true, saliendo: true, local: true, ...x });
  /** Manda. Se ve de inmediato; si no hay red se queda con «reintentar» y nunca sale dos veces (cid). */
  async function manda(grupo, { texto = '', fotos = [], audio = null, animado = null, cita = null }) {
    const p = nace({ grupo, texto: texto.trim().slice(0, 2000), fotos, audio, animado, cita });
    if (!p.texto && !fotos.length && !audio && !animado) return null; pendientes.push(p); apunta(); cambia('mensajes'); return sale(p);
  }
  /** Lo que se platica con un habitante. `suyo`: lo dijo él. Va en fila, para que quede en el orden en que se dijo; si todavía no hay plaza, espera. */
  let fila = Promise.resolve();
  function anota(hab, suyo, texto, firma) {
    texto = String(texto || '').trim().slice(0, 2000); if (!texto || !HAB.test(hab)) return null; const x = { hab, suyo, texto, firma, creado: Date.now() }; if (!yo) { if (previas.length < 200) previas.push(x); return null; } return deLaFila(x); }
  function deLaFila({ hab, suyo, texto, firma, creado }) { const p = nace({ grupo: claveDe([yo.id, hab]), texto, creado, ...(suyo ? { como: hab, firma } : {}) }), de = yo; nombraHab(hab, firma); pendientes.push(p); apunta(); fila = fila.then(() => yo === de || yo?.id === de.id ? sale(p) : null, () => {}); return p; }
  /** Uno por uno y con calma: quien escribe muy de prisa no ve errores, sólo tardan un poquito más en salir, y en su orden. */
  let tras = Promise.resolve(); const di = m => { const r = tras.then(() => calma('di', m)); tras = r.catch(() => {}); return r; };
  async function sale(p) {
    if (p.enCurso) return null; const era = yo.id; p.enCurso = true; p.saliendo = true; p.fallo = null; cambia('mensajes');
    try {
      for (let i = 0; ; i++) {
        const s = await salaDe(p.grupo);
        for (const f of [...p.fotos, ...(p.audio ? [p.audio] : [])]) if (!f.id || f.sala !== s.id) { const z = await K.cifraPieza(f.bytes); f.id = await linea.sube(s.id, z.dato); f.llave = z.llave; f.sala = s.id; }
        const f = p.fotos.map(x => ({ id: x.id, llave: x.llave, w: x.w, h: x.h, mini: x.mini, tipo: x.tipo, ...(x.anima ? { anima: true } : {}) })), a = p.audio && { id: p.audio.id, llave: p.audio.llave, dura: p.audio.dura, ondas: p.audio.ondas, tipo: p.audio.tipo };
        if (yo.id !== era) return null;                                      // cambió de avatar a medio camino: queda apuntado y sale cuando vuelva a ser él
        const dato = await K.cifra(s.llaves.get(s.epoca), { t: p.texto, ...(f.length ? { f } : {}), ...(a ? { a } : {}), ...(p.animado ? { s: p.animado } : {}), ...(p.cita ? { c: p.cita } : {}), ...(p.reaccion ? { r: p.reaccion } : {}), ...(p.firma ? { h: p.firma } : {}) }, K.amarreMensaje(s.con, s.epoca, p.de, p.cid));
        try {
          const r = await di({ sala: s.id, epoca: s.epoca, cid: p.cid, dato, ...(p.como ? { como: p.como } : {}), ...(p.mudo ? { mudo: true } : {}), adjuntos: [...f, ...(a ? [a] : [])].map(x => x.id) });
          const donde = pendientes.indexOf(p); if (donde >= 0) pendientes.splice(donde, 1); apunta(); if (yo.id !== era) return null; s.ultimo = s.leido = Math.max(s.ultimo, r.id); if (desde === Infinity && corro && !p.mudo && !s.con.some(x => HAB.test(x))) desde = r.id;
          const m = Object.assign(p, { id: r.id, creado: r.creado, sala: s.id, epoca: s.epoca, saliendo: false, local: false }); if (!msgs.get(r.id)?.borrado) msgs.set(r.id, m); cambia('mensajes'); return m;
        } catch (err) { if (err.motivo !== 'epoca' || i > 2) throw err; }
      }
    } catch (err) { p.saliendo = false; p.fallo = err.motivo || 'red'; cambia('mensajes'); return null; } finally { p.enCurso = false; }
  }
  const quitaPendiente = p => { const i = pendientes.indexOf(p); if (i >= 0) pendientes.splice(i, 1); apunta(); cambia('mensajes'); };
  async function borra(m) { const r = await linea.pide('borra', { id: m.id }); marcaBorrado(m.id, r.borrado); }
  function marcaBorrado(id, a) { const m = msgs.get(id); if (m) { suelta(m); Object.assign(m, { borrado: a, texto: null, fotos: null, audio: null, animado: null, cita: null, dato: null, cerrado: false, listo: true }); } cambia('mensajes'); }
  const clavePieza = f => f.id ? f.id + f.llave : f, piezas = new Map(), suelta = m => { for (const f of [...(m.fotos || []), ...(m.audio ? [m.audio] : [])]) { const u = piezas.get(clavePieza(f)); piezas.delete(clavePieza(f)); u?.then(x => URL.revokeObjectURL(x)).catch(() => {}); } };
  /** Una foto o un audio ya abierto, como dirección para <img> o <audio>. Se guarda en memoria, nunca en el disco. */
  function pieza(m, f) {
    const k = clavePieza(f); if (m.de === yo.id && f.bytes && !piezas.has(k)) piezas.set(k, Promise.resolve(URL.createObjectURL(new Blob([f.bytes], { type: f.tipo }))));
    if (!piezas.has(k)) { const tipo = /^(image\/(webp|jpeg|png|gif)|audio\/[\w.+;= -]{2,40})$/.test(f.tipo) ? f.tipo : 'application/octet-stream', p = linea.baja(m.sala, f.id).then(d => K.descifraPieza(d, f.llave)).then(b => URL.createObjectURL(new Blob([b], { type: tipo }))); p.catch(() => piezas.delete(k)); piezas.set(k, p); }
    return piezas.get(k);
  }
  /** Lo último de cada plática, para que la lista diga de qué iba cada una. */
  let asomando = null;
  function asoma() { const l = [...salas.values()].filter(s => s.ultimo && !s.asomada && !ultimoDe(s)).sort((a, b) => b.ultimo - a.ultimo).slice(0, 60); if (asomando || !l.length || !linea.viva) return; for (const s of l) s.asomada = true; asomando = calma('ultimos', { salas: l.map(s => s.id) }).then(r => abreLista(r.lista)).then(() => cambia('mensajes'), () => { for (const s of l) s.asomada = false; }).finally(() => { asomando = null; }); }
  const ultimoDe = s => { const u = msgs.get(s.ultimo); if (u && !u.mudo) return u; let r = null; for (const m of msgs.values()) if (m.sala === s.id && !m.mudo && (!r || m.id > r.id)) r = m; return r; };
  /** Trae hacia atrás hasta encontrar ese mensaje (el que alguien citó). */
  async function trae(grupo, id) { for (let i = 0; i < 80 && !msgs.has(id) && hoja(grupo).mas; i++) await antes(grupo); return msgs.get(id) || null; }
  function lee(grupo) { const s = salas.get(porGrupo.get(grupo)); if (s && (s.sin || s.leido < s.ultimo)) { s.sin = 0; s.leido = s.ultimo; linea.pide('lee', { sala: s.id, hasta: s.ultimo }).catch(() => {}); cambia('sin'); } }

  // ── Lo que llega ──
  function oye(m) {
    if (Array.isArray(m)) { const v = aqui.get(m[1]); if (v) { v.pos = m.slice(2); v.t = performance.now(); v.cambio++; } return; }
    const x = OIDOS[m.t]; if (x) x(m);
  }
  const llega = g => { anotaGente([{ id: g.id, nombre: g.nombre, avatar: g.avatar }]); aqui.set(g.id, { cambio: 0, ...aqui.get(g.id), id: g.id, pos: g.pos, corro: g.corro, ropa: g.ropa || '', t: performance.now() }); cambia('gente'); };
  function ponCorro(id, l) {
    const eran = con; corro = id; anotaGente(l); con = l.map(g => g.id).filter(x => x !== yo.id); if (corro && !eran.length) desde = Infinity;
    const hora = Date.now(); for (const x of con) if (!eran.includes(x) && eran.length) avisos.push({ t: hora, corro: true, texto: `${gente.get(x)?.nombre} se unió` }); for (const x of eran) if (!con.includes(x) && con.length) avisos.push({ t: hora, corro: true, texto: `${gente.get(x)?.nombre} se fue` });
    if (avisos.length > 60) avisos.splice(0, 20); escriben.clear(); cambia('corro');
  }
  const OIDOS = {
    dentro(r) {
      const otro = !!yo && yo.id !== r.yo.id; if (otro) olvida(); hora = r.hora; yo = r.yo; propuesto = null; p.perfiles = r.perfiles || []; p.ropero = r.ropero || []; p.codigo = r.codigo || null; p.llegaron = r.llegaron || 0; p.suelto = r.suelto || null; llavero.entro?.(yo.id, !!p.perfiles.find(x => x.id === yo.id)?.primero); anotaGente([yo, ...r.salas.gente]); aqui.clear(); for (const g of r.aqui) llega(g); p.bloqueados = r.bloqueados; for (const b of r.borrados) if (msgs.has(b.id)) marcaBorrado(b.id, b.borrado);
      const nuevos = []; for (const s of r.salas.lista) { const v = salas.get(s.id); if (v && s.ultimo > v.ultimo) nuevos.push(s.con); ponSala(s); }
      for (const [g, h] of hojas) if (h.vista && nuevos.some(con => g.split(',').every(x => con.includes(x)))) Promise.resolve(h.cargando).then(() => { h.antes = undefined; h.mas = true; return antes(g); });       // lo que llegó mientras no había red: se vuelve a leer de abajo hacia arriba, sin huecos
      if (corro !== r.corro && !r.corro) ponCorro(null, []); listo(); cambia('dentro'); for (const q of pendientes.slice()) if (q.fallo === 'red') fila = fila.then(() => sale(q), () => {});
      for (const x of previas.splice(0)) deLaFila(x);
      const soy = yo.id; if (p.repuesta !== soy) { p.repuesta = soy; llavero.cola?.(soy).then(l => { if (yo.id !== soy) return; const ya = new Set(pendientes.map(q => q.cid)); for (const x of l) if (!ya.has(x.cid)) { const q = nace(x); pendientes.push(q); fila = fila.then(() => yo.id === soy ? sale(q) : null, () => {}); } cambia('mensajes'); }); }
    },
    fuera() { aqui.clear(); ponCorro(null, []); solicitudes.clear(); cambia('gente'); },
    sombra() { p.sombra = true; aqui.clear(); ponCorro(null, []); cambia('gente'); },
    llega, sale(m) { aqui.delete(m.id); solicitudes.delete(m.id); cambia('gente'); },
    cuantos(m) { p.cuantos = m.n; }, llegaron(m) { p.llegaron = m.n; p.llego = { nombre: m.nombre, avatar: m.avatar }; cambia('llegaron'); },
    ficha(m) { const { t, corro: c, ...g } = m; anotaGente([g]); const v = aqui.get(m.id); if (v && 'corro' in m) v.corro = c; if (v && 'ropa' in m) v.ropa = m.ropa || ''; cambia('gente'); },
    regresa() { p.regresa = true; }, corro(m) { ponCorro(m.corro, m.con); p.regresa = false; },      // regresa: ya venías platicando (recargaste la página)
    solicitud(m) { if (m.atendida) solicitudes.delete(m.de.id); else { anotaGente([m.de]); solicitudes.set(m.de.id, { ...m, hora: Date.now() }); } cambia('solicitud'); },
    respuesta(m) { p.respuesta = { ...m, hora: Date.now() }; cambia('respuesta'); },
    sala(m) { anotaGente(m.gente); const s = ponSala({ id: m.sala, con: m.con, epoca: m.epoca }); traeLlaves(s, [m.epoca]).catch(() => {}); },
    async msg(m) {
      hora = Math.max(hora, m.creado); if (!salas.has(m.sala)) { const r = await linea.pide('llaves', { sala: m.sala, epocas: [m.epoca], gente: true }); anotaGente(r.gente); await abreSobres(ponSala({ id: m.sala, con: r.con, epoca: r.epoca }), r.llaves); } const s = salas.get(m.sala), x = await abreMensaje(m); const mia = m.de === yo.id || HAB.test(m.de); if (desde === Infinity && corro && !x.mudo && !s.con.some(y => HAB.test(y))) desde = m.id; escriben.delete(m.de);
      if (!mia && !x.mudo && s.leido < m.id && !x.borrado) { s.sin++; } else if (mia) s.leido = m.id; cambia('mensajes'); if (!mia && x.listo && !x.borrado && !x.roto) alOir(x, claveDe(s.con));
    },
    borrado(m) { hora = Math.max(hora, m.a); const s = salas.get(m.sala), x = msgs.get(m.id); if (s?.sin && m.id > s.leido && !x?.borrado) s.sin--; marcaBorrado(m.id, m.a); },
    /** Alguien borró su cuenta: lo que dijo ya no está, aquí tampoco. */
    olvido(m) { hora = Math.max(hora, m.a); for (const id of m.de) { if (gente.has(id)) gente.set(id, { id, nombre: 'Alguien que ya se fue', avatar: null }); aqui.delete(id); for (const q of reac.values()) q.delete(id); } const s = salas.get(m.sala); if (s?.con.every(x => x === yo.id || m.de.includes(x))) s.sin = 0; for (const x of [...msgs.values()]) if (x.sala === m.sala && m.de.includes(x.de) && !x.borrado) marcaBorrado(x.id, m.a); cambia('gente'); cambia('mensajes'); },
    /** Borré mi cuenta desde otra ventana u otro aparato. */
    olvidada() { linea.cuelga(); cambia('olvidada'); },
    leido(m) { const s = salas.get(m.sala); if (s) { s.leido = m.hasta; s.sin = 0; cambia('sin'); } },
    escribe(m) { if (m.si) escriben.set(m.de, { t: Date.now(), sala: m.sala }); else escriben.delete(m.de); cambia('escribe'); },
    pidellave(m) { if (!salas.has(m.sala)) return; anotaGente([m.de]); const q = piden.get(m.de.id); piden.set(m.de.id, { de: m.de, kid: m.kid, publica: m.publica, salas: new Set([...(q?.kid === m.kid ? q.salas : []), m.sala]) }); cambia('pidellave'); },      // uno por persona, no por aparato
    async devuelta(m) { const s = salas.get(m.sala); if (!s) return; await traeLlaves(s, [...msgs.values()].filter(x => x.cerrado && x.sala === s.id).map(x => x.epoca)); s.cerrada = false; for (const x of [...msgs.values()]) if (x.cerrado && x.sala === s.id) await abreMensaje(x); cambia('mensajes'); },
  };
  /** Entró otra persona en este mismo aparato (salió de su cuenta o inició sesión en otra): lo de la anterior no se queda en pantalla. */
  function olvida() { for (const m of msgs.values()) suelta(m); for (const x of [gente, salas, porGrupo, msgs, hojas, escriben, solicitudes, piden, reac]) x.clear(); avisos.length = pendientes.length = 0; p.repuesta = null; corro = null; con = []; desde = Infinity; cambia('otro'); }
  /** Con permiso de su dueño, se le devuelven las llaves de lo que ya habían platicado a quien estrenó aparato. */
  async function devuelve(q, si) {
    piden.delete(q.de.id); cambia('pidellave'); if (!si || await K.kidDe(q.publica) !== q.kid) return;
    for (const id of q.salas) { const s = salas.get(id); if (!s?.con.includes(q.de.id)) continue; await traeLlaves(s, todas(s)).catch(() => {}); const sobres = []; for (const [epoca, c] of s.crudas) sobres.push({ epoca, s: await K.sobre(c, q.publica, K.amarreSobre(s.con, epoca, q.de.id, q.kid)) }); for (let i = 0; i < sobres.length; i += 60) await calma('devuelve', { sala: id, a: q.de.id, kid: q.kid, sobres: sobres.slice(i, i + 60) }); }
  }

  const p = {
    linea, ya, gente, aqui, salas, piden, solicitudes, escriben, avisos, cuantos: 0, bloqueados: [], sombra: false, perfiles: [], ropero: [], codigo: null, llegaron: 0, suelto: null, llego: null, repuesta: null,
    get yo() { return yo; }, get corro() { return corro; }, get con() { return con; }, get viva() { return linea.viva; }, get pendientes() { return pendientes; },
    /** El grupo con el que se platica ahora mismo, o null. */
    get ahora() { return con.length ? claveDe([yo.id, ...con]) : null; },
    entra: () => linea.conecta(), cuelga: () => linea.cuelga(),
    /** Todas las pláticas, la más reciente primero: { grupo, con, sin, ultimo } */
    lista: () => [...salas.values()].filter(s => s.ultimo).sort((a, b) => b.ultimo - a.ultimo).map(s => ({ grupo: claveDe(s.con), con: s.con.filter(x => x !== yo.id).map(x => gente.get(x) || { id: x, nombre: '…' }), sin: s.sin, ultimo: s.ultimo, msg: ultimoDe(s) })),
    sin: () => [...salas.values()].reduce((n, s) => n + s.sin, 0), hoja, antes, renglones, salasDe, manda, anota, reacciona, reacciones, asoma, trae, mensaje: id => msgs.get(id) || null, nombraHab, reintenta: sale, quitaPendiente, borra, pieza, lee, devuelve,
    cerradas: grupo => salasDe(grupo).filter(s => s.cerrada),
    pideLlave: grupo => Promise.all(salasDe(grupo).filter(s => s.cerrada).map(s => linea.pide('pidellave', { sala: s.id }))),
    pide: a => linea.pide('pide', { a }), responde: (de, si) => { solicitudes.delete(de); cambia('solicitud'); return linea.pide('responde', { de, si }); }, sal: () => linea.pide('sal'),
    async nombre(n) { const r = await linea.pide('nombre', { nombre: n }); yo.nombre = r.nombre; anotaGente([yo]); for (const x of p.perfiles) if (x.id === yo.id) x.nombre = r.nombre; cambia('gente'); cambia('perfiles'); return r.nombre; },
    async cuerpo(v) { const r = await linea.pide('cuerpo', { avatar: v }); yo.avatar = r.avatar; yo.ropa = r.ropa || ''; anotaGente([yo]); for (const x of p.perfiles) if (x.id === yo.id) { x.avatar = r.avatar; x.ropa = yo.ropa; } cambia('perfiles'); },
    /** Lo que traigo puesto («arriba|abajo|pies», nucleo/ropero.js): así me ven y así se queda. Con `prueba` sólo se ve; `ponte(null, false)` regresa a lo mío. */
    async ponte(ropa, prueba) { const r = await linea.pide('ponte', { ropa, prueba }); if (prueba === undefined) { yo.ropa = r.ropa; for (const x of p.perfiles) if (x.id === yo.id) x.ropa = r.ropa; } return r.ropa; },
    async bloquea(a, si = true) { const r = await linea.pide('bloquea', { a, si }); p.bloqueados = r.bloqueados; cambia('gente'); },
    escribe: (grupo, si) => linea.pide('escribe', { sala: porGrupo.get(grupo), si }).catch(() => {}),
    mueve: q => linea.avisa(['p', ...q]),
    /** Cambia de avatar: sale de aquí y vuelve a entrar siendo el otro, con sus propias pláticas. */
    async usa(id) { const x = p.perfiles.find(y => y.id === id); if (!x || yo?.id === id) return; await llavero.elige(x.primero ? null : id); hora = 0; p.sombra = false; await linea.otra(); },
    /** Estrena un avatar: otra persona para los demás, con su historia en blanco. */
    async estrena(quien) { propuesto = quien; await llavero.estrena(); hora = 0; p.sombra = false; await linea.otra(); },
    /** Se queda con lo platicado en este aparato antes de iniciar sesión. */
    async adopta() { const r = await linea.pide('adopta', { invitado: llavero.invitado }); p.perfiles = r.perfiles; p.suelto = null; cambia('perfiles'); },
    /** Borra para siempre todos sus avatares y todo lo suyo. No hay regreso. */
    async olvidame() { await linea.pide('olvida', { seguro: 'BORRAR' }); await import('../nucleo/alacena.js').then(m => m.vacia()).catch(() => {}); linea.cuelga(); cambia('olvidada'); },
    /** Guarda en el servidor la llave de este aparato, sellada con el código. */
    async respalda() { const a = llavero.actual; if (a.sellado) await linea.pide('respalda', { kid: a.kid, sellado: a.sellado }); },
    /** Con el código de otro aparato, recupera lo que se había platicado ahí. Devuelve cuántas llaves abrió. */
    async recupera(codigo) {
      let n = 0; for (const r of (await linea.pide('respaldos')).lista) if (!llavero.privadas.has(r.kid)) try { const { cruda, privada } = await K.abreSello(r.sellado, codigo, r.kid); await llavero.agrega(r.kid, r.publica, privada); n++; if (llavero.codigo) await calma('respalda', { kid: r.kid, sellado: await K.sella(cruda, llavero.codigo, r.kid) }); cruda.fill(0); } catch (err) { if (err.motivo) throw err; /* si no: sellada con otro código */ }      // y queda sellada también con el código de ESTE aparato: así el último código siempre abre todo
      if (n) for (const s of salas.values()) if (s.cerrada) await OIDOS.devuelta({ sala: s.id }); return n;
    },
  };
  llavero.conoce().then(c => { conoce = c || {}; }); return p;
}
