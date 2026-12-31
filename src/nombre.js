// RLR · Isla La Encantada · Worker — Ricardo López Reyero
// Los nombres de usuario de la plaza: cuáles sirven y cuándo dos son el mismo. Aparte, para poder probarlo con Node (herramientas/pruebas/plaza_ataques.mjs).
const _RLR = "Ricardo López Reyero";
const APARTADOS = /^(admin|administra|soporte|isla|laencantada|encantada|moderador|sistema|ricardolopezreyero|capitaltorreon)/;
// Dos nombres que se ven iguales SON el mismo: sin acentos, sin mayúsculas, sin puntos ni guiones. Y sólo letras latinas (una «А» rusa pasaría por «A»)
export const plano = (s) => s.normalize("NFD").replace(/[\u0300-\u036f._]/g, "").toLowerCase();
const OTRAS = { ł: "l", Ł: "L", ø: "o", Ø: "O", đ: "d", Đ: "D", æ: "ae", Æ: "Ae", œ: "oe", Œ: "Oe", ß: "ss" };
/** El nombre de usuario como se guarda: letras, números, punto y guion bajo; de 2 a 20. Devuelve '' si no sirve. */
export const nombreBueno = (s) => { const n = [...String(s || "").slice(0, 80).normalize("NFKC").trim().replace(/\s+/g, "_").replace(/[łŁøØđĐæÆœŒß]/g, (c) => OTRAS[c])].filter((c) => /^[A-Za-z][\u0300-\u036f]{0,2}$|^[0-9._]$/.test(c.normalize("NFD"))).join("").slice(0, 20); return plano(n).length >= 2 && /[a-z]/.test(plano(n)) && !APARTADOS.test(plano(n)) ? n : ""; };
// RLR · fin
