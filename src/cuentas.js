// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// Las cuentas de la isla: lo que cada quien contrata y el libro de Ricardo. Vive dentro de la plaza (plaza.js), que ya sabe quién es quién.
//   · El precio lo pone SIEMPRE esta lista (data/precios.json → herramientas/precios.mjs). Lo que manda la página sólo sirve para avisarle a la persona si cambió mientras decidía.
//   · compras   un renglón por cosa contratada, a nombre de la cuenta (la raíz: la ven todos sus avatares). Se borra con «Borrar todo lo mío».
//   · libro     cuántas se vendieron de cada cosa por día y por cuánto. Sin nombres: por eso se conserva aunque alguien se vaya, y las cuentas siempre cuadran.
// Pedidos:  contrata { cid, articulo, visto, por, cuando? } · cuentas { antes?, cat? } · ocupados {} · desocupa { folio }       Todo en pesos enteros, con IVA.
// Mientras `cobro` sea false y el descuento 100, nadie paga y no existe ningún lugar donde escribir una tarjeta. El día que se cobre, el pago se confirma en `contrata`, antes de apuntar.
// Prueba: herramientas/pruebas/cuentas.mjs
import PRECIOS from "../web/mundo/datos/precios.json";

const _RLR = "Ricardo López Reyero", HORA = 3600e3, DIA = 24 * HORA, AQUI = -6 * HORA;      // Torreón: seis horas menos, todo el año
const DE = new Map(PRECIOS.articulos.map((a) => [a.id, a])), POR = PRECIOS.descuento.por, HOJA = 60;
const TOPE = { dia: 300, porIpDia: 4000, lugares: 2, viejo: 7 * DIA };                       // compras por cuenta y por red al día · cuántos hospedajes y cuántos yates a la vez · lo que puede esperar una compra hecha sin conexión
export const CUENTAS = ["contrata", "cuentas", "ocupados", "desocupa"];
export const TABLAS = [
  "compras (folio TEXT PRIMARY KEY, persona TEXT NOT NULL, cid TEXT NOT NULL, articulo TEXT NOT NULL, cat TEXT NOT NULL, nombre TEXT NOT NULL, lista INTEGER NOT NULL, descuento INTEGER NOT NULL, pagado INTEGER NOT NULL, cuando INTEGER NOT NULL, hasta INTEGER, UNIQUE (persona, cid))",
  "libro (dia TEXT NOT NULL, articulo TEXT NOT NULL, cat TEXT NOT NULL, n INTEGER NOT NULL, lista INTEGER NOT NULL, descuento INTEGER NOT NULL, pagado INTEGER NOT NULL, PRIMARY KEY (dia, articulo)) WITHOUT ROWID",
];
export const INDICES = ["compras_persona ON compras (persona, cuando)", "compras_hasta ON compras (articulo, hasta) WHERE hasta IS NOT NULL"];
const ABC = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
/** ISLA-7K3M-9QWE: se puede dictar por teléfono, y no dice cuántas ventas van. */
const folio = () => { const l = [...crypto.getRandomValues(new Uint8Array(8))].map((n) => ABC[n % ABC.length]).join(""); return `ISLA-${l.slice(0, 4)}-${l.slice(4)}`; };
export const diaDe = (t) => new Date(t + AQUI).toISOString().slice(0, 10);

/** Suma al libro. `cat` «gente» lleva la cuenta de quién llega: «nuevas» (primera vez) y «visitas» (personas distintas ese día). */
export function apunta(plaza, t, articulo, cat, lista = 0, descuento = 0, pagado = 0) {
  plaza.sql.exec("INSERT INTO libro (dia, articulo, cat, n, lista, descuento, pagado) VALUES (?1, ?2, ?3, 1, ?4, ?5, ?6) ON CONFLICT (dia, articulo) DO UPDATE SET n = n + 1, lista = lista + ?4, descuento = descuento + ?5, pagado = pagado + ?6", diaDe(t), articulo, cat, lista, descuento, pagado);
}
const suelta = (c) => ({ folio: c.folio, cid: c.cid, articulo: c.articulo, cat: c.cat, nombre: c.nombre, lista: c.lista, descuento: c.descuento, pagado: c.pagado, cuando: c.cuando, hasta: c.hasta });

/** Lo que la plaza aprende a hacer. `this` es la plaza; `s`, quien lo pide. */
export const DE_CUENTAS = {
  async contrata(ws, s, m) {
    const ahora = Date.now(), a = DE.get(m.articulo); if (!a || a.pronto) return "no-existe"; if (!/^[\w-]{12,40}$/.test(m.cid || "")) return "faltan-datos";
    const ya = this.fila("SELECT * FROM compras WHERE persona = ? AND cid = ?", s.raiz, m.cid); if (ya) return { compra: suelta(ya) };                                     // se cayó la red y lo repitió: es la misma
    if (m.visto !== a.mxn || m.por !== POR) return "precio"; const descuento = Math.round((a.mxn * POR) / 100), pagado = a.mxn - descuento; if (pagado > 0) return "sin-cobro";      // aquí va el pago, el día que haya
    if (a.cat === "ropa" && this.fila("SELECT 1 FROM compras WHERE persona = ? AND articulo = ?", s.raiz, a.id)) return "ya-es-tuya";                                        // una prenda se compra una vez y es para siempre
    const suyo = a.unico && this.fila("SELECT * FROM compras WHERE persona = ? AND articulo = ? LIMIT 1", s.raiz, a.id); if (suyo) return { compra: suelta(suyo) };                 // un avatar se compra una vez: si ya lo tiene, es el mismo recibo y no se vuelve a apuntar
    const dura = a.horas && (a.cupo || 0) > 0 ? a.horas * HORA : 0;
    if (dura) {
      if (this.fila("SELECT 1 FROM compras WHERE persona = ? AND articulo = ? AND hasta > ?", s.raiz, a.id, ahora)) return "ya-es-tuyo";
      if (this.fila("SELECT count(*) AS n FROM compras WHERE articulo = ? AND hasta > ?", a.id, ahora).n >= a.cupo) return "ocupado";
      if (this.fila("SELECT count(*) AS n FROM compras WHERE persona = ? AND cat = ? AND hasta > ?", s.raiz, a.cat, ahora).n >= TOPE.lugares) return "muchos-lugares";
    }
    if (!this.cabeHoy("compra:" + s.raiz, TOPE.dia) || !this.cabeHoy("compraip:" + s.ip, TOPE.porIpDia)) return "muchas-compras";
    const cuando = !dura && Number.isInteger(m.cuando) && m.cuando < ahora && m.cuando > ahora - TOPE.viejo ? m.cuando : ahora, c = { folio: folio(), cid: m.cid, articulo: a.id, cat: a.cat, nombre: a.nombre, lista: a.mxn, descuento, pagado, cuando, hasta: dura ? ahora + dura : null };
    while (this.fila("SELECT 1 AS n FROM compras WHERE persona = ? AND cuando = ?", s.raiz, c.cuando)) c.cuando++;      // dos en la misma milésima: la segunda va después, para que al abrir el historial por partes no se pierda ninguna
    this.ctx.storage.transactionSync(() => {
      this.sql.exec("INSERT INTO compras (folio, persona, cid, articulo, cat, nombre, lista, descuento, pagado, cuando, hasta) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", c.folio, s.raiz, c.cid, c.articulo, c.cat, c.nombre, c.lista, c.descuento, c.pagado, c.cuando, c.hasta);
      apunta(this, ahora, a.id, a.cat, a.mxn, descuento, pagado);
    });
    return { compra: c };
  },
  /** Mi historial, de lo más nuevo a lo más viejo, y cuánto suma cada categoría. */
  async cuentas(ws, s, m) {
    const cat = PRECIOS.categorias.some((c) => c[0] === m.cat) ? m.cat : null, antes = Number.isInteger(m.antes) ? m.antes : Number.MAX_SAFE_INTEGER, l = this.filas(`SELECT * FROM compras WHERE persona = ? AND cuando < ? ${cat ? "AND cat = ?" : ""} ORDER BY cuando DESC, folio LIMIT ${HOJA + 1}`, s.raiz, antes, ...(cat ? [cat] : []));
    return { lista: l.slice(0, HOJA).map(suelta), mas: l.length > HOJA, sumas: this.filas("SELECT cat, count(*) AS n, sum(lista) AS lista, sum(descuento) AS descuento, sum(pagado) AS pagado FROM compras WHERE persona = ? GROUP BY cat", s.raiz), ...(await this.ocupados(ws, s)) };
  },
  /** Qué villas, habitaciones y yates están tomados ahorita, hasta qué hora, y cuáles son míos. De quién son los demás, no se dice. */
  async ocupados(ws, s) {
    const t = Date.now(); return { hora: t, tomados: this.filas("SELECT articulo AS a, count(*) AS n, min(hasta) AS hasta, max(CASE WHEN persona = ? THEN hasta END) AS mio FROM compras WHERE hasta > ? GROUP BY articulo", s.raiz, t) };
  },
  /** Ya no lo quiere: se desocupa para alguien más. El renglón se queda en su historial. */
  async desocupa(ws, s, m) {
    const c = this.fila("SELECT * FROM compras WHERE folio = ? AND persona = ? AND hasta > ?", String(m.folio || ""), s.raiz, Date.now()); if (!c) return "no-existe"; c.hasta = Date.now(); this.sql.exec("UPDATE compras SET hasta = ? WHERE folio = ?", c.hasta, c.folio); return { compra: suelta(c) };
  },
  /** El libro, para /proyecciones (index.js): los renglones de los últimos días y lo que va de siempre. No lleva nombres ni números de nadie. */
  async libroDe(dias = 30) {
    const desde = diaDe(Date.now() - (Math.min(400, Math.max(1, dias | 0)) - 1) * DIA);
    return { hoy: diaDe(Date.now()), desde, usd: PRECIOS.usd, descuento: PRECIOS.descuento, cobro: PRECIOS.cobro, categorias: PRECIOS.categorias, renglones: this.filas("SELECT * FROM libro WHERE dia >= ? ORDER BY dia", desde).map((r) => ({ ...r, nombre: DE.get(r.articulo)?.nombre || r.articulo })),
      siempre: this.filas("SELECT cat, sum(n) AS n, sum(lista) AS lista, sum(descuento) AS descuento, sum(pagado) AS pagado FROM libro GROUP BY cat"), ahora: { dentro: new Set([...this.gente()].map(([, o]) => o.raiz)).size, tomados: this.fila("SELECT count(*) AS n FROM compras WHERE hasta > ?", Date.now()).n } };
  },
};
// RLR · fin
