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
// Un AVATAR es una `persona`: tiene su nombre, sus pláticas y sus llaves. Una misma cuenta (o un mismo aparato, si es invitado) puede tener varios: el primero es
// la `raiz` y los demás cuelgan de ella en `perfiles`. Que dos avatares son de la misma cuenta sólo lo sabe su dueño: a los demás nunca se les dice.
// Lo que se platica con un HABITANTE de la isla (o con el personal) también es una sala: {Ana, hab-00000123}, con el mismo candado. El habitante no tiene
// aparato: lo que contesta lo escribe el de Ana en su nombre (di … como), y sólo ahí.
//
// Lo que se contrata (comida, villas, yates…) y el libro de Ricardo viven aquí mismo, en dos tablas: ver cuentas.js.
//
// Lo que el servidor cuida: nadie abre sala con alguien que no aceptó platicar, sólo el autor borra, y nada se borra solo.
// Pedido:    { t: 'di', n: 7, … }   →   respuesta: { t: 'r', n: 7, … }  o  { t: 'r', n: 7, mal: 'motivo' }.   Los avisos llegan sin `n`.
// Prueba: herramientas/pruebas/plaza.mjs (varias personas de mentiras contra un wrangler local).
import { DurableObject } from "cloudflare:workers";
import { verificarPase } from "./verificar.js";
import { redDe } from "./topes.js";
import { nombreBueno, plano } from "./nombre.js";
import ROPA from "../web/mundo/datos/ropa.json";
import { creaRopero, sexoDe } from "../web/mundo/js/nucleo/ropero.js";
import { apunta, CUENTAS, DE_CUENTAS, diaDe, INDICES, TABLAS } from "./cuentas.js";

const _RLR = "Ricardo López Reyero";
const MB = 1048576, HORA = 3600e3, DIA = 24 * HORA;
export const TOPES = {
  vista: 100,            // a cuántos metros se ven dos visitantes
  junto: 14,             // más lejos que esto ya no se está en la misma plática
  pedir: 15,             // desde cuántos metros se puede pedir plática
  corro: 50, conexiones: 400, porIp: 60, altasPorIp: 120,      // por red: en una fiesta, todos entran por el mismo wifi
  saluda: 10000,         // lo que tiene una conexión para decir quién es, en milésimas
  dato: 24000,           // letras que puede medir un mensaje cifrado
  adjunto: 1900 * 1024, adjuntosDia: 150, baul: 4000 * MB, porPersona: 150 * MB, porIpDia: 150 * MB,
  aparatos: 4, aparatoVive: 60 * DIA, aparatosDia: 12,
  salasDia: 200, rotasDia: 12,      // grupos nuevos por persona, y veces que alguien puede decir «mi llave de este grupo no abre»
  avatares: 12,                     // por cuenta
  bloqueos: 300, caros: 60,         // y pedidos pesados (historia, llaves…) cada 5 segundos
};
const ROPERO = creaRopero(ROPA);                                          // las mismas reglas de ropa que usa la página
const HAB = /^hab-\d{8}$/, ABC = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";      // los habitantes · las letras del código de invitación, sin las que se confunden
const SE_FUE = "Alguien que ya se fue";                                    // 21 letras: nadie puede llamarse así (los nombres llegan a 20)
const ID = /^[\w-]{12}$/, KID = /^[0-9a-f]{16}$/, B64 = /^[\w+/=-]+$/;

const azar = (n) => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(n)))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=/g, "");
const huella = async (s) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)))].map((b) => b.toString(16).padStart(2, "0")).join("");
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
      "llaveros (persona TEXT NOT NULL, kid TEXT NOT NULL, publica TEXT NOT NULL, creada INTEGER NOT NULL, vista INTEGER NOT NULL, PRIMARY KEY (persona, kid)) WITHOUT ROWID",
      "contactos (a TEXT NOT NULL, b TEXT NOT NULL, estado INTEGER NOT NULL, dijo TEXT NOT NULL, cuando INTEGER NOT NULL, PRIMARY KEY (a, b)) WITHOUT ROWID",
      "bloqueos (quien TEXT NOT NULL, a TEXT NOT NULL, PRIMARY KEY (quien, a)) WITHOUT ROWID",
      "salas (id TEXT PRIMARY KEY, conjunto TEXT UNIQUE NOT NULL, epoca INTEGER NOT NULL, ultimo INTEGER NOT NULL DEFAULT 0, creada INTEGER NOT NULL)",
      "miembros (persona TEXT NOT NULL, sala TEXT NOT NULL, leido INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (persona, sala)) WITHOUT ROWID",
      "llaves (sala TEXT NOT NULL, epoca INTEGER NOT NULL, persona TEXT NOT NULL, kid TEXT NOT NULL, sobre TEXT NOT NULL, prueba TEXT NOT NULL, PRIMARY KEY (sala, epoca, persona, kid)) WITHOUT ROWID",
      "devueltas (sala TEXT NOT NULL, epoca INTEGER NOT NULL, persona TEXT NOT NULL, kid TEXT NOT NULL, de TEXT NOT NULL, sobre TEXT NOT NULL, PRIMARY KEY (sala, epoca, persona, kid, de)) WITHOUT ROWID",
      "sellos (persona TEXT NOT NULL, kid TEXT NOT NULL, con TEXT NOT NULL, publica TEXT NOT NULL, sellado TEXT NOT NULL, creado INTEGER NOT NULL, PRIMARY KEY (persona, kid, con)) WITHOUT ROWID",
      "mensajes (id INTEGER PRIMARY KEY AUTOINCREMENT, sala TEXT NOT NULL, de TEXT NOT NULL, epoca INTEGER NOT NULL, cid TEXT NOT NULL, dato TEXT, creado INTEGER NOT NULL, borrado INTEGER, UNIQUE (sala, de, cid))",
      "adjuntos (id TEXT PRIMARY KEY, sala TEXT NOT NULL, de TEXT NOT NULL, bytes INTEGER NOT NULL, mensaje INTEGER, creado INTEGER NOT NULL)",
      "gasto (dia TEXT NOT NULL, que TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (dia, que)) WITHOUT ROWID",
      "sales (dia TEXT PRIMARY KEY, sal TEXT NOT NULL) WITHOUT ROWID",
      "perfiles (persona TEXT PRIMARY KEY, raiz TEXT NOT NULL) WITHOUT ROWID",
      "codigos (codigo TEXT PRIMARY KEY, persona TEXT UNIQUE NOT NULL, creado INTEGER NOT NULL)",
      "llegadas (persona TEXT PRIMARY KEY, de TEXT NOT NULL, cuando INTEGER NOT NULL) WITHOUT ROWID",
      "aceptos (persona TEXT NOT NULL, version TEXT NOT NULL, cuando INTEGER NOT NULL, PRIMARY KEY (persona, version)) WITHOUT ROWID",      // qué versión de los términos y del aviso aceptó, y cuándo
      "vetos (quien TEXT PRIMARY KEY, id TEXT NOT NULL) WITHOUT ROWID",                                                                     // borró su cuenta y alguien lo tenía bloqueado: si vuelve, el bloqueo sigue (ver olvida)
      ...TABLAS,
    ]) this.sql.exec("CREATE TABLE IF NOT EXISTS " + t);
    if (!this.fila("SELECT 1 FROM pragma_table_info('mensajes') WHERE name = 'mudo'")) this.sql.exec("ALTER TABLE mensajes ADD COLUMN mudo INTEGER");      // las reacciones: se guardan como mensaje, pero no cuentan como «sin leer»
    if (!this.fila("SELECT 1 FROM pragma_table_info('personas') WHERE name = 'ropa'")) this.sql.exec("ALTER TABLE personas ADD COLUMN ropa TEXT NOT NULL DEFAULT ''");      // lo que trae puesto cada avatar: «arriba|abajo|pies» (nucleo/ropero.js)
    for (const i of ["miembros_sala ON miembros (sala)", "mensajes_sala ON mensajes (sala, id)", "adjuntos_mensaje ON adjuntos (mensaje)", "adjuntos_de ON adjuntos (de, creado)", "bloqueos_a ON bloqueos (a)", "mensajes_borrado ON mensajes (borrado) WHERE borrado IS NOT NULL", "perfiles_raiz ON perfiles (raiz)", "llegadas_de ON llegadas (de)", ...INDICES]) this.sql.exec("CREATE INDEX IF NOT EXISTS " + i);
  }

  filas(q, ...v) { return this.sql.exec(q, ...v).toArray(); }
  fila(q, ...v) { return this.filas(q, ...v)[0]; }
  /** ¿Todavía cabe hoy? Suma `cuanto` a la cuenta del día y dice si se pasó de `tope`. */
  cabeHoy(que, tope, cuanto = 1) { const dia = new Date().toISOString().slice(0, 10), n = this.fila("INSERT INTO gasto (dia, que, n) VALUES (?1, ?2, ?3) ON CONFLICT (dia, que) DO UPDATE SET n = n + ?3 RETURNING n", dia, que, cuanto).n; if (this.dia !== dia) { this.dia = dia; this.sql.exec("DELETE FROM gasto WHERE dia < ?", dia); } return n <= tope; }
  /** La red de quien entra, revuelta con una sal que cambia y se tira cada día: sirve para contar, no para saber de dónde es nadie. */
  async red(req) {
    const dia = new Date().toISOString().slice(0, 10); if (this.salHoy?.dia !== dia) { this.sql.exec("INSERT OR IGNORE INTO sales (dia, sal) VALUES (?, ?)", dia, azar(24)); this.sql.exec("DELETE FROM sales WHERE dia < ?", dia); this.salHoy = this.fila("SELECT dia, sal FROM sales WHERE dia = ?", dia); }
    return (await huella(this.salHoy.sal + "|" + redDe(req))).slice(0, 16);
  }

  // ── Conexiones ──────────────────────────────────────────────────────────────────────────────────────────────
  // Cada conexión trae pegado (y sobrevive a que el objeto se duerma): { ip, id, raiz, nombre, avatar, ropa, prueba, kid, ficha, pos, corro, pide, sombra, bloqueados }   (bloqueados: la raíz de cada quien, para que cambiar de avatar no sirva de escondite)
  async fetch(req) {
    const url = new URL(req.url);
    if (url.pathname === "/api/plaza/adjunto") return this.adjunto(req, url);
    const ip = await this.red(req), t = Date.now(); let todas = this.ctx.getWebSockets();
    if (todas.length >= TOPES.conexiones / 2 || this.ctx.getWebSockets(ip).length >= TOPES.porIp / 2) { for (const w of todas) { const s = w.deserializeAttachment(); if (!s?.id && t - (s?.t || 0) > TOPES.saluda) w.close(1008, "sin saludar"); } todas = todas.filter((w) => w.readyState === 1); }      // las que entraron y nunca dijeron quiénes son no le quitan el lugar a nadie
    if (todas.length >= TOPES.conexiones || this.ctx.getWebSockets(ip).filter((w) => w.readyState === 1).length >= TOPES.porIp) return new Response("lleno", { status: 429 });
    const [suyo, mio] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(mio, [ip]); mio.serializeAttachment({ ip, t });
    return new Response(null, { status: 101, webSocket: suyo });
  }
  /** Las conexiones que ya dijeron quiénes son: [ws, lo que traen pegado]. */
  *gente() { for (const ws of this.ctx.getWebSockets()) { if (ws.readyState !== 1) continue; const s = ws.deserializeAttachment(); if (s?.id) yield [ws, s]; } }
  pon(ws, s, cambio) { Object.assign(s, cambio); ws.serializeAttachment(s); return s; }
  manda(ws, m) { try { ws.send(typeof m === "string" ? m : JSON.stringify(m)); } catch { /* ya se fue */ } }
  /** Con `de`: es cosa de esa persona, y a quien la bloqueó (o a quien ella bloqueó) no le llega. */
  aPersonas(ids, m, menos, de = null) { const son = new Set(ids), txt = JSON.stringify(m); for (const [ws, s] of this.gente()) if (son.has(s.id) && ws !== menos && !(de && this.peleados(de, s))) this.manda(ws, txt); }
  peleados(a, b) { return a.bloqueados.includes(b.raiz || b.id) || b.bloqueados.includes(a.raiz || a.id); }
  seVen(a, b) { return a.id !== b.id && !a.sombra && !b.sombra && !this.peleados(a, b); }
  /** ¿Puede entrar `s` a ese corro? 'lleno', 'ahorita-no' (alguien de ahí y él están bloqueados) o '' si sí. */
  noEntra(s, corro) { const l = this.delCorro(corro); return l.length >= TOPES.corro ? "lleno" : l.some(([, o]) => o.id !== s.id && this.peleados(s, o)) ? "ahorita-no" : ""; }
  tarjeta(s) { return { id: s.id, nombre: s.nombre, avatar: s.avatar, ropa: this.seLeVe(s), pos: s.pos, corro: s.corro || null }; }
  /** Lo que los demás le ven: lo que se está probando en la tienda o, si no, lo suyo. */
  seLeVe(s) { return s.prueba ?? s.ropa ?? ""; }

  async webSocketMessage(ws, crudo) {
    if (typeof crudo !== "string" || crudo.length > 90000) return ws.close(1009, "muy grande");
    const t = Date.now(), r = this.ritmo.get(ws) || { t, n: 0, c: 0, m: [] }; this.ritmo.set(ws, r);
    if (t - r.t > 5000) { r.t = t; r.n = r.c = 0; } if (++r.n > 150) return ws.close(1008, "muy seguido");
    let m; try { m = JSON.parse(crudo); } catch { return ws.close(1007, "no se entiende"); }
    const s = ws.deserializeAttachment() || {};
    if (Array.isArray(m)) { if (s.id && m[0] === "p") this.mueve(ws, s, m); return; }
    const n = Number.isInteger(m?.n) ? m.n : 0, hace = PEDIDOS[m?.t];
    if (!hace || (!s.id && m.t !== "hola")) return this.manda(ws, { t: "r", n, mal: s.id ? "no-existe" : "sin-sesion" });
    if (CAROS.has(m.t) && ++r.c > TOPES.caros) return this.manda(ws, { t: "r", n, mal: "muy-seguido" });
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
  /** hola { pase?, invitado?, nombre?, avatar, publica, pos, yo?, nuevo?, de?, desde? }      yo: con cuál de sus avatares entra (si no dice, con el primero) · nuevo: estrena
   *  otro avatar (el número lo pone el aparato: si se cae la red y lo repite, no salen dos) · de: el código de quien lo invitó · desde: la última hora de la que esta página supo algo; se le dice qué se borró mientras no estaba */
  async hola(ws, s, m) {
    if (s.id) return "ya"; const ahora = Date.now();
    const publica = String(m.publica || ""), avatar = /^[vh]\d{1,4}$/.test(m.avatar) ? m.avatar : "v51", pos = posBuena(m.pos);
    if (!pos || !(await llaveBuena(publica))) return "faltan-datos";
    const kid = (await huella(publica)).slice(0, 16);
    let quien = null, deInvitado = null;
    if (/^[\w-]{40,60}$/.test(m.invitado || "")) deInvitado = await huella("invitado|" + m.invitado);
    if (m.pase) { let c; try { c = await verificarPase(m.pase, ["isla.capitaltorreon.com", "localhost"], this.env.JWKS_PRUEBA, true); } catch { return "luego"; } if (!c?.sub) return "pase"; quien = await huella("casa|" + c.sub); }
    if (!quien && !deInvitado) return "sin-sesion"; if (ws.deserializeAttachment()?.id) return "ya";
    let p = quien && this.fila("SELECT * FROM personas WHERE quien = ?", quien), nueva = false; const nuevo = /^[\w-]{12,40}$/.test(m.nuevo || "") ? m.nuevo : null;
    if (!p && deInvitado) { p = this.fila("SELECT * FROM personas WHERE quien = ?", deInvitado); if (p && quien) this.sql.exec("UPDATE personas SET quien = ? WHERE id = ?", quien, p.id); }      // entró de invitado y luego inició sesión: es la misma persona, no pierde nada
    const alta = (q) => { const v = this.fila("SELECT id FROM vetos WHERE quien = ?", q); if (v) this.sql.exec("DELETE FROM vetos WHERE quien = ?", q); const x = { id: v?.id || azar(9), quien: q, nombre: this.libre(nombreBueno(m.nombre) || "Visitante"), avatar }; this.sql.exec("INSERT INTO personas (id, quien, nombre, plano, avatar, creada, vista) VALUES (?, ?, ?, ?, ?, ?, ?)", x.id, x.quien, x.nombre, plano(x.nombre), avatar, ahora, ahora); return x; };
    if (!p) {
      if (m.yo) return "perfil"; if (!this.cabeHoy("alta:" + s.ip, TOPES.altasPorIp)) return "muchas-altas";
      p = alta(quien || deInvitado); nueva = true; this.invitadoPor(p, m.de); apunta(this, ahora, "nuevas", "gente");
    }
    const raiz = p.id, vino = nueva ? 0 : this.fila(`SELECT max(vista) AS v FROM personas WHERE id IN (${this.de(this.suyas(raiz))})`, ...this.suyas(raiz)).v; if (diaDe(vino) !== diaDe(ahora)) apunta(this, ahora, "visitas", "gente");      // cada cuenta, una vez al día
    if (nuevo && !nueva) {
      const q = await huella(`otro|${raiz}|${nuevo}`); if (ws.deserializeAttachment()?.id) return "ya"; p = this.fila("SELECT * FROM personas WHERE quien = ?", q);
      if (!p) { if (this.suyas(raiz).length >= TOPES.avatares) return "muchos-avatares"; if (!this.cabeHoy("alta:" + s.ip, TOPES.altasPorIp)) return "muchas-altas"; p = alta(q); nueva = true; this.sql.exec("INSERT INTO perfiles (persona, raiz) VALUES (?, ?)", p.id, raiz); }
    } else if (m.yo && m.yo !== raiz) { p = ID.test(m.yo) && this.fila("SELECT * FROM personas WHERE id = (SELECT persona FROM perfiles WHERE persona = ? AND raiz = ?)", m.yo, raiz); if (!p) return "perfil"; }      // ese avatar no es de esta cuenta
    if (/^\d{4}-\d\d-\d\d$/.test(m.acepto || "")) this.sql.exec("INSERT OR IGNORE INTO aceptos (persona, version, cuando) VALUES (?, ?, ?)", raiz, m.acepto, ahora);
    if (!nueva) this.sql.exec("UPDATE personas SET vista = ?, avatar = ? WHERE id = ?", ahora, avatar, p.id);
    let ropa = p.ropa || ""; if (ropa && ROPERO.bueno(ropa, sexoDe(avatar)) === null) { ropa = ""; this.sql.exec("UPDATE personas SET ropa = '' WHERE id = ?", p.id); }      // cambió de cuerpo: esa ropa ya no le queda
    const suyos = () => this.aparatos([p.id]).map((a) => a.k).sort().join(), eran = suyos(); if (!this.fila("SELECT 1 FROM llaveros WHERE persona = ? AND kid = ?", p.id, kid) && !this.cabeHoy("aparato:" + p.id, TOPES.aparatosDia)) return "muchos-aparatos";
    this.sql.exec("INSERT INTO llaveros (persona, kid, publica, creada, vista) VALUES (?, ?, ?, ?, ?) ON CONFLICT (persona, kid) DO UPDATE SET vista = excluded.vista", p.id, kid, publica, ahora, ahora); if (suyos() !== eran) this.sala.clear();      // cambió con qué aparatos lee: sus salas necesitan llave nueva
    for (const [w, o] of this.gente()) if (o.id === p.id && !o.sombra) {                                                             // la misma persona en otra ventana: ésta la releva en el mundo, la otra conserva el chat
      for (const [v, q] of this.gente()) if (this.seVen(o, q)) this.manda(v, { t: "sale", id: o.id }); if (o.corro) this.recien.set(p.id, { corro: o.corro, t: ahora });
      if (o.corro) this.dejaCorro(w, o, true); this.pon(w, o, { sombra: true }); this.manda(w, { t: "sombra" });
    }
    this.pon(ws, s, { id: p.id, raiz, nombre: p.nombre, avatar, ropa, prueba: null, kid, ficha: azar(24), pos, corro: null, pide: null, sombra: false, bloqueados: this.raices(this.bloqueadosDe(raiz)) });
    const aqui = []; for (const [w, o] of this.gente()) if (w !== ws && this.seVen(s, o) && cerca(pos, o.pos) < TOPES.vista ** 2) { aqui.push(this.tarjeta(o)); this.manda(w, { t: "llega", ...this.tarjeta(s) }); }
    return { yo: { id: p.id, nombre: p.nombre, avatar, ropa, kid }, ropero: this.comprada(raiz), ficha: s.ficha, aqui, corro: s.corro, bloqueados: this.tarjetas(this.bloqueadosDe(raiz)), salas: this.misSalas(p.id), hora: ahora, perfiles: this.perfiles(raiz), codigo: this.codigoDe(p.id), llegaron: this.llegaron(raiz), suelto: quien && deInvitado ? this.suelto(deInvitado, raiz) : null,
      borrados: Number.isInteger(m.desde) ? this.filas("SELECT id, borrado FROM mensajes WHERE borrado > ? AND sala IN (SELECT sala FROM miembros WHERE persona = ?) ORDER BY borrado DESC LIMIT 1000", m.desde - 5000, p.id) : [] };
  }

  // ── Los avatares de una cuenta ──────────────────────────────────────────────────────────────────────────────
  raizDe(id) { return this.fila("SELECT raiz FROM perfiles WHERE persona = ?", id)?.raiz || id; }
  raices(ids) { return [...new Set(ids.map((x) => this.raizDe(x)))]; }
  suyas(raiz) { return [raiz, ...this.filas("SELECT persona FROM perfiles WHERE raiz = ?", raiz).map((x) => x.persona)]; }
  de(l) { return l.map(() => "?").join(); }
  /** Sólo para su dueño: todos sus avatares, con cuántas pláticas tienen algo sin leer. */
  perfiles(raiz) { const l = this.suyas(raiz); return this.filas(`SELECT id, nombre, avatar, ropa, creada, vista FROM personas WHERE id IN (${this.de(l)}) ORDER BY creada`, ...l).map((x) => ({ ...x, primero: x.id === raiz, sin: this.fila("SELECT count(*) AS n FROM miembros m JOIN salas s ON s.id = m.sala WHERE m.persona = ?1 AND s.ultimo > m.leido AND EXISTS (SELECT 1 FROM mensajes x WHERE x.sala = s.id AND x.id > m.leido AND x.de <> ?1 AND x.borrado IS NULL AND x.mudo IS NULL)", x.id).n, platicas: this.fila("SELECT count(*) AS n FROM miembros m JOIN salas s ON s.id = m.sala WHERE m.persona = ? AND s.ultimo > 0", x.id).n })); }
  bloqueadosDe(raiz) { const l = this.suyas(raiz); return this.filas(`SELECT DISTINCT a FROM bloqueos WHERE quien IN (${this.de(l)}) LIMIT ${TOPES.bloqueos}`, ...l).map((x) => x.a); }
  /** Lo que se platicó en este aparato antes de iniciar sesión con una cuenta que ya existía. No se junta solo (podría ser de otra persona de la casa): se le ofrece. */
  suelto(deInvitado, raiz) { const g = this.fila("SELECT id, nombre, avatar FROM personas WHERE quien = ?", deInvitado); return g && g.id !== raiz && this.fila("SELECT 1 FROM miembros m JOIN salas s ON s.id = m.sala WHERE m.persona = ? AND s.ultimo > 0 LIMIT 1", g.id) ? { nombre: g.nombre, avatar: g.avatar } : null; }
  /** adopta { invitado }: «sí era yo»: ese avatar de invitado, con todas sus pláticas, pasa a esta cuenta. */
  async adopta(ws, s, m) {
    if (!/^[\w-]{40,60}$/.test(m.invitado || "")) return "faltan-datos"; const g = this.fila("SELECT id FROM personas WHERE quien = ?", await huella("invitado|" + m.invitado)); if (!g || g.id === s.raiz) return "no-existe";
    const l = this.suyas(g.id); if (l.length + this.suyas(s.raiz).length > TOPES.avatares * 2) return "muchos-avatares";
    this.ctx.storage.transactionSync(() => { this.sql.exec("UPDATE personas SET quien = ? WHERE id = ?", "suyo|" + g.id, g.id); this.sql.exec("UPDATE perfiles SET raiz = ? WHERE raiz = ?", s.raiz, g.id); this.sql.exec("INSERT INTO perfiles (persona, raiz) VALUES (?, ?)", g.id, s.raiz); this.sql.exec("UPDATE OR IGNORE compras SET persona = ? WHERE persona = ?", s.raiz, g.id); });
    this.sala.clear(); for (const [w, o] of this.gente()) if (l.includes(o.id)) this.pon(w, o, { raiz: s.raiz }); return { perfiles: this.perfiles(s.raiz) };
  }

  // ── Irse del todo ───────────────────────────────────────────────────────────────────────────────────────────
  /** olvida { seguro: 'BORRAR' }: el derecho a que se borre todo lo suyo (web/privacidad). Se van sus avatares, llaves, contactos, fotos, audios y lo que escribió; a quienes platicaron con
   *  él les queda la marca de «borrado», como cuando se borra uno por uno. Lo que ellos le dijeron es de ellos y se queda. Si alguien lo tenía bloqueado, queda sólo la huella de su cuenta
   *  con un número nuevo, para que borrarse y volver a entrar no sirva de escondite. */
  async olvida(ws, s, m) {
    if (m.seguro !== "BORRAR") return "faltan-datos"; const l = this.suyas(s.raiz), en = this.de(l), son = new Set(l), t = Date.now(), avisos = [], suyas = [];
    for (const [w, o] of [...this.gente()]) if (son.has(o.id)) { this.sale(w); suyas.push(w); } for (const x of l) this.recien.delete(x);
    const quien = this.fila("SELECT quien FROM personas WHERE id = ?", s.raiz)?.quien, loVetan = this.filas(`SELECT DISTINCT quien FROM bloqueos WHERE a IN (${en}) AND quien NOT IN (${en})`, ...l, ...l).map((x) => x.quien);
    this.ctx.storage.transactionSync(() => {
      for (const { id, conjunto } of this.filas(`SELECT id, conjunto FROM salas WHERE id IN (SELECT sala FROM miembros WHERE persona IN (${en}))`, ...l)) {
        const otros = conjunto.split(",").filter((x) => !son.has(x) && !HAB.test(x) && this.fila("SELECT 1 FROM personas WHERE id = ?", x));
        if (!otros.length) { this.sql.exec("UPDATE adjuntos SET mensaje = -1 WHERE sala = ?", id); for (const q of ["mensajes", "llaves", "devueltas", "miembros"]) this.sql.exec(`DELETE FROM ${q} WHERE sala = ?`, id); this.sql.exec("DELETE FROM salas WHERE id = ?", id); continue; }
        this.sql.exec(`UPDATE mensajes SET dato = NULL, borrado = ? WHERE sala = ? AND borrado IS NULL AND de IN (${en})`, t, id, ...l); avisos.push([otros, { t: "olvido", sala: id, de: l.filter((x) => conjunto.includes(x)), a: t }]);
      }
      this.sql.exec(`UPDATE adjuntos SET mensaje = -1 WHERE de IN (${en})`, ...l);
      for (const [q, c] of [["llaves", "persona"], ["devueltas", "persona"], ["miembros", "persona"], ["llaveros", "persona"], ["sellos", "persona"], ["codigos", "persona"], ["llegadas", "persona"], ["llegadas", "de"], ["contactos", "a"], ["contactos", "b"], ["bloqueos", "quien"], ["bloqueos", "a"], ["aceptos", "persona"], ["compras", "persona"], ["perfiles", "persona"], ["personas", "id"]]) this.sql.exec(`DELETE FROM ${q} WHERE ${c} IN (${en})`, ...l);
      if (loVetan.length && quien) { const id = azar(9); this.sql.exec("INSERT OR REPLACE INTO vetos (quien, id) VALUES (?, ?)", quien, id); for (const x of loVetan) this.sql.exec("INSERT OR IGNORE INTO bloqueos (quien, a) VALUES (?, ?)", x, id); }
      this.sql.exec("DELETE FROM vetos WHERE id NOT IN (SELECT a FROM bloqueos)");
    });
    this.sala.clear(); for (const w of suyas) { const { ip } = w.deserializeAttachment(); w.serializeAttachment({ ip, t }); if (w !== ws) { this.manda(w, { t: "olvidada" }); w.close(1000, "olvidada"); } }
    for (const [w, o] of this.gente()) if (o.bloqueados.includes(s.raiz)) this.pon(w, o, { bloqueados: this.raices(this.bloqueadosDe(o.raiz || o.id)) });
    for (const [ids, a] of avisos) this.aPersonas(ids, a); if (this.fila("SELECT 1 FROM adjuntos WHERE mensaje = -1 LIMIT 1")) await this.ctx.storage.setAlarm(t + 1000); return { adios: t };
  }

  // ── Invitar ─────────────────────────────────────────────────────────────────────────────────────────────────
  /** El código que va en su QR. Es al azar: de él no se saca quién es, y cada avatar tiene el suyo. */
  codigoDe(id) {
    const ya = this.fila("SELECT codigo FROM codigos WHERE persona = ?", id); if (ya) return ya.codigo;
    for (;;) { const x = [...crypto.getRandomValues(new Uint8Array(7))].map((b) => ABC[b % 32]).join(""); if (this.fila("SELECT 1 FROM codigos WHERE codigo = ?", x)) continue; this.sql.exec("INSERT INTO codigos (codigo, persona, creado) VALUES (?, ?, ?)", x, id, Date.now()); return x; }
  }
  /** Alguien nuevo llegó con el código de otra persona: se cuenta una sola vez y, si ella anda por aquí, se le avisa. */
  invitadoPor(p, de) {
    const f = /^[2-9A-Z]{7}$/.test(de || "") && this.fila("SELECT persona FROM codigos WHERE codigo = ?", de); if (!f) return;
    this.sql.exec("INSERT OR IGNORE INTO llegadas (persona, de, cuando) VALUES (?, ?, ?)", p.id, f.persona, Date.now()); this.aPersonas(this.suyas(this.raizDe(f.persona)), { t: "llegaron", nombre: p.nombre, avatar: p.avatar, n: this.llegaron(this.raizDe(f.persona)) });
  }
  llegaron(raiz) { const l = this.suyas(raiz); return this.fila(`SELECT count(*) AS n FROM llegadas WHERE de IN (${this.de(l)})`, ...l).n; }

  /** Se le cayó la red un momento: vuelve a donde estaba platicando, si siguen ahí. */
  vuelve(ws) {
    const s = ws.deserializeAttachment(), antes = this.recien.get(s?.id); this.recien.delete(s?.id); if (!antes || Date.now() - antes.t > 45000) return;
    const otro = [...this.gente()].find(([w, o]) => w !== ws && (o.corro === antes.corro || o.deja === antes.corro) && this.seVen(s, o) && cerca(s.pos, o.pos) < TOPES.junto ** 2); if (!otro || this.noEntra(s, antes.corro)) return; this.manda(ws, { t: "regresa" }); this.junta(ws, s, otro[0], otro[1]);
  }
  libre(n) { const esta = (x) => this.fila("SELECT 1 FROM personas WHERE plano = ?", plano(x)); if (!esta(n)) return n; for (let i = 2; i < 40; i++) if (!esta(n.slice(0, 17) + i)) return n.slice(0, 17) + i; return n.slice(0, 14) + (1000 + Math.floor(Math.random() * 899999)); }
  tarjetas(ids) { const r = []; for (let i = 0; i < ids.length; i += 90) { const l = ids.slice(i, i + 90); r.push(...this.filas(`SELECT id, nombre, avatar FROM personas WHERE id IN (${l.map(() => "?")})`, ...l)); } const hay = new Set(r.map((x) => x.id)); for (const id of ids) if (!hay.has(id) && !HAB.test(id)) r.push({ id, nombre: SE_FUE, avatar: null }); return r; }
  misSalas(id) {
    const l = this.filas("SELECT s.id, s.conjunto, s.epoca, s.ultimo, m.leido FROM miembros m JOIN salas s ON s.id = m.sala WHERE m.persona = ? ORDER BY s.ultimo DESC LIMIT 1000", id), de = new Set();
    for (const s of l) { s.con = s.conjunto.split(","); delete s.conjunto; s.con.forEach((x) => de.add(x)); s.sin = s.ultimo > s.leido ? this.fila("SELECT count(*) AS n FROM (SELECT 1 FROM mensajes WHERE sala = ? AND id > ? AND de <> ? AND borrado IS NULL AND mudo IS NULL LIMIT 100)", s.id, s.leido, id).n : 0; }
    return { lista: l, gente: this.tarjetas([...de]) };
  }
  nombre(ws, s, m) {
    const n = nombreBueno(m.nombre); if (!n) return "nombre-malo"; if (this.fila("SELECT 1 FROM personas WHERE plano = ? AND id <> ?", plano(n), s.id)) return "nombre-ocupado";
    this.sql.exec("UPDATE personas SET nombre = ?, plano = ? WHERE id = ?", n, plano(n), s.id); for (const [w, o] of this.gente()) if (o.id === s.id) this.pon(w, o, { nombre: n }); s.nombre = n;
    this.seSabe(s); return { nombre: n };
  }
  /** cuerpo { avatar }: el mismo avatar, con otra apariencia. */
  cuerpo(ws, s, m) {
    if (!/^[vh]\d{1,4}$/.test(m.avatar || "")) return "faltan-datos"; this.sql.exec("UPDATE personas SET avatar = ? WHERE id = ?", m.avatar, s.id);
    const ropa = ROPERO.bueno(s.ropa || "", sexoDe(m.avatar)) ?? ""; if (ropa !== s.ropa) this.sql.exec("UPDATE personas SET ropa = ? WHERE id = ?", ropa, s.id);
    for (const [w, o] of this.gente()) if (o.id === s.id) this.pon(w, o, { avatar: m.avatar, ropa, prueba: null }); Object.assign(s, { avatar: m.avatar, ropa, prueba: null }); this.seSabe(s); return { avatar: m.avatar, ropa };
  }
  /** La ropa que compró esa cuenta: la ven todos sus avatares. */
  comprada(raiz) { return this.filas("SELECT DISTINCT articulo FROM compras WHERE persona = ? AND cat = 'ropa'", raiz).map((x) => x.articulo.slice(2)); }
  /** ponte { ropa }: lo que trae puesto, y así se queda. Sólo de lo suyo: con lo que llegó y lo que su cuenta compró.
   *  ponte { ropa, prueba: true }: se lo está probando. Los demás lo ven, pero no se guarda; `ponte { prueba: false }` lo regresa a lo suyo. */
  ponte(ws, s, m) {
    if (m.prueba === false) { this.pon(ws, s, { prueba: null }); this.seSabe(s); return { ropa: s.ropa || "" }; }
    const sexo = sexoDe(s.avatar), ropa = ROPERO.bueno(m.ropa, sexo); if (ropa === null) return "no-existe";
    if (m.prueba) { this.pon(ws, s, { prueba: ropa }); this.seSabe(s); return { ropa }; }
    const mia = new Set(this.comprada(s.raiz)); if (ROPERO.ids(ropa).some((id) => !mia.has(id) && !ROPERO.esDeInicio(id, s.id, sexo))) return "no-es-tuya";
    this.sql.exec("UPDATE personas SET ropa = ? WHERE id = ?", ropa, s.id); for (const [w, o] of this.gente()) if (o.id === s.id) this.pon(w, o, { ropa, prueba: null }); Object.assign(s, { ropa, prueba: null }); this.seSabe(s); return { ropa };
  }
  /** Su nombre y su apariencia de ahora, para quienes lo tienen cerca o platican con él. */
  seSabe(s) { for (const [w, o] of this.gente()) if (this.seVen(s, o) && (o.corro && o.corro === s.corro || cerca(s.pos, o.pos) < TOPES.vista ** 2)) this.manda(w, { t: "ficha", id: s.id, nombre: s.nombre, avatar: s.avatar, ropa: this.seLeVe(s) }); }
  /** respalda { kid, sellado }: la llave privada de uno de sus aparatos, sellada con el código de ÉSTE, que sólo tiene su dueño. El servidor no la puede abrir.
   *  Así el código de cualquiera de sus aparatos abre también lo que ese aparato ya había recuperado de los otros. */
  respalda(ws, s, m) {
    if (!KID.test(m.kid) || !B64.test(m.sellado || "") || m.sellado.length > 2000) return "faltan-datos"; const l = this.suyas(s.raiz), a = this.fila(`SELECT persona, publica FROM llaveros WHERE kid = ? AND persona IN (${this.de(l)})`, m.kid, ...l); if (!a) return "no-existe";
    this.sql.exec("INSERT INTO sellos (persona, kid, con, publica, sellado, creado) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (persona, kid, con) DO UPDATE SET sellado = excluded.sellado, creado = excluded.creado", a.persona, m.kid, s.kid, a.publica, m.sellado, Date.now()); return {};
  }
  /** Los de todos sus avatares: un solo código los abre. */
  respaldos(ws, s) { const l = this.suyas(s.raiz); return { lista: this.filas(`SELECT kid, publica, sellado FROM sellos WHERE persona IN (${this.de(l)}) ORDER BY creado DESC LIMIT 600`, ...l) }; }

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
    if (k && !k.estado && k.dijo === o.id && t - k.cuando < 3 * 60e3) return "ahorita-no"; const no = o.corro ? this.noEntra(s, o.corro) : s.corro ? this.noEntra(o, s.corro) : ""; if (no) return no;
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
    for (const [v, z] of q.corro ? this.delCorro(q.corro) : []) if (z.id !== s.id) this.manda(v, { t: "solicitud", de: { id: o.id }, atendida: true });
    if (m.si || q.a === s.id) this.sql.exec("INSERT INTO contactos (a, b, estado, dijo, cuando) VALUES (?, ?, ?, ?, ?) ON CONFLICT (a, b) DO UPDATE SET estado = max(estado, excluded.estado), dijo = excluded.dijo, cuando = excluded.cuando", a, b, m.si ? 1 : 0, s.id, Date.now());
    this.manda(w, { t: "respuesta", de: s.id, nombre: s.nombre, si: !!m.si }); if (!m.si) return {};
    if (cerca(s.pos, o.pos) > (TOPES.pedir * 2) ** 2) return "lejos";
    const voy = !s.corro && o.corro, no = voy ? this.noEntra(s, o.corro) : s.corro ? this.noEntra(o, s.corro) : ""; if (no) return no;
    if (voy) this.junta(ws, s, w, o); else this.junta(w, o, ws, s); return {};
  }
  sal(ws, s) { this.dejaCorro(ws, s); return {}; }
  bloquea(ws, s, m) {
    if (!ID.test(m.a) || HAB.test(m.a)) return "faltan-datos"; const mias = this.suyas(s.raiz), suyas = this.suyas(this.raizDe(m.a)); if (mias.includes(m.a)) return "faltan-datos"; const x = this.presente(m.a);
    if (m.si === false) this.sql.exec(`DELETE FROM bloqueos WHERE quien IN (${this.de(mias)}) AND a IN (${this.de(suyas)})`, ...mias, ...suyas);
    else { if (!this.fila("SELECT 1 FROM personas WHERE id = ?", m.a)) return "no-existe"; if (s.bloqueados.length >= TOPES.bloqueos) return "muchos"; this.sql.exec("INSERT OR IGNORE INTO bloqueos (quien, a) VALUES (?, ?)", s.id, m.a); if (s.corro && x && x[1].corro === s.corro) this.dejaCorro(ws, s); if (x) { this.manda(x[0], { t: "sale", id: s.id }); this.manda(ws, { t: "sale", id: m.a }); } }
    const son = this.bloqueadosDe(s.raiz), bloqueados = this.raices(son); for (const [w, o] of this.gente()) if ((o.raiz || o.id) === s.raiz) this.pon(w, o, { bloqueados }); s.bloqueados = bloqueados;
    if (m.si === false && x && this.seVen(s, x[1]) && cerca(s.pos, x[1].pos) < TOPES.vista ** 2) { this.manda(x[0], { t: "llega", ...this.tarjeta(s) }); this.manda(ws, { t: "llega", ...this.tarjeta(x[1]) }); }
    return { bloqueados: this.tarjetas(son) };
  }

  // ── Las salas y sus llaves ──────────────────────────────────────────────────────────────────────────────────
  /** Los aparatos vivos de cada quien: a ésos hay que darles la llave de lo que se escriba. */
  aparatos(ids) {
    const t = Date.now() - TOPES.aparatoVive, r = [];
    for (const id of ids) { const l = this.filas("SELECT persona AS p, kid AS k, publica AS u, vista FROM llaveros WHERE persona = ? ORDER BY vista DESC, kid LIMIT ?", id, TOPES.aparatos); for (const [i, x] of l.entries()) if (!i || x.vista > t) { delete x.vista; r.push(x); } }
    return r;
  }
  deSala(id) {
    let x = this.sala.get(id); if (x) return x; const f = ID.test(id) && this.fila("SELECT * FROM salas WHERE id = ?", id); if (!f) return null;
    const con = f.conjunto.split(","), tiene = new Set(this.filas("SELECT persona || kid AS x FROM llaves WHERE sala = ? AND epoca = ?", id, f.epoca).map((l) => l.x)), aparatos = this.aparatos(con);
    x = { id, con, de: new Set(con), epoca: f.epoca, aparatos, raices: null, completa: aparatos.every((a) => tiene.has(a.p + a.k)) }; if (this.sala.size > 400) this.sala.clear(); this.sala.set(id, x); return x;
  }
  conjunto(s, con) { const l = [...new Set([s.id, ...(Array.isArray(con) ? con : [])])].sort(); return l.length > 1 && l.length <= TOPES.corro && l.every((x) => ID.test(x)) && (l.length === 2 || !l.some((x) => HAB.test(x))) ? l : null; }      // con un habitante se platica de uno en uno
  puedeAbrir(s, l) { if (l.some((x) => HAB.test(x))) return true; const c = new Set(this.delCorro(s.corro).map(([, o]) => o.id)); return l.every((x) => c.has(x)); }                // sólo se estrena sala con quienes están ahora mismo platicando con uno
  /** abre { con }: la sala de ese grupo exacto. Si falta la llave de alguien, dice de quiénes para que el aparato la haga (sella). */
  abre(ws, s, m) {
    const l = this.conjunto(s, m.con); if (!l) return "faltan-datos"; const f = this.fila("SELECT id FROM salas WHERE conjunto = ?", l.join(","));
    if (!f) return this.puedeAbrir(s, l) ? { sala: null, epoca: 0, aparatos: this.aparatos(l) } : "sin-permiso";
    const x = this.deSala(f.id); return { sala: x.id, epoca: x.epoca, llaves: this.misLlaves(s, x.id, [x.epoca]), aparatos: x.aparatos, completa: x.completa };
  }
  /** Los sobres de esas épocas que le tocan: el de quien hizo la llave y los que otros le hayan devuelto. `prueba` es la huella de la llave buena: el aparato la compara. */
  misLlaves(s, sala, epocas) {
    const l = [...new Set(epocas)].filter(Number.isInteger).slice(0, 60), q = l.map(() => "?").join(); if (!l.length) return [];
    return [...this.filas(`SELECT epoca, kid, sobre, prueba FROM llaves WHERE sala = ? AND persona = ? AND epoca IN (${q})`, sala, s.id, ...l),
      ...this.filas(`SELECT d.epoca, d.kid, d.sobre, (SELECT prueba FROM llaves l WHERE l.sala = d.sala AND l.epoca = d.epoca LIMIT 1) AS prueba FROM devueltas d WHERE d.sala = ? AND d.persona = ? AND d.epoca IN (${q}) LIMIT 3000`, sala, s.id, ...l)];
  }
  llaves(ws, s, m) { const x = this.deSala(m.sala); return x?.de.has(s.id) ? { llaves: this.misLlaves(s, x.id, Array.isArray(m.epocas) ? m.epocas : [x.epoca]), epoca: x.epoca, con: x.con, ...(m.gente ? { gente: this.tarjetas(x.con) } : {}) } : "no-existe"; }
  /** sella { con, epoca, sobres: [{ p, k, s }], prueba, rota? }: estrena la sala o le pone llave nueva. Si dos lo hacen a la vez, gana el primero y el otro usa ésa.
   *  rota: la llave de ahora no le abre a quien lo pide (alguien la hizo mal, o a propósito): se cambia, unas cuantas veces al día. */
  sella(ws, s, m) {
    const l = this.conjunto(s, m.con); if (!l || !Array.isArray(m.sobres) || !/^[0-9a-f]{32}$/.test(m.prueba || "")) return "faltan-datos"; const todo = l.join(","), t = Date.now();
    let f = this.fila("SELECT id, epoca FROM salas WHERE conjunto = ?", todo); if (!f && !this.puedeAbrir(s, l)) return "sin-permiso";
    if (f && f.epoca !== m.epoca - 1) return this.abre(ws, s, m); if (f && this.deSala(f.id).completa && !(m.rota === true && this.cabeHoy(`rota:${s.id}:${f.id}`, TOPES.rotasDia))) return this.abre(ws, s, m); if (!f && m.epoca !== 1) return "epoca";
    const sobres = new Map(m.sobres.slice(0, 400).filter((x) => B64.test(x?.s || "") && x.s.length < 700).map((x) => [x.p + x.k, x])), faltan = this.aparatos(l).filter((a) => !sobres.has(a.p + a.k)); if (faltan.length) { if (f) this.sala.delete(f.id); return "cambio"; }
    if (!f && !this.cabeHoy("sala:" + s.id, TOPES.salasDia)) return "muy-seguido";
    const id = f?.id || azar(9);
    this.ctx.storage.transactionSync(() => {
      if (f) this.sql.exec("UPDATE salas SET epoca = ? WHERE id = ?", m.epoca, id); else { this.sql.exec("INSERT INTO salas (id, conjunto, epoca, creada) VALUES (?, ?, 1, ?)", id, todo, t); for (const p of l) this.sql.exec("INSERT INTO miembros (persona, sala) VALUES (?, ?)", p, id); }
      for (const a of this.aparatos(l)) this.sql.exec("INSERT INTO llaves (sala, epoca, persona, kid, sobre, prueba) VALUES (?, ?, ?, ?, ?, ?)", id, m.epoca, a.p, a.k, sobres.get(a.p + a.k).s, m.prueba);
    });
    this.sala.delete(id); this.aPersonas(l, { t: "sala", sala: id, epoca: m.epoca, con: l, gente: this.tarjetas(l) }, ws, s); return this.abre(ws, s, m);
  }
  /** Estrenó aparato y no puede abrir lo de antes: se lo pide a los de la sala (y a sus otros aparatos). */
  pidellave(ws, s, m) { const x = this.deSala(m.sala); if (!x?.de.has(s.id)) return "no-existe"; const a = this.fila("SELECT publica FROM llaveros WHERE persona = ? AND kid = ?", s.id, s.kid); this.aPersonas(x.con, { t: "pidellave", sala: x.id, de: { id: s.id, nombre: s.nombre, avatar: s.avatar }, kid: s.kid, publica: a.publica }, ws, s); return {}; }
  /** devuelve { sala, a, kid, sobres: [{ epoca, s }] }: alguien que sí la tiene se la regresa, con su permiso. */
  devuelve(ws, s, m) {
    const x = this.deSala(m.sala); if (!x?.de.has(s.id) || !x.de.has(m.a) || !KID.test(m.kid) || !Array.isArray(m.sobres) || !this.fila("SELECT 1 FROM llaveros WHERE persona = ? AND kid = ?", m.a, m.kid)) return "no-existe";
    for (const e of m.sobres.slice(0, 60)) if (Number.isInteger(e?.epoca) && e.epoca > 0 && e.epoca <= x.epoca && B64.test(e.s || "") && e.s.length < 700) this.sql.exec("INSERT OR REPLACE INTO devueltas (sala, epoca, persona, kid, de, sobre) VALUES (?, ?, ?, ?, ?, ?)", x.id, e.epoca, m.a, m.kid, s.id, e.s);      // en su propio lugar: el de uno nunca tapa al de otro
    this.aPersonas([m.a], { t: "devuelta", sala: x.id }, null, s); return {};
  }

  // ── Los mensajes ────────────────────────────────────────────────────────────────────────────────────────────
  /** di { sala, epoca, cid, dato, adjuntos, como?, mudo? }: como: lo dijo el habitante con el que se platica · mudo: es una reacción, no cuenta como sin leer · `cid` lo pone el aparato; si se cae la red y lo manda dos veces, queda uno. */
  di(ws, s, m, r) {
    const x = this.deSala(m.sala); if (!x?.de.has(s.id)) return "no-existe"; const t = Date.now();
    if (!/^[\w-]{8,24}$/.test(m.cid || "") || !B64.test(m.dato || "")) return "faltan-datos"; if (m.dato.length > TOPES.dato) return "muy-largo";
    const de = m.como && HAB.test(m.como) && x.de.has(m.como) ? m.como : s.id; if (m.como && de !== m.como) return "faltan-datos";
    const ya = this.fila("SELECT id, creado FROM mensajes WHERE sala = ? AND de = ? AND cid = ?", x.id, de, m.cid); if (ya) return ya;
    r.m = r.m.filter((c) => t - c < 10000); if (r.m.length >= 15) return "muy-seguido"; r.m.push(t);
    if (x.epoca !== m.epoca || !x.completa) return "epoca";
    if (this.bloqueadoCon(s, x)) return "bloqueado"; if (!x.con.some((y) => HAB.test(y)) && x.aparatos.every((a) => a.p === s.id)) return "se-fue";      // ya no queda nadie más: borraron su cuenta
    const adj = (Array.isArray(m.adjuntos) ? m.adjuntos : []).slice(0, 12); for (const a of adj) if (!this.fila("SELECT 1 FROM adjuntos WHERE id = ? AND sala = ? AND de = ? AND mensaje IS NULL", String(a), x.id, s.id)) return "adjunto";
    let id; this.ctx.storage.transactionSync(() => {
      id = this.fila("INSERT INTO mensajes (sala, de, epoca, cid, dato, creado, mudo) VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id", x.id, de, x.epoca, m.cid, m.dato, t, m.mudo ? 1 : null).id;
      this.sql.exec("UPDATE salas SET ultimo = ? WHERE id = ?", id, x.id); this.sql.exec("UPDATE miembros SET leido = ? WHERE sala = ? AND persona = ?", id, x.id, s.id);
      for (const a of adj) this.sql.exec("UPDATE adjuntos SET mensaje = ? WHERE id = ?", id, a);
    });
    this.aPersonas(x.con, { t: "msg", id, sala: x.id, de, epoca: x.epoca, cid: m.cid, dato: m.dato, creado: t, mudo: m.mudo ? 1 : null }, ws); return { id, creado: t };
  }
  /** ¿Alguien de esa sala y él están bloqueados? Entonces ahí ya no escribe: donde están los dos, no se hablan. */
  bloqueadoCon(s, x) { x.raices ||= new Set(this.raices(x.con)); if (s.bloqueados.some((b) => x.raices.has(b))) return true; const l = this.suyas(s.raiz); return this.filas(`SELECT quien FROM bloqueos WHERE a IN (${this.de(l)})`, ...l).some((b) => x.raices.has(this.raizDe(b.quien))); }
  /** historia { salas, antes?, n }: lo último de una o varias salas, revuelto por orden de llegada. */
  historia(ws, s, m) {
    const n = Math.min(60, Math.max(1, m.cuantos | 0 || 40)), antes = Number.isInteger(m.antes) ? m.antes : Number.MAX_SAFE_INTEGER, l = [];
    for (const id of new Set((Array.isArray(m.salas) ? m.salas : []).slice(0, 40))) { const x = this.deSala(id); if (x?.de.has(s.id)) l.push(...this.filas("SELECT id, sala, de, epoca, cid, dato, creado, borrado, mudo FROM mensajes WHERE sala = ? AND id < ? ORDER BY id DESC LIMIT ?", id, antes, n)); }
    l.sort((a, b) => b.id - a.id); return { lista: l.slice(0, n).reverse(), mas: l.length >= n };
  }
  /** ultimos { salas }: lo último que se dijo en cada una, para la lista de pláticas. */
  ultimos(ws, s, m) { const l = []; for (const id of new Set((Array.isArray(m.salas) ? m.salas : []).slice(0, 60))) { const x = this.deSala(id), f = x?.de.has(s.id) && this.fila("SELECT id, sala, de, epoca, cid, dato, creado, borrado, mudo FROM mensajes WHERE sala = ? AND mudo IS NULL ORDER BY id DESC LIMIT 1", id); if (f) l.push(f); } return { lista: l }; }
  lee(ws, s, m) { const x = this.deSala(m.sala); if (!x?.de.has(s.id) || !Number.isInteger(m.hasta)) return "no-existe"; this.sql.exec("UPDATE miembros SET leido = max(leido, min(?, (SELECT ultimo FROM salas WHERE id = ?))) WHERE sala = ? AND persona = ?", m.hasta, x.id, x.id, s.id); this.aPersonas([s.id], { t: "leido", sala: x.id, hasta: m.hasta }, ws); return {}; }
  /** Sólo el autor (y lo que contestó un habitante, la persona con quien platicó). El contenido y sus adjuntos se van de verdad; queda la marca con la hora. */
  async borra(ws, s, m) {
    const f = Number.isInteger(m.id) && this.fila("SELECT sala, de, borrado FROM mensajes WHERE id = ?", m.id); if (!f || (f.de !== s.id && !(HAB.test(f.de) && this.deSala(f.sala)?.de.has(s.id)))) return "no-existe"; if (f.borrado) return { borrado: f.borrado };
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
  escribe(ws, s, m) { const x = m.sala ? this.deSala(m.sala) : null, con = x?.de.has(s.id) ? x.con : this.delCorro(s.corro).map(([, o]) => o.id); this.aPersonas(con, { t: "escribe", de: s.id, sala: x?.de.has(s.id) ? x.id : null, si: !!m.si }, ws, s); return {}; }

  // ── Fotos y audios: por aparte, con la ficha que se le dio a la conexión ─────────────────────────────────────
  async adjunto(req, url) {
    const ficha = req.headers.get("x-ficha") || "", no = (motivo, status) => Response.json({ mal: motivo }, { status }); let s = null; for (const [, o] of this.gente()) if (ficha && o.ficha === ficha) s = o;
    if (!s) return no("sin-sesion", 401); const x = this.deSala(url.searchParams.get("sala")); if (!x?.de.has(s.id)) return no("no-existe", 404); const baul = this.env.BAUL.getByName(x.id);
    if (req.method === "GET") {
      const id = url.searchParams.get("id") || "", hay = this.fila("SELECT 1 FROM adjuntos WHERE id = ? AND sala = ? AND mensaje > 0", id, x.id), dato = hay && await baul.saca(id);
      return dato ? new Response(dato, { headers: { "content-type": "application/octet-stream", "cache-control": "no-store", "x-content-type-options": "nosniff" } }) : no("no-existe", 404);
    }
    if (req.method !== "POST") return no("no-existe", 405); if (+req.headers.get("content-length") > TOPES.adjunto) return no("muy-grande", 413);
    if (this.bloqueadoCon(s, x)) return no("bloqueado", 403); const dato = await juntaCuerpo(req.body, TOPES.adjunto); if (!dato) return no("muy-grande", 413); const t = Date.now();
    const l = this.suyas(s.raiz), son = this.de(l);
    if (this.fila(`SELECT count(*) AS n FROM adjuntos WHERE de IN (${son}) AND creado > ?`, ...l, t - DIA).n >= TOPES.adjuntosDia) return no("tope-del-dia", 429);
    if ((this.fila(`SELECT sum(bytes) AS n FROM adjuntos WHERE de IN (${son})`, ...l).n || 0) + dato.byteLength > TOPES.porPersona) return no("tu-espacio", 429); if (!this.cabeHoy("bytes:" + s.ip, TOPES.porIpDia, dato.byteLength)) return no("tope-del-dia", 429);
    if (this.fila("SELECT max(rowid) AS n FROM adjuntos").n * TOPES.adjunto > TOPES.baul && (this.fila("SELECT sum(bytes) AS n FROM adjuntos").n || 0) + dato.byteLength > TOPES.baul) return no("lleno", 507);
    const id = azar(12); this.sql.exec("INSERT INTO adjuntos (id, sala, de, bytes, creado) VALUES (?, ?, ?, ?, ?)", id, x.id, s.id, dato.byteLength, t); if (!(await this.ctx.storage.getAlarm())) await this.ctx.storage.setAlarm(t + DIA);
    try { await baul.guarda(id, dato); } catch (err) { this.sql.exec("DELETE FROM adjuntos WHERE id = ?", id); console.error("[baul]", err); return no("lleno", 507); }
    return Response.json({ id });
  }
}
for (const [n, f] of Object.entries(DE_CUENTAS)) Object.defineProperty(Plaza.prototype, n, { value: f });
const PEDIDOS = Object.fromEntries(["hola", "nombre", "cuerpo", "ponte", "respalda", "respaldos", "adopta", "olvida", "pide", "responde", "sal", "bloquea", "abre", "llaves", "sella", "pidellave", "devuelve", "di", "historia", "ultimos", "lee", "borra", "escribe", ...CUENTAS].map((x) => [x, x]));
const CAROS = new Set(["abre", "llaves", "sella", "pidellave", "devuelve", "historia", "ultimos", "bloquea", "respalda", "respaldos", "nombre", "cuerpo", "ponte", "adopta", "olvida", ...CUENTAS]);
/** ¿De veras es una llave pública de las nuestras? Con una inventada, a los demás les tronaría el candado. */
async function llaveBuena(t) { if (!B64.test(t) || t.length !== 88) return false; try { await crypto.subtle.importKey("raw", Uint8Array.from(atob(t), (c) => c.charCodeAt(0)), { name: "ECDH", namedCurve: "P-256" }, false, []); return true; } catch { return false; } }
/** Lee lo que suben y se detiene en cuanto se pasa del tope: lo que digan que mide no cuenta. */
async function juntaCuerpo(cuerpo, tope) { if (!cuerpo) return null; const l = []; let n = 0; for (const r = cuerpo.getReader(); ;) { const { done, value } = await r.read(); if (done) break; n += value.byteLength; if (n > tope) { await r.cancel().catch(() => {}); return null; } l.push(value); } if (!n) return null; const d = new Uint8Array(n); let i = 0; for (const x of l) { d.set(x, i); i += x.byteLength; } return d.buffer; }
/** [x, y, z, giro, velocidad, modo] con números de verdad y dentro de la isla, redondeados. */
function posBuena(p) { if (!Array.isArray(p) || p.length < 6) return null; const q = p.slice(0, 6).map(Number); return q.every(Number.isFinite) && Math.abs(q[0]) < 6000 && Math.abs(q[2]) < 6000 && Math.abs(q[1]) < 2000 ? [q[0], q[1], q[2], q[3], Math.min(12, Math.max(0, q[4])), q[5] | 0].map((v) => Math.round(v * 100) / 100) : null; }

/** /api/plaza (WebSocket) y /api/plaza/adjunto. Sólo desde la página de la isla. */
export function plaza(req, env, url, origenOk) {
  const ws = url.pathname === "/api/plaza"; if (env.PLAZA_ABIERTA !== "1") return Response.json({ mal: "cerrada" }, { status: 503 });
  if (ws ? !origenOk || req.headers.get("upgrade") !== "websocket" : url.pathname !== "/api/plaza/adjunto" || (req.method !== "GET" && !origenOk)) return Response.json({ mal: "no" }, { status: ws ? 426 : 403 });
  return env.PLAZA.getByName("isla").fetch(req);
}
// RLR · fin
