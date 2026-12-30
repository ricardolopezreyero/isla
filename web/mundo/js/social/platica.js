// RLR · Isla La Encantada — Ricardo López Reyero
// El cerebro del chat entre visitantes: quién está, con quién se platica, qué se puede leer. Sin pantalla (la pinta chat.js) y sin mundo (capa_visitantes.js).
//
// La regla de lo que se ve: cuando están Ana y Beto, se ve lo que AMBOS oyeron. Lo de ellos dos, abierto; lo que platicaron con más gente
// delante, doblado en un renglón («Con Caro · 12 mensajes»), menos lo de la reunión de ahora, que sigue a la vista cuando Caro se va.
// Lo que Ana y Beto se dijeron a solas NO aparece mientras Caro esté: ella no estuvo.
//
//   p.con → con quiénes se platica ahora · p.grupo → el grupo abierto en el chat · p.renglones(grupo) → lo que se pinta
//   p.manda(grupo, { texto, fotos, audio }) · p.borra(m) · p.antes(grupo) trae más viejo · p.sin() mensajes sin leer
import * as K from './cifrado.js';
import { creaLinea } from './linea.js';

const _RLR = 'Ricardo López Reyero', PAGINA = 40;
export const claveDe = con => [...new Set(con)].sort().join(',');

export function creaPlatica({ enchufa, api, llavero, avatar, nombre, pase = () => '', pos, alCambiar = () => {}, alOir = () => {} }) {
  const gente = new Map(), aqui = new Map(), salas = new Map(), porGrupo = new Map(), msgs = new Map(), hojas = new Map(), escriben = new Map(), solicitudes = new Map(), piden = new Map(), avisos = [];
  let yo = null, corro = null, con = [], desde = Infinity, conoce = {}, listo; const ya = new Promise(r => { listo = r; });
  const cambia = que => { try { alCambiar(que); } catch (err) { console.error('[plática]', err); } };
  const anotaGente = l => { for (const g of l || []) gente.set(g.id, { ...gente.get(g.id), ...g }); };
  const linea = creaLinea({ enchufa, api, oye, alCambiar: (si, motivo) => cambia(motivo ? 'cerrada' : 'red'), saludo: async () => ({ invitado: llavero.invitado, pase: pase(), nombre: nombre(), avatar: avatar(), publica: llavero.actual.publica, pos: pos() }) });

  // ── Llaves ──
  const ponSala = s => { const x = { epoca: 0, leido: 0, ultimo: 0, sin: 0, crudas: new Map(), llaves: new Map(), ...salas.get(s.id), ...s }; x.con = x.con.slice().sort(); salas.set(x.id, x); porGrupo.set(claveDe(x.con), x.id); return x; };
  /** Abre los sobres que le tocan a este aparato. */
  async function abreSobres(s, sobres) {
    for (const l of sobres || []) { const priv = llavero.privadas.get(l.kid); if (!priv || s.crudas.has(l.epoca)) continue; try { const c = await K.abreSobre(l.sobre, priv, K.amarreSobre(s.con, l.epoca, yo.id, l.kid)); s.crudas.set(l.epoca, c); s.llaves.set(l.epoca, await K.paraUsar(c)); } catch (err) { console.warn('[plática] un sobre no abrió', err); } }
  }
  async function traeLlaves(s) { if (!s.trae) s.trae = linea.pide('llaves', { sala: s.id }).then(r => abreSobres(s, r.llaves)).finally(() => { s.trae = null; }); return s.trae; }
  /** La sala de este grupo exacto, con llave buena para todos sus aparatos. La estrena si no existe. */
  async function salaDe(grupo) {
    const con = grupo.split(',');
    for (let i = 0; i < 4; i++) {
      const r = await linea.pide('abre', { con }); let s = r.sala && ponSala({ id: r.sala, con, epoca: r.epoca });
      if (s) await abreSobres(s, r.llaves); if (s && !r.aparatos && s.llaves.has(r.epoca)) return s;
      const aparatos = r.aparatos || []; if (!aparatos.length) throw Object.assign(new Error('llave'), { motivo: 'llave' });
      revisaAparatos(aparatos); const cruda = K.llaveNueva(), epoca = r.epoca + 1;
      const sobres = await Promise.all(aparatos.map(async a => { if (await K.kidDe(a.u) !== a.k) throw new Error('llave ajena'); return { p: a.p, k: a.k, s: await K.sobre(cruda, a.u, K.amarreSobre(con.slice().sort(), epoca, a.p, a.k)) }; }));
      try { const q = await linea.pide('sella', { con, epoca, sobres }); if (!q.sala) continue; s = ponSala({ id: q.sala, con, epoca: q.epoca }); await abreSobres(s, q.llaves); if (!q.aparatos && s.llaves.has(q.epoca)) return s; } catch (err) { if (err.motivo !== 'cambio' && err.motivo !== 'epoca') throw err; }
    }
    throw Object.assign(new Error('llave'), { motivo: 'llave' });
  }
  /** Si alguien conocido aparece con un aparato nuevo, se dice: es la única señal de que podría no ser esa persona. */
  function revisaAparatos(l) {
    for (const a of l) { if (a.p === yo.id) continue; const c = conoce[a.p]; if (!c) { conoce[a.p] = l.filter(x => x.p === a.p).map(x => x.k); } else if (!c.includes(a.k)) { c.push(a.k); avisos.push({ t: Date.now(), con: a.p, texto: `${gente.get(a.p)?.nombre || 'Alguien'} entró desde otro aparato` }); } }
    llavero.guardaConoce(conoce);
  }

  // ── Mensajes ──
  async function abreMensaje(m) {
    const s = salas.get(m.sala), ya = msgs.get(m.id); if (ya?.borrado || (ya?.listo && !m.borrado)) return ya;
    const x = Object.assign(ya || { id: m.id, sala: m.sala, de: m.de, cid: m.cid, creado: m.creado, epoca: m.epoca }, { borrado: m.borrado || null, listo: false }); msgs.set(m.id, x); s.ultimo = Math.max(s.ultimo, m.id);
    if (x.borrado) { x.texto = x.fotos = x.audio = null; x.listo = true; return x; }
    if (!s.llaves.has(m.epoca)) await traeLlaves(s).catch(() => {}); const k = s.llaves.get(m.epoca);
    if (!k) { x.cerrado = true; x.dato = m.dato; s.cerrada = true; return x; }
    try { const c = await K.descifra(k, m.dato, K.amarreMensaje(s.con, m.epoca, m.de, m.cid)); if (x.borrado) return x; x.texto = String(c.t || '').slice(0, 4000); x.fotos = (Array.isArray(c.f) ? c.f : []).slice(0, 10); x.audio = c.a || null; x.cerrado = false; x.dato = null; x.listo = true; }
    catch { x.roto = true; x.listo = true; }
    return x;
  }
  /** Las salas donde estuvieron TODOS los de este grupo (y quizá más). */
  const salasDe = grupo => { const g = grupo.split(','); return [...salas.values()].filter(s => g.every(x => s.con.includes(x))); };
  const hoja = grupo => { if (!hojas.has(grupo)) hojas.set(grupo, { mas: true, cargando: null, vista: false }); return hojas.get(grupo); };
  /** Trae lo más viejo de este grupo. */
  function antes(grupo) {
    const h = hoja(grupo); if (h.cargando || !h.mas) return h.cargando; const l = salasDe(grupo); if (!l.length) { h.vista = true; return null; }
    h.cargando = (async () => { try { const r = await linea.pide('historia', { salas: l.map(s => s.id).slice(0, 40), antes: h.antes, cuantos: PAGINA }); for (const m of r.lista) await abreMensaje(m); h.mas = r.mas; if (r.lista.length) h.antes = r.lista[0].id; h.vista = true; } finally { h.cargando = null; cambia('mensajes'); } })().catch(err => { if (err.motivo !== 'red') console.error('[plática]', err); });
    return h.cargando;
  }
  function renglones(grupo) {
    const de = new Set(salasDe(grupo).map(s => s.id)), propia = porGrupo.get(grupo), h = hoja(grupo), l = [...msgs.values()].filter(m => de.has(m.sala) && (!h.antes || !h.mas || m.id >= h.antes)).sort((a, b) => a.id - b.id), r = []; let doblez = null;
    for (const m of l) {
      if (m.sala === propia || m.id >= desde) { doblez = null; r.push({ tipo: 'msg', m, otros: m.sala === propia ? null : demas(m.sala, grupo) }); continue; }
      if (doblez?.sala !== m.sala) r.push(doblez = { tipo: 'doblez', sala: m.sala, con: demas(m.sala, grupo), lista: [], clave: m.sala + ':' + m.id }); doblez.lista.push(m);
    }
    for (const p of pendientes) if (p.grupo === grupo) r.push({ tipo: 'msg', m: p }); return r;
  }
  const demas = (sala, grupo) => { const g = grupo.split(','); return salas.get(sala).con.filter(x => !g.includes(x)).map(x => gente.get(x)?.nombre || '…'); };
  const pendientes = [];
  /** Manda. Se ve de inmediato; si no hay red se queda con «reintentar» y nunca sale dos veces (cid). */
  async function manda(grupo, { texto = '', fotos = [], audio = null }) {
    const p = { id: 1e15 + Date.now(), cid: K.azar(9), grupo, de: yo.id, creado: Date.now(), texto: texto.trim().slice(0, 2000), fotos, audio, listo: true, saliendo: true, local: true };
    if (!p.texto && !fotos.length && !audio) return null; pendientes.push(p); cambia('mensajes'); return sale(p);
  }
  async function sale(p) {
    p.saliendo = true; p.fallo = null; cambia('mensajes');
    try {
      for (let i = 0; ; i++) {
        const s = await salaDe(p.grupo);
        for (const f of [...p.fotos, ...(p.audio ? [p.audio] : [])]) if (!f.id || f.sala !== s.id) { const z = await K.cifraPieza(f.bytes); f.id = await linea.sube(s.id, z.dato); f.llave = z.llave; f.sala = s.id; }
        const f = p.fotos.map(x => ({ id: x.id, llave: x.llave, w: x.w, h: x.h, mini: x.mini, tipo: x.tipo })), a = p.audio && { id: p.audio.id, llave: p.audio.llave, dura: p.audio.dura, ondas: p.audio.ondas, tipo: p.audio.tipo };
        const dato = await K.cifra(s.llaves.get(s.epoca), { t: p.texto, ...(f.length ? { f } : {}), ...(a ? { a } : {}) }, K.amarreMensaje(s.con, s.epoca, yo.id, p.cid));
        try {
          const r = await linea.pide('di', { sala: s.id, epoca: s.epoca, cid: p.cid, dato, adjuntos: [...f, ...(a ? [a] : [])].map(x => x.id) });
          pendientes.splice(pendientes.indexOf(p), 1); s.ultimo = s.leido = Math.max(s.ultimo, r.id); if (desde === Infinity && corro) desde = r.id;
          const m = Object.assign(p, { id: r.id, creado: r.creado, sala: s.id, epoca: s.epoca, saliendo: false, local: false }); if (!msgs.get(r.id)?.borrado) msgs.set(r.id, m); cambia('mensajes'); return m;
        } catch (err) { if (err.motivo !== 'epoca' || i > 2) throw err; }
      }
    } catch (err) { p.saliendo = false; p.fallo = err.motivo || 'red'; cambia('mensajes'); return null; }
  }
  const quitaPendiente = p => { const i = pendientes.indexOf(p); if (i >= 0) pendientes.splice(i, 1); cambia('mensajes'); };
  async function borra(m) { const r = await linea.pide('borra', { id: m.id }); marcaBorrado(m.id, r.borrado); }
  function marcaBorrado(id, a) { const m = msgs.get(id); if (m) { suelta(m); Object.assign(m, { borrado: a, texto: null, fotos: null, audio: null, dato: null, cerrado: false, listo: true }); } cambia('mensajes'); }
  const piezas = new Map(), suelta = m => { for (const f of [...(m.fotos || []), ...(m.audio ? [m.audio] : [])]) { const u = piezas.get(f.id); piezas.delete(f.id); u?.then(x => URL.revokeObjectURL(x)).catch(() => {}); } };
  /** Una foto o un audio ya abierto, como dirección para <img> o <audio>. Se guarda en memoria, nunca en el disco. */
  function pieza(m, f) {
    if (f.bytes && !piezas.has(f.id || f)) piezas.set(f.id || f, Promise.resolve(URL.createObjectURL(new Blob([f.bytes], { type: f.tipo }))));
    const k = f.id || f; if (!piezas.has(k)) { const tipo = /^(image\/(webp|jpeg|png)|audio\/[\w.+;= -]{2,40})$/.test(f.tipo) ? f.tipo : 'application/octet-stream', p = linea.baja(m.sala, f.id).then(d => K.descifraPieza(d, f.llave)).then(b => URL.createObjectURL(new Blob([b], { type: tipo }))); p.catch(() => piezas.delete(k)); piezas.set(k, p); }
    return piezas.get(k);
  }
  function lee(grupo) { const s = salas.get(porGrupo.get(grupo)); if (s && (s.sin || s.leido < s.ultimo)) { s.sin = 0; s.leido = s.ultimo; linea.pide('lee', { sala: s.id, hasta: s.ultimo }).catch(() => {}); cambia('sin'); } }

  // ── Lo que llega ──
  function oye(m) {
    if (Array.isArray(m)) { const v = aqui.get(m[1]); if (v) { v.pos = m.slice(2); v.t = performance.now(); v.cambio++; } return; }
    const x = OIDOS[m.t]; if (x) x(m);
  }
  const llega = g => { anotaGente([{ id: g.id, nombre: g.nombre, avatar: g.avatar }]); aqui.set(g.id, { cambio: 0, ...aqui.get(g.id), id: g.id, pos: g.pos, corro: g.corro, t: performance.now() }); cambia('gente'); };
  function ponCorro(id, l) {
    const eran = con; corro = id; anotaGente(l); con = l.map(g => g.id).filter(x => x !== yo.id); if (corro && !eran.length) desde = Infinity;
    const hora = Date.now(); for (const x of con) if (!eran.includes(x) && eran.length) avisos.push({ t: hora, corro: true, texto: `${gente.get(x)?.nombre} se unió` }); for (const x of eran) if (!con.includes(x) && con.length) avisos.push({ t: hora, corro: true, texto: `${gente.get(x)?.nombre} se fue` });
    if (avisos.length > 60) avisos.splice(0, 20); escriben.clear(); cambia('corro');
  }
  const OIDOS = {
    dentro(r) {
      yo = r.yo; anotaGente([yo, ...r.salas.gente]); aqui.clear(); for (const g of r.aqui) llega(g); p.bloqueados = r.bloqueados; p.respaldos = r.respaldos;
      const nuevos = []; for (const s of r.salas.lista) { const v = salas.get(s.id); if (v && s.ultimo > v.ultimo) nuevos.push(claveDe(s.con)); ponSala(s); }
      for (const g of nuevos) { const h = hojas.get(g); if (h?.vista) linea.pide('historia', { salas: salasDe(g).map(s => s.id).slice(0, 40), cuantos: 60 }).then(async q => { for (const m of q.lista) await abreMensaje(m); cambia('mensajes'); }).catch(() => {}); }       // lo que llegó mientras no había red
      if (corro !== r.corro && !r.corro) ponCorro(null, []); listo(); cambia('dentro'); for (const q of pendientes.slice()) if (q.fallo === 'red') sale(q);
    },
    fuera() { aqui.clear(); ponCorro(null, []); solicitudes.clear(); cambia('gente'); },
    sombra() { p.sombra = true; aqui.clear(); ponCorro(null, []); cambia('gente'); },
    llega, sale(m) { aqui.delete(m.id); solicitudes.delete(m.id); cambia('gente'); },
    cuantos(m) { p.cuantos = m.n; },
    ficha(m) { const { t, corro: c, ...g } = m; anotaGente([g]); const v = aqui.get(m.id); if (v && 'corro' in m) v.corro = c; cambia('gente'); },
    regresa() { p.regresa = true; }, corro(m) { ponCorro(m.corro, m.con); p.regresa = false; },      // regresa: ya venías platicando (recargaste la página)
    solicitud(m) { if (m.atendida) solicitudes.delete(m.de.id); else { anotaGente([m.de]); solicitudes.set(m.de.id, { ...m, hora: Date.now() }); } cambia('solicitud'); },
    respuesta(m) { p.respuesta = { ...m, hora: Date.now() }; cambia('respuesta'); },
    sala(m) { anotaGente(m.gente); const s = ponSala({ id: m.sala, con: m.con, epoca: m.epoca }); traeLlaves(s).catch(() => {}); },
    async msg(m) {
      if (!salas.has(m.sala)) return; const s = salas.get(m.sala), x = await abreMensaje(m); if (desde === Infinity && corro) desde = m.id; escriben.delete(m.de);
      if (m.de !== yo.id && s.leido < m.id && !x.borrado) { s.sin++; } else if (m.de === yo.id) s.leido = m.id; cambia('mensajes'); if (m.de !== yo.id && x.listo && !x.borrado && !x.roto) alOir(x, claveDe(s.con));
    },
    borrado(m) { const s = salas.get(m.sala), x = msgs.get(m.id); if (s?.sin && m.id > s.leido && !x?.borrado) s.sin--; marcaBorrado(m.id, m.a); },
    leido(m) { const s = salas.get(m.sala); if (s) { s.leido = m.hasta; s.sin = 0; cambia('sin'); } },
    escribe(m) { if (m.si) escriben.set(m.de, { t: Date.now(), sala: m.sala }); else escriben.delete(m.de); cambia('escribe'); },
    pidellave(m) { const s = salas.get(m.sala); if (s?.crudas.size || s) { anotaGente([m.de]); piden.set(m.de.id + m.kid, { de: m.de, kid: m.kid, publica: m.publica, salas: new Set([...(piden.get(m.de.id + m.kid)?.salas || []), m.sala]) }); cambia('pidellave'); } },
    async devuelta(m) { const s = salas.get(m.sala); if (!s) return; await traeLlaves(s); s.cerrada = false; for (const x of [...msgs.values()]) if (x.cerrado && x.sala === s.id) await abreMensaje(x); cambia('mensajes'); },
  };
  /** Con permiso de su dueño, se le devuelven las llaves de lo que ya habían platicado a quien estrenó aparato. */
  async function devuelve(q, si) {
    piden.delete(q.de.id + q.kid); cambia('pidellave'); if (!si || await K.kidDe(q.publica) !== q.kid) return;
    for (const id of q.salas) { const s = salas.get(id); if (!s?.con.includes(q.de.id)) continue; await traeLlaves(s).catch(() => {}); const sobres = []; for (const [epoca, c] of s.crudas) sobres.push({ epoca, s: await K.sobre(c, q.publica, K.amarreSobre(s.con, epoca, q.de.id, q.kid)) }); if (sobres.length) await linea.pide('devuelve', { sala: id, a: q.de.id, kid: q.kid, sobres }); }
  }

  const p = {
    linea, ya, gente, aqui, salas, piden, solicitudes, escriben, avisos, cuantos: 0, bloqueados: [], respaldos: [], sombra: false,
    get yo() { return yo; }, get corro() { return corro; }, get con() { return con; }, get viva() { return linea.viva; }, get pendientes() { return pendientes; },
    /** El grupo con el que se platica ahora mismo, o null. */
    get ahora() { return con.length ? claveDe([yo.id, ...con]) : null; },
    entra: () => linea.conecta(), cuelga: () => linea.cuelga(),
    /** Todas las pláticas, la más reciente primero: { grupo, con, sin, ultimo } */
    lista: () => [...salas.values()].filter(s => s.ultimo).sort((a, b) => b.ultimo - a.ultimo).map(s => ({ grupo: claveDe(s.con), con: s.con.filter(x => x !== yo.id).map(x => gente.get(x) || { id: x, nombre: '…' }), sin: s.sin, ultimo: s.ultimo, msg: msgs.get(s.ultimo) })),
    sin: () => [...salas.values()].reduce((n, s) => n + s.sin, 0), hoja, antes, renglones, manda, reintenta: sale, quitaPendiente, borra, pieza, lee, devuelve,
    cerradas: grupo => salasDe(grupo).filter(s => s.cerrada),
    pideLlave: grupo => Promise.all(salasDe(grupo).filter(s => s.cerrada).map(s => linea.pide('pidellave', { sala: s.id }))),
    pide: a => linea.pide('pide', { a }), responde: (de, si) => { solicitudes.delete(de); cambia('solicitud'); return linea.pide('responde', { de, si }); }, sal: () => linea.pide('sal'),
    async nombre(n) { const r = await linea.pide('nombre', { nombre: n }); yo.nombre = r.nombre; anotaGente([yo]); cambia('gente'); return r.nombre; },
    async bloquea(a, si = true) { const r = await linea.pide('bloquea', { a, si }); p.bloqueados = r.bloqueados; cambia('gente'); },
    escribe: (grupo, si) => linea.pide('escribe', { sala: porGrupo.get(grupo), si }).catch(() => {}),
    mueve: q => linea.avisa(['p', ...q]),
    /** Guarda en el servidor la llave de este aparato, sellada con el código. */
    async respalda() { const a = llavero.actual; if (a.sellado) await linea.pide('respalda', { kid: a.kid, sellado: a.sellado }); },
    /** Con el código de otro aparato, recupera lo que se había platicado ahí. Devuelve cuántas llaves abrió. */
    async recupera(codigo) { let n = 0; for (const r of (await linea.pide('respaldos')).lista) if (!llavero.privadas.has(r.kid)) try { await llavero.agrega(r.kid, r.publica, await K.abreSello(r.sellado, codigo, r.kid)); n++; } catch { /* sellada con otro código */ } if (n) for (const s of salas.values()) if (s.cerrada) await OIDOS.devuelta({ sala: s.id }); return n; },
  };
  llavero.conoce().then(c => { conoce = c || {}; }); return p;
}
