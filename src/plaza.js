// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// La plaza: donde los visitantes se ven unos a otros y platican en privado. Todo pasa por un solo WebSocket (/api/plaza).
//   · Plaza  (un solo objeto): quién está y dónde, quién platica con quién, y los mensajes YA CIFRADOS. Aquí nunca llega una llave
//     abierta ni un texto legible: el servidor sólo sabe quién le escribió a quién, a qué hora y cuánto pesa (cifrado: web/mundo/js/social/cifrado.js).
//   · Baul   (uno por sala): las fotos y los audios, también cifrados.
//
// Una SALA es un conjunto EXACTO de personas y nunca cambia: {Ana, Beto} es una y {Ana, Beto, Caro} es otra. Por eso quien llega no puede leer
// lo de antes y quien se va no se entera de lo que sigue: no está en esa sala, y no tiene su llave.
// Un CORRO es quienes están platicando ahora mismo, de pie y juntos. Si alguien entra o sale del corro, se sigue escribiendo en otra sala.
// Cada sala tiene épocas: cuando alguien del grupo estrena aparato se hace una llave nueva para lo que sigue, y lo anterior sólo se le
// devuelve si otro que sí lo tiene dice que sí (devuelve).
//
// Lo que el servidor cuida: nadie abre sala con alguien que no aceptó platicar, sólo el autor borra, y nada se borra solo.
// Pedido:    { t: 'di', n: 7, … }   →   respuesta: { t: 'r', n: 7, … }  o  { t: 'r', n: 7, mal: 'motivo' }.   Los avisos llegan sin `n`.
// Prueba: herramientas/pruebas/plaza.mjs (varias personas de mentiras contra un wrangler local).
import { DurableObject } from "cloudflare:workers";
import { verificarPase } from "./verificar.js";

const _RLR = "Ricardo López Reyero";
const MB = 1048576, HORA = 3600e3, DIA = 24 * HORA;
export const TOPES = {
  vista: 100,            // a cuántos metros se ven dos visitantes
  junto: 14,             // más lejos que esto ya no se está en la misma plática
  pedir: 15,             // desde cuántos metros se puede pedir plática
  corro: 50, conexiones: 300, porIp: 12, altasPorIp: 30,
  dato: 24000,           // letras que puede medir un mensaje cifrado
  adjunto: 700 * 1024, adjuntosDia: 150, baul: 4000 * MB,
  aparatos: 4, aparatoVive: 60 * DIA,
};
const APARTADOS = /^(admin|administra|soporte|isla|laencantada|encantada|moderador|sistema|ricardolopezreyero|capitaltorreon)/;
const ID = /^[\w-]{12}$/, KID = /^[0-9a-f]{16}$/, B64 = /^[\w+/=-]+$/;

const azar = (n) => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(n)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=/g, "");
const huella = async (s) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)))].map((b) => b.toString(16).padStart(2, "0")).join("");
const plano = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
/** El nombre de usuario como se guarda: letras, números, punto y guion bajo; de 2 a 20. Devuelve '' si no sirve. */
export const nombreBueno = (s) => { const n = String(s || "").normalize("NFC").trim().replace(/\s+/g, "_").replace(/[^\p{L}\p{N}._]/gu, "").slice(0, 20); return n.length >= 2 && /\p{L}/u.test(n) && !APARTADOS.test(plano(n).replace(/[._]/g, "")) ? n : ""; };
const cerca = (a, b) => (a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2;
const par = (a, b) => (a < b ? [a, b] : [b, a]);

export class Baul extends DurableObject {
  constructor(ctx, env) { super(ctx, env); ctx.storage.sql.exec("CREATE TABLE IF NOT EXISTS piezas (id TEXT PRIMARY KEY, dato BLOB NOT NULL)"); }
  guarda(id, dato) { this.ctx.storage.sql.exec("INSERT OR REPLACE INTO piezas (id, dato) VALUES (?, ?)", id, dato); }
  saca(id) { return this.ctx.storage.sql.exec("SELECT dato FROM piezas WHERE id = ?", id).toArray()[0]?.dato || null; }
  borra(ids) { for (const id of ids) this.ctx.storage.sql.exec("DELETE FROM piezas WHERE id = ?", id); }
}

export class Plaza extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env); this.sql = ctx.storage.sql; this.ritmo = new WeakMap(); this.sala = new Map(); this.recien = new Map();
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair("ping", "pong"));
    for (const t of [
      "personas (id TEXT PRIMARY KEY, quien TEXT UNIQUE NOT NULL, nombre TEXT NOT NULL, plano TEXT UNIQUE NOT NULL, avatar TEXT NOT NULL, creada INTEGER NOT NULL, vista INTEGER NOT NULL)",
      "llaveros (persona TEXT NOT NULL, kid TEXT NOT NULL, publica TEXT NOT NULL, sellado TEXT, creada INTEGER NOT NULL, vista INTEGER NOT NULL, PRIMARY KEY (persona, kid)) WITHOUT ROWID",
      "contactos (a TEXT NOT NULL, b TEXT NOT NULL, estado INTEGER NOT NULL, dijo TEXT NOT NULL, cuando INTEGER NOT NULL, PRIMARY KEY (a, b)) WITHOUT ROWID",
      "bloqueos (quien TEXT NOT NULL, a TEXT NOT NULL, PRIMARY KEY (quien, a)) WITHOUT ROWID",
      "salas (id TEXT PRIMARY KEY, conjunto TEXT UNIQUE NOT NULL, epoca INTEGER NOT NULL, ultimo INTEGER NOT NULL DEFAULT 0, creada INTEGER NOT NULL)",
      "miembros (persona TEXT NOT NULL, sala TEXT NOT NULL, leido INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (persona, sala)) WITHOUT ROWID",
      "llaves (sala TEXT NOT NULL, epoca INTEGER NOT NULL, persona TEXT NOT NULL, kid TEXT NOT NULL, sobre TEXT NOT NULL, PRIMARY KEY (sala, epoca, persona, kid)) WITHOUT ROWID",
      "mensajes (id INTEGER PRIMARY KEY AUTOINCREMENT, sala TEXT NOT NULL, de TEXT NOT NULL, epoca INTEGER NOT NULL, cid TEXT NOT NULL, dato TEXT, creado INTEGER NOT NULL, borrado INTEGER, UNIQUE (sala, de, cid))",
      "adjuntos (id TEXT PRIMARY KEY, sala TEXT NOT NULL, de TEXT NOT NULL, bytes INTEGER NOT NULL, mensaje INTEGER, creado INTEGER NOT NULL)",
      "altas (dia TEXT NOT NULL, ip TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (dia, ip)) WITHOUT ROWID",
    ]) this.sql.exec("CREATE TABLE IF NOT EXISTS " + t);
    for (const i of ["miembros_sala ON miembros (sala)", "mensajes_sala ON mensajes (sala, id)", "adjuntos_mensaje ON adjuntos (mensaje)", "adjuntos_de ON adjuntos (de, creado)"]) this.sql.exec("CREATE INDEX IF NOT EXISTS " + i);
  }

  filas(q, ...v) { return this.sql.exec(q, ...v).toArray(); }
  fila(q, ...v) { return this.filas(q, ...v)[0]; }

  // ── Conexiones ──────────────────────────────────────────────────────────────────────────────────────────────
  // Cada conexión trae pegado (y sobrevive a que el objeto se duerma): { ip, id, nombre, avatar, kid, ficha, pos, corro, pide, sombra, bloqueados }
  async fetch(req) {
    const url = new URL(req.url);
    if (url.pathname === "/api/plaza/adjunto") return this.adjunto(req, url);
    const ip = (await huella("isla|" + (req.headers.get("cf-connecting-ip") || "local"))).slice(0, 16), todas = this.ctx.getWebSockets();
    if (todas.length >= TOPES.conexiones || this.ctx.getWebSockets(ip).length >= TOPES.porIp) return new Response("lleno", { status: 429 });
    const [suyo, mio] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(mio, [ip]); mio.serializeAttachment({ ip });
    return new Response(null, { status: 101, webSocket: suyo });
  }
  /** Las conexiones que ya dijeron quiénes son: [ws, lo que traen pegado]. */
  *gente() { for (const ws of this.ctx.getWebSockets()) { if (ws.readyState !== 1) continue; const s = ws.deserializeAttachment(); if (s?.id) yield [ws, s]; } }
  pon(ws, s, cambio) { Object.assign(s, cambio); ws.serializeAttachment(s); return s; }
  manda(ws, m) { try { ws.send(typeof m === "string" ? m : JSON.stringify(m)); } catch { /* ya se fue */ } }
  aPersonas(ids, m, menos) { const de = new Set(ids), txt = JSON.stringify(m); for (const [ws, s] of this.gente()) if (de.has(s.id) && ws !== menos) this.manda(ws, txt); }
  seVen(a, b) { return a.id !== b.id && !a.sombra && !b.sombra && !a.bloqueados.includes(b.id) && !b.bloqueados.includes(a.id); }
  tarjeta(s) { return { id: s.id, nombre: s.nombre, avatar: s.avatar, pos: s.pos, corro: s.corro || null }; }

  async webSocketMessage(ws, crudo) {
    if (typeof crudo !== "string" || crudo.length > 90000) return ws.close(1009, "muy grande");
    const t = Date.now(), r = this.ritmo.get(ws) || { t, n: 0, m: [] }; this.ritmo.set(ws, r);
    if (t - r.t > 5000) { r.t = t; r.n = 0; } if (++r.n > 150) return ws.close(1008, "muy seguido");
    let m; try { m = JSON.parse(crudo); } catch { return ws.close(1007, "no se entiende"); }
    const s = ws.deserializeAttachment() || {};
    if (Array.isArray(m)) { if (s.id && m[0] === "p") this.mueve(ws, s, m); return; }
    const n = Number.isInteger(m?.n) ? m.n : 0, hace = PEDIDOS[m?.t];
    if (!hace || (!s.id && m.t !== "hola")) return this.manda(ws, { t: "r", n, mal: s.id ? "no-existe" : "sin-sesion" });
    try { const x = await this[hace](ws, s, m, r); if (n) this.manda(ws, { t: "r", n, ...(typeof x === "string" ? { mal: x } : x) }); if (m.t === "hola") this.vuelve(ws); }
    catch (err) { console.error("[plaza]", m.t, err); if (n) this.manda(ws, { t: "r", n, mal: "falla" }); }
  }
  webSocketClose(ws) { this.sale(ws); }
  webSocketError(ws) { this.sale(ws); }
  sale(ws) {
    const s = ws.deserializeAttachment(); if (!s?.id || s.fue) return; this.pon(ws, s, { fue: true });
    if (!s.sombra) for (const [w, o] of this.gente()) if (w !== ws && this.seVen(s, o)) this.manda(w, { t: "sale", id: s.id });
    if (s.corro) { this.recien.set(s.id, { corro: s.corro, t: Date.now() }); this.dejaCorro(ws, s, true); }
  }

  // ── Entrar ──────────────────────────────────────────────────────────────────────────────────────────────────
  /** hola { pase?, invitado?, nombre?, avatar, publica, kid, pos } */
  async hola(ws, s, m) {
    if (s.id) return "ya"; const ahora = Date.now();
    const publica = String(m.publica || ""), avatar = /^v\d{1,4}$/.test(m.avatar) ? m.avatar : "v51", pos = posBuena(m.pos);
    if (!B64.test(publica) || publica.length > 120 || !pos) return "faltan-datos";
    const kid = (await huella(publica)).slice(0, 16);
    let quien = null, deInvitado = null;
    if (/^[\w-]{40,60}$/.test(m.invitado || "")) deInvitado = await huella("invitado|" + m.invitado);
    if (m.pase) { const c = await verificarPase(m.pase, ["isla.capitaltorreon.com", "localhost"], this.env.JWKS_PRUEBA); if (!c?.sub) return "pase"; quien = await huella("casa|" + c.sub); }
    if (!quien && !deInvitado) return "sin-sesion"; if (ws.deserializeAttachment()?.id) return "ya";
    let p = quien && this.fila("SELECT * FROM personas WHERE quien = ?", quien);
    if (!p && deInvitado) { p = this.fila("SELECT * FROM personas WHERE quien = ?", deInvitado); if (p && quien) this.sql.exec("UPDATE personas SET quien = ? WHERE id = ?", quien, p.id); }      // entró de invitado y luego inició sesión: es la misma persona, no pierde nada
    if (!p) {
      const dia = new Date(ahora).toISOString().slice(0, 10), n = this.fila("INSERT INTO altas (dia, ip, n) VALUES (?, ?, 1) ON CONFLICT (dia, ip) DO UPDATE SET n = n + 1 RETURNING n", dia, s.ip).n;
      if (n > TOPES.altasPorIp) return "muchas-altas"; if (n === 1) this.sql.exec("DELETE FROM altas WHERE dia < ?", dia);
      p = { id: azar(9), quien: quien || deInvitado, nombre: this.libre(nombreBueno(m.nombre) || "Visitante"), avatar };
      this.sql.exec("INSERT INTO personas (id, quien, nombre, plano, avatar, creada, vista) VALUES (?, ?, ?, ?, ?, ?, ?)", p.id, p.quien, p.nombre, plano(p.nombre), avatar, ahora, ahora);
    } else this.sql.exec("UPDATE personas SET vista = ?, avatar = ? WHERE id = ?", ahora, avatar, p.id);
    if (!this.fila("SELECT 1 FROM llaveros WHERE persona = ? AND kid = ?", p.id, kid)) this.sala.clear();                            // aparato nuevo: sus salas necesitan llave nueva
    this.sql.exec("INSERT INTO llaveros (persona, kid, publica, creada, vista) VALUES (?, ?, ?, ?, ?) ON CONFLICT (persona, kid) DO UPDATE SET vista = excluded.vista", p.id, kid, publica, ahora, ahora);
    for (const [w, o] of this.gente()) if (o.id === p.id && !o.sombra) {                                                             // la misma persona en otra ventana: ésta la releva en el mundo, la otra conserva el chat
      for (const [v, q] of this.gente()) if (this.seVen(o, q)) this.manda(v, { t: "sale", id: o.id }); if (o.corro) this.recien.set(p.id, { corro: o.corro, t: ahora });
      if (o.corro) this.dejaCorro(w, o, true); this.pon(w, o, { sombra: true }); this.manda(w, { t: "sombra" });
    }
    const bloqueados = this.filas("SELECT a FROM bloqueos WHERE quien = ?", p.id).map((x) => x.a).slice(0, 300);
    this.pon(ws, s, { id: p.id, nombre: p.nombre, avatar, kid, ficha: azar(24), pos, corro: null, pide: null, sombra: false, bloqueados });
    const aqui = []; for (const [w, o] of this.gente()) if (w !== ws && this.seVen(s, o) && cerca(pos, o.pos) < TOPES.vista ** 2) { aqui.push(this.tarjeta(o)); this.manda(w, { t: "llega", ...this.tarjeta(s) }); }
    return { yo: { id: p.id, nombre: p.nombre, avatar, kid }, ficha: s.ficha, aqui, corro: s.corro, bloqueados: this.tarjetas(bloqueados), salas: this.misSalas(p.id), respaldos: this.filas("SELECT kid, sellado IS NOT NULL AS hay, creada FROM llaveros WHERE persona = ? ORDER BY creada DESC LIMIT 12", p.id), hora: ahora };
  }
  /** Se le cayó la red un momento: vuelve a donde estaba platicando, si siguen ahí. */
  vuelve(ws) {
    const s = ws.deserializeAttachment(), antes = this.recien.get(s?.id); this.recien.delete(s?.id); if (!antes || Date.now() - antes.t > 45000) return;
    const otro = [...this.gente()].find(([w, o]) => w !== ws && (o.corro === antes.corro || o.deja === antes.corro) && this.seVen(s, o) && cerca(s.pos, o.pos) < TOPES.junto ** 2); if (!otro) return; this.manda(ws, { t: "regresa" }); this.junta(ws, s, otro[0], otro[1]);
  }
  libre(n) { const esta = (x) => this.fila("SELECT 1 FROM personas WHERE plano = ?", plano(x)); if (!esta(n)) return n; for (let i = 2; i < 40; i++) if (!esta(n.slice(0, 17) + i)) return n.slice(0, 17) + i; return n.slice(0, 14) + (1000 + Math.floor(Math.random() * 899999)); }
  tarjetas(ids) { const r = []; for (let i = 0; i < ids.length; i += 90) { const l = ids.slice(i, i + 90); r.push(...this.filas(`SELECT id, nombre, avatar FROM personas WHERE id IN (${l.map(() => "?")})`, ...l)); } return r; }
  misSalas(id) {
    const l = this.filas("SELECT s.id, s.conjunto, s.epoca, s.ultimo, m.leido FROM miembros m JOIN salas s ON s.id = m.sala WHERE m.persona = ? ORDER BY s.ultimo DESC LIMIT 300", id), de = new Set();
    for (const s of l) { s.con = s.conjunto.split(","); delete s.conjunto; s.con.forEach((x) => de.add(x)); s.sin = s.ultimo > s.leido ? this.fila("SELECT count(*) AS n FROM (SELECT 1 FROM mensajes WHERE sala = ? AND id > ? AND de <> ? AND borrado IS NULL LIMIT 100)", s.id, s.leido, id).n : 0; }
    return { lista: l, gente: this.tarjetas([...de]) };
  }
  nombre(ws, s, m) {
    const n = nombreBueno(m.nombre); if (!n) return "nombre-malo"; if (this.fila("SELECT 1 FROM personas WHERE plano = ? AND id <> ?", plano(n), s.id)) return "nombre-ocupado";
    this.sql.exec("UPDATE personas SET nombre = ?, plano = ? WHERE id = ?", n, plano(n), s.id); for (const [w, o] of this.gente()) if (o.id === s.id) this.pon(w, o, { nombre: n }); s.nombre = n;
    for (const [w, o] of this.gente()) if (this.seVen(s, o) && (o.corro && o.corro === s.corro || cerca(s.pos, o.pos) < TOPES.vista ** 2)) this.manda(w, { t: "ficha", id: s.id, nombre: n, avatar: s.avatar });
    return { nombre: n };
  }
  /** La llave privada de este aparato, sellada con el código que sólo tiene su dueño. El servidor no la puede abrir. */
  respalda(ws, s, m) { if (!KID.test(m.kid) || !B64.test(m.sellado || "") || m.sellado.length > 2000) return "faltan-datos"; this.sql.exec("UPDATE llaveros SET sellado = ? WHERE persona = ? AND kid = ?", m.sellado, s.id, m.kid); return {}; }
  respaldos(ws, s) { return { lista: this.filas("SELECT kid, publica, sellado FROM llaveros WHERE persona = ? AND sellado IS NOT NULL ORDER BY creada DESC LIMIT 12", s.id) }; }

  // ── Moverse ─────────────────────────────────────────────────────────────────────────────────────────────────
  /** ['p', x, y, z, giro, velocidad, modo]: se pasa tal cual a quien lo alcanza a ver. Sin relojes ni listas: así el objeto se puede dormir. */
  mueve(ws, s, m) {
    const pos = posBuena(m.slice(1)); if (!pos || s.sombra) return; const antes = s.pos, V = TOPES.vista ** 2; this.pon(ws, s, { pos }); let cuantos = 0;
    const txt = JSON.stringify(["p", s.id, ...pos]), yo = JSON.stringify({ t: "llega", ...this.tarjeta(s) }), adios = JSON.stringify({ t: "sale", id: s.id });
    for (const [w, o] of this.gente()) {
      if (w === ws || !this.seVen(s, o)) continue; const era = cerca(antes, o.pos) < V, es = cerca(pos, o.pos) < V;
      if (es) cuantos++; if (era && es) this.manda(w, txt); else if (es) { this.manda(w, yo); this.manda(ws, { t: "llega", ...this.tarjeta(o) }); } else if (era) { this.manda(w, adios); this.manda(ws, { t: "sale", id: o.id }); }
    }
    if (cuantos !== s.cuantos) { this.pon(ws, s, { cuantos }); this.manda(ws, { t: "cuantos", n: cuantos }); }                    // con esto cada quien decide qué tan seguido avisa
    if (s.corro && cerca(antes, pos) > 0.04) this.revisaCorro(s.corro);
  }

  // ── El corro ────────────────────────────────────────────────────────────────────────────────────────────────
  delCorro(c) { const l = []; if (c) for (const x of this.gente()) if (x[1].corro === c && !x[1].fue) l.push(x); return l; }
  avisaCorro(c, menos) {
    const l = this.delCorro(c), con = l.map(([, o]) => ({ id: o.id, nombre: o.nombre, avatar: o.avatar })); for (const [w] of l) this.manda(w, { t: "corro", corro: c, con });
    for (const [w, o] of l) this.cercanos(o, w, { t: "ficha", id: o.id, corro: c });
  }
  cercanos(s, ws, m) { const txt = JSON.stringify(m); for (const [w, o] of this.gente()) if (w !== ws && this.seVen(s, o) && cerca(s.pos, o.pos) < TOPES.vista ** 2) this.manda(w, txt); }
  junta(ws, s, w, o) {
    if (s.corro && s.corro !== o.corro) this.dejaCorro(ws, s);
    const c = o.corro || azar(9); if (!o.corro) this.pon(w, o, { corro: c, deja: null }); this.pon(ws, s, { corro: c, pide: null, deja: null }); this.avisaCorro(c);
  }
  dejaCorro(ws, s, cayo = false) {
    const c = s.corro; if (!c) return; this.pon(ws, s, { corro: null }); if (!cayo) this.manda(ws, { t: "corro", corro: null, con: [] }); this.cercanos(s, ws, { t: "ficha", id: s.id, corro: null });
    const l = this.delCorro(c); if (l.length === 1) { this.pon(l[0][0], l[0][1], { corro: null, deja: c }); this.manda(l[0][0], { t: "corro", corro: null, con: [] }); this.cercanos(l[0][1], l[0][0], { t: "ficha", id: l[0][1].id, corro: null }); } else if (l.length) this.avisaCorro(c);
  }
  /** Quien se aleja, sale. Si el grupo se parte en dos, cada parte sigue por su lado. */
  revisaCorro(c) {
    const quedan = this.delCorro(c), partes = [];
    while (quedan.length) { const p = [quedan.pop()]; for (let i = 0; i < p.length; i++) for (let j = quedan.length - 1; j >= 0; j--) if (cerca(p[i][1].pos, quedan[j][1].pos) < TOPES.junto ** 2) p.push(...quedan.splice(j, 1)); partes.push(p); }
    if (partes.length < 2) return; partes.sort((a, b) => b.length - a.length);
    const solos = partes.filter((p) => p.length === 1).map((p) => p[0]), grupos = partes.filter((p) => p.length > 1);               // primero se acomoda a todos y luego se avisa: si no, el aviso saldría con quien ya se fue
    for (const [w, o] of solos) this.pon(w, o, { corro: null }); for (const p of grupos.slice(1)) { const n = azar(9); for (const [w, o] of p) this.pon(w, o, { corro: n }); }
    for (const p of grupos) this.avisaCorro(p[0][1].corro); for (const [w, o] of solos) { this.manda(w, { t: "corro", corro: null, con: [] }); this.cercanos(o, w, { t: "ficha", id: o.id, corro: null }); }
  }
  presente(id) { for (const x of this.gente()) if (x[1].id === id && !x[1].sombra) return x; return null; }
  /** pide { a }: quiere platicar con alguien, o unirse a su plática. A quien ya aceptó antes y está solo, se le habla directo. */
  pide(ws, s, m) {
    const x = ID.test(m.a) && this.presente(m.a); if (!x || !this.seVen(s, x[1])) return "no-esta"; const [w, o] = x;
    if (cerca(s.pos, o.pos) > TOPES.pedir ** 2) return "lejos"; if (s.corro && s.corro === o.corro) return { estado: "ya" };
    const [a, b] = par(s.id, o.id), k = this.fila("SELECT estado, dijo, cuando FROM contactos WHERE a = ? AND b = ?", a, b), t = Date.now();
    if (k && !k.estado && k.dijo === o.id && t - k.cuando < 3 * 60e3) return "ahorita-no"; if (this.delCorro(o.corro || s.corro).length >= TOPES.corro) return "lleno";
    if (k?.estado && !o.corro && !s.corro) { this.junta(ws, s, w, o); return { estado: "junto" }; }
    if (s.pide && s.pide.a === o.id && t - s.pide.t < 8000) return "espera";
    this.pon(ws, s, { pide: { a: o.id, corro: o.corro || null, t } });
    const aviso = { t: "solicitud", de: { id: s.id, nombre: s.nombre, avatar: s.avatar }, unirse: !!o.corro, trae: !o.corro && s.corro ? this.delCorro(s.corro).length : 0 };
    for (const [v] of o.corro ? this.delCorro(o.corro) : [x]) this.manda(v, aviso); return { estado: "pedido" };
  }
  /** responde { de, si }: contesta a quien fue preguntado, o cualquiera de los que ya están en la plática. */
  responde(ws, s, m) {
    const x = ID.test(m.de) && this.presente(m.de), q = x && x[1].pide; if (!q || Date.now() - q.t > 90000) return "ya-no";
    const [w, o] = x, mio = q.a === s.id || (q.corro && q.corro === s.corro); if (!mio || !this.seVen(s, o)) return "ya-no";
    const [a, b] = par(s.id, o.id); this.pon(w, o, { pide: null });
    for (const [v, z] of this.delCorro(q.corro)) if (z.id !== s.id) this.manda(v, { t: "solicitud", de: { id: o.id }, atendida: true });
    if (m.si || q.a === s.id) this.sql.exec("INSERT INTO contactos (a, b, estado, dijo, cuando) VALUES (?, ?, ?, ?, ?) ON CONFLICT (a, b) DO UPDATE SET estado = max(estado, excluded.estado), dijo = excluded.dijo, cuando = excluded.cuando", a, b, m.si ? 1 : 0, s.id, Date.now());
    this.manda(w, { t: "respuesta", de: s.id, nombre: s.nombre, si: !!m.si }); if (!m.si) return {};
    if (cerca(s.pos, o.pos) > (TOPES.pedir * 2) ** 2) return "lejos";
    if (!s.corro && o.corro) this.junta(ws, s, w, o); else this.junta(w, o, ws, s); return {};
  }
  sal(ws, s) { this.dejaCorro(ws, s); return {}; }
  bloquea(ws, s, m) {
    if (!ID.test(m.a) || m.a === s.id) return "faltan-datos"; const x = this.presente(m.a);
    if (m.si === false) this.sql.exec("DELETE FROM bloqueos WHERE quien = ? AND a = ?", s.id, m.a);
    else { this.sql.exec("INSERT OR IGNORE INTO bloqueos (quien, a) VALUES (?, ?)", s.id, m.a); if (s.corro && x && x[1].corro === s.corro) this.dejaCorro(ws, s); if (x) { this.manda(x[0], { t: "sale", id: s.id }); this.manda(ws, { t: "sale", id: m.a }); } }
    const bloqueados = this.filas("SELECT a FROM bloqueos WHERE quien = ?", s.id).map((f) => f.a).slice(0, 300); for (const [w, o] of this.gente()) if (o.id === s.id) this.pon(w, o, { bloqueados }); s.bloqueados = bloqueados;
    if (m.si === false && x && this.seVen(s, x[1]) && cerca(s.pos, x[1].pos) < TOPES.vista ** 2) { this.manda(x[0], { t: "llega", ...this.tarjeta(s) }); this.manda(ws, { t: "llega", ...this.tarjeta(x[1]) }); }
    return { bloqueados: this.tarjetas(bloqueados) };
  }

  // ── Las salas y sus llaves ──────────────────────────────────────────────────────────────────────────────────
  /** Los aparatos vivos de cada quien: a ésos hay que darles la llave de lo que se escriba. */
  aparatos(ids) {
    const t = Date.now() - TOPES.aparatoVive, r = [];
    for (const id of ids) { const l = this.filas("SELECT persona AS p, kid AS k, publica AS u, vista FROM llaveros WHERE persona = ? ORDER BY vista DESC LIMIT ?", id, TOPES.aparatos); for (const [i, x] of l.entries()) if (!i || x.vista > t) { delete x.vista; r.push(x); } }
    return r;
  }
  deSala(id) {
    let x = this.sala.get(id); if (x) return x; const f = ID.test(id) && this.fila("SELECT * FROM salas WHERE id = ?", id); if (!f) return null;
    const con = f.conjunto.split(","), tiene = new Set(this.filas("SELECT persona || kid AS x FROM llaves WHERE sala = ? AND epoca = ?", id, f.epoca).map((l) => l.x)), aparatos = this.aparatos(con);
    x = { id, con, de: new Set(con), epoca: f.epoca, aparatos, completa: aparatos.every((a) => tiene.has(a.p + a.k)) }; if (this.sala.size > 400) this.sala.clear(); this.sala.set(id, x); return x;
  }
  conjunto(s, con) { const l = [...new Set([s.id, ...(Array.isArray(con) ? con : [])])].sort(); return l.length > 1 && l.length <= TOPES.corro && l.every((x) => ID.test(x)) ? l : null; }
  puedeAbrir(s, l) { const c = new Set(this.delCorro(s.corro).map(([, o]) => o.id)); return l.every((x) => c.has(x)); }                // sólo se estrena sala con quienes están ahora mismo platicando con uno
  /** abre { con }: la sala de ese grupo exacto. Si falta la llave de alguien, dice de quiénes para que el aparato la haga (sella). */
  abre(ws, s, m) {
    const l = this.conjunto(s, m.con); if (!l) return "faltan-datos"; const f = this.fila("SELECT id FROM salas WHERE conjunto = ?", l.join(","));
    if (!f) return this.puedeAbrir(s, l) ? { sala: null, epoca: 0, aparatos: this.aparatos(l) } : "sin-permiso";
    const x = this.deSala(f.id); return { sala: x.id, epoca: x.epoca, llaves: this.misLlaves(s, x.id), ...(x.completa ? {} : { aparatos: x.aparatos }) };
  }
  misLlaves(s, sala) { return this.filas("SELECT epoca, kid, sobre FROM llaves WHERE sala = ? AND persona = ? ORDER BY epoca DESC LIMIT 200", sala, s.id); }
  llaves(ws, s, m) { const x = this.deSala(m.sala); return x?.de.has(s.id) ? { llaves: this.misLlaves(s, x.id), epoca: x.epoca } : "no-existe"; }
  /** sella { con, epoca, sobres: [{ p, k, s }] }: estrena la sala o le pone llave nueva. Si dos lo hacen a la vez, gana el primero y el otro usa ésa. */
  sella(ws, s, m) {
    const l = this.conjunto(s, m.con); if (!l || !Array.isArray(m.sobres)) return "faltan-datos"; const todo = l.join(","), t = Date.now();
    let f = this.fila("SELECT id, epoca FROM salas WHERE conjunto = ?", todo); if (!f && !this.puedeAbrir(s, l)) return "sin-permiso";
    if (f && (f.epoca !== m.epoca - 1 || this.deSala(f.id).completa)) return this.abre(ws, s, m); if (!f && m.epoca !== 1) return "epoca";
    const sobres = new Map(m.sobres.slice(0, 400).filter((x) => B64.test(x?.s || "") && x.s.length < 700).map((x) => [x.p + x.k, x])), faltan = this.aparatos(l).filter((a) => !sobres.has(a.p + a.k)); if (faltan.length) return "cambio";
    const id = f?.id || azar(9);
    this.ctx.storage.transactionSync(() => {
      if (f) this.sql.exec("UPDATE salas SET epoca = ? WHERE id = ?", m.epoca, id); else { this.sql.exec("INSERT INTO salas (id, conjunto, epoca, creada) VALUES (?, ?, 1, ?)", id, todo, t); for (const p of l) this.sql.exec("INSERT INTO miembros (persona, sala) VALUES (?, ?)", p, id); }
      for (const a of this.aparatos(l)) this.sql.exec("INSERT INTO llaves (sala, epoca, persona, kid, sobre) VALUES (?, ?, ?, ?, ?)", id, m.epoca, a.p, a.k, sobres.get(a.p + a.k).s);
    });
    this.sala.delete(id); this.aPersonas(l, { t: "sala", sala: id, epoca: m.epoca, con: l, gente: this.tarjetas(l) }, ws); return this.abre(ws, s, m);
  }
  /** Estrenó aparato y no puede abrir lo de antes: se lo pide a los de la sala (y a sus otros aparatos). */
  pidellave(ws, s, m) { const x = this.deSala(m.sala); if (!x?.de.has(s.id)) return "no-existe"; const a = this.fila("SELECT publica FROM llaveros WHERE persona = ? AND kid = ?", s.id, s.kid); this.aPersonas(x.con, { t: "pidellave", sala: x.id, de: { id: s.id, nombre: s.nombre, avatar: s.avatar }, kid: s.kid, publica: a.publica }, ws); return {}; }
  /** devuelve { sala, a, kid, sobres: [{ epoca, s }] }: alguien que sí la tiene se la regresa, con su permiso. */
  devuelve(ws, s, m) {
    const x = this.deSala(m.sala); if (!x?.de.has(s.id) || !x.de.has(m.a) || !KID.test(m.kid) || !Array.isArray(m.sobres) || !this.fila("SELECT 1 FROM llaveros WHERE persona = ? AND kid = ?", m.a, m.kid)) return "no-existe";
    const mias = new Set(this.filas("SELECT DISTINCT epoca FROM llaves WHERE sala = ? AND persona = ?", x.id, s.id).map((e) => e.epoca));
    for (const e of m.sobres.slice(0, 200)) if (mias.has(e?.epoca) && B64.test(e.s || "") && e.s.length < 700) this.sql.exec("INSERT OR IGNORE INTO llaves (sala, epoca, persona, kid, sobre) VALUES (?, ?, ?, ?, ?)", x.id, e.epoca, m.a, m.kid, e.s);
    this.sala.delete(x.id); this.aPersonas([m.a], { t: "devuelta", sala: x.id }); return {};
  }

  // ── Los mensajes ────────────────────────────────────────────────────────────────────────────────────────────
  /** di { sala, epoca, cid, dato, adjuntos }: `cid` lo pone el aparato; si se cae la red y lo manda dos veces, queda uno. */
  di(ws, s, m, r) {
    const x = this.deSala(m.sala); if (!x?.de.has(s.id)) return "no-existe"; const t = Date.now();
    if (!/^[\w-]{8,24}$/.test(m.cid || "") || !B64.test(m.dato || "")) return "faltan-datos"; if (m.dato.length > TOPES.dato) return "muy-largo";
    const ya = this.fila("SELECT id, creado FROM mensajes WHERE sala = ? AND de = ? AND cid = ?", x.id, s.id, m.cid); if (ya) return ya;
    r.m = r.m.filter((c) => t - c < 10000); if (r.m.length >= 15) return "muy-seguido"; r.m.push(t);
    if (x.epoca !== m.epoca || !x.completa) return "epoca";
    if (x.con.length === 2 && this.fila("SELECT 1 FROM bloqueos WHERE (quien = ?1 AND a = ?2) OR (quien = ?2 AND a = ?1)", x.con[0], x.con[1])) return "bloqueado";
    const adj = (Array.isArray(m.adjuntos) ? m.adjuntos : []).slice(0, 12); for (const a of adj) if (!this.fila("SELECT 1 FROM adjuntos WHERE id = ? AND sala = ? AND de = ? AND mensaje IS NULL", String(a), x.id, s.id)) return "adjunto";
    let id; this.ctx.storage.transactionSync(() => {
      id = this.fila("INSERT INTO mensajes (sala, de, epoca, cid, dato, creado) VALUES (?, ?, ?, ?, ?, ?) RETURNING id", x.id, s.id, x.epoca, m.cid, m.dato, t).id;
      this.sql.exec("UPDATE salas SET ultimo = ? WHERE id = ?", id, x.id); this.sql.exec("UPDATE miembros SET leido = ? WHERE sala = ? AND persona = ?", id, x.id, s.id);
      for (const a of adj) this.sql.exec("UPDATE adjuntos SET mensaje = ? WHERE id = ?", id, a);
    });
    this.aPersonas(x.con, { t: "msg", id, sala: x.id, de: s.id, epoca: x.epoca, cid: m.cid, dato: m.dato, creado: t }, ws); return { id, creado: t };
  }
  /** historia { salas, antes?, n }: lo último de una o varias salas, revuelto por orden de llegada. */
  historia(ws, s, m) {
    const n = Math.min(60, Math.max(1, m.cuantos | 0 || 40)), antes = Number.isInteger(m.antes) ? m.antes : Number.MAX_SAFE_INTEGER, l = [];
    for (const id of (Array.isArray(m.salas) ? m.salas : []).slice(0, 40)) { const x = this.deSala(id); if (x?.de.has(s.id)) l.push(...this.filas("SELECT id, sala, de, epoca, cid, dato, creado, borrado FROM mensajes WHERE sala = ? AND id < ? ORDER BY id DESC LIMIT ?", id, antes, n)); }
    l.sort((a, b) => b.id - a.id); return { lista: l.slice(0, n).reverse(), mas: l.length >= n };
  }
  lee(ws, s, m) { const x = this.deSala(m.sala); if (!x?.de.has(s.id) || !Number.isInteger(m.hasta)) return "no-existe"; this.sql.exec("UPDATE miembros SET leido = max(leido, min(?, (SELECT ultimo FROM salas WHERE id = ?))) WHERE sala = ? AND persona = ?", m.hasta, x.id, x.id, s.id); this.aPersonas([s.id], { t: "leido", sala: x.id, hasta: m.hasta }, ws); return {}; }
  /** Sólo el autor. El contenido y sus adjuntos se van de verdad; queda la marca con la hora. */
  async borra(ws, s, m) {
    const f = Number.isInteger(m.id) && this.fila("SELECT sala, de, borrado FROM mensajes WHERE id = ?", m.id); if (!f || f.de !== s.id) return "no-existe"; if (f.borrado) return { borrado: f.borrado };
    const t = Date.now(), adj = this.filas("SELECT id FROM adjuntos WHERE mensaje = ?", m.id).map((a) => a.id);
    this.ctx.storage.transactionSync(() => { this.sql.exec("UPDATE mensajes SET dato = NULL, borrado = ? WHERE id = ?", t, m.id); this.sql.exec("UPDATE adjuntos SET mensaje = -1 WHERE mensaje = ?", m.id); });
    this.aPersonas(this.deSala(f.sala).con, { t: "borrado", id: m.id, sala: f.sala, a: t }, ws); if (adj.length) { await this.ctx.storage.setAlarm(t + 60000); await this.tira(f.sala, adj).catch((e) => console.error("[plaza] adjuntos por borrar", e)); } return { borrado: t };
  }
  async tira(sala, ids) { await this.env.BAUL.getByName(sala).borra(ids); for (const id of ids) this.sql.exec("DELETE FROM adjuntos WHERE id = ?", id); }
  /** Barrendero: los adjuntos ya borrados que no se alcanzaron a tirar y los que se subieron y nunca se mandaron. */
  async alarm() {
    const t = Date.now() - DIA, l = this.filas("SELECT id, sala FROM adjuntos WHERE mensaje = -1 OR (mensaje IS NULL AND creado < ?) LIMIT 200", t);
    for (const a of l) await this.tira(a.sala, [a.id]);
    if (l.length === 200 || this.fila("SELECT 1 FROM adjuntos WHERE mensaje IS NULL LIMIT 1")) await this.ctx.storage.setAlarm(Date.now() + (l.length === 200 ? 60000 : DIA));
  }
  escribe(ws, s, m) { const x = m.sala ? this.deSala(m.sala) : null, con = x?.de.has(s.id) ? x.con : this.delCorro(s.corro).map(([, o]) => o.id); this.aPersonas(con, { t: "escribe", de: s.id, sala: x?.id || null, si: !!m.si }, ws); return {}; }

  // ── Fotos y audios: por aparte, con la ficha que se le dio a la conexión ─────────────────────────────────────
  async adjunto(req, url) {
    const ficha = req.headers.get("x-ficha") || "", no = (motivo, status) => Response.json({ mal: motivo }, { status }); let s = null; for (const [, o] of this.gente()) if (ficha && o.ficha === ficha) s = o;
    if (!s) return no("sin-sesion", 401); const x = this.deSala(url.searchParams.get("sala")); if (!x?.de.has(s.id)) return no("no-existe", 404); const baul = this.env.BAUL.getByName(x.id);
    if (req.method === "GET") {
      const id = url.searchParams.get("id") || "", hay = this.fila("SELECT 1 FROM adjuntos WHERE id = ? AND sala = ? AND mensaje > 0", id, x.id), dato = hay && await baul.saca(id);
      return dato ? new Response(dato, { headers: { "content-type": "application/octet-stream", "cache-control": "no-store", "x-content-type-options": "nosniff" } }) : no("no-existe", 404);
    }
    if (req.method !== "POST") return no("no-existe", 405); if (+req.headers.get("content-length") > TOPES.adjunto) return no("muy-grande", 413);
    const dato = await req.arrayBuffer(); if (!dato.byteLength || dato.byteLength > TOPES.adjunto) return no("muy-grande", 413); const t = Date.now();
    if (this.fila("SELECT count(*) AS n FROM adjuntos WHERE de = ? AND creado > ?", s.id, t - DIA).n >= TOPES.adjuntosDia) return no("tope-del-dia", 429);
    if ((this.fila("SELECT sum(bytes) AS n FROM adjuntos").n || 0) + dato.byteLength > TOPES.baul) return no("lleno", 507);
    const id = azar(12); this.sql.exec("INSERT INTO adjuntos (id, sala, de, bytes, creado) VALUES (?, ?, ?, ?, ?)", id, x.id, s.id, dato.byteLength, t); if (!(await this.ctx.storage.getAlarm())) await this.ctx.storage.setAlarm(t + DIA);
    try { await baul.guarda(id, dato); } catch (err) { this.sql.exec("DELETE FROM adjuntos WHERE id = ?", id); console.error("[baul]", err); return no("lleno", 507); }
    return Response.json({ id });
  }
}
const PEDIDOS = Object.fromEntries(["hola", "nombre", "respalda", "respaldos", "pide", "responde", "sal", "bloquea", "abre", "llaves", "sella", "pidellave", "devuelve", "di", "historia", "lee", "borra", "escribe"].map((x) => [x, x]));
/** [x, y, z, giro, velocidad, modo] con números de verdad y dentro de la isla, redondeados. */
function posBuena(p) { if (!Array.isArray(p) || p.length < 6) return null; const q = p.slice(0, 6).map(Number); return q.every(Number.isFinite) && Math.abs(q[0]) < 6000 && Math.abs(q[2]) < 6000 && Math.abs(q[1]) < 2000 ? [q[0], q[1], q[2], q[3], Math.min(12, Math.max(0, q[4])), q[5] | 0].map((v) => Math.round(v * 100) / 100) : null; }

/** /api/plaza (WebSocket) y /api/plaza/adjunto. Sólo desde la página de la isla. */
export function plaza(req, env, url, origenOk) {
  const ws = url.pathname === "/api/plaza"; if (env.PLAZA_ABIERTA !== "1") return Response.json({ mal: "cerrada" }, { status: 503 });
  if (ws ? !origenOk || req.headers.get("upgrade") !== "websocket" : url.pathname !== "/api/plaza/adjunto" || (req.method !== "GET" && !origenOk)) return Response.json({ mal: "no" }, { status: ws ? 426 : 403 });
  return env.PLAZA.getByName("isla").fetch(req);
}
// RLR · fin
