// RLR · Isla La Encantada — Ricardo López Reyero
// Las reglas de la ropa, sin pantalla ni red: qué es cada prenda, qué lugar del cuerpo ocupa, con qué llega cada avatar y qué se puede traer puesto.
// Las usan igual la isla (nucleo/closet.js) y el servidor (src/plaza.js): por eso nadie puede ponerse lo que no es suyo.
//   const r = creaRopero(datos/ropa.json)
//   r.de.get(id) → la prenda { id, n: nombre, s: f|m, c: categoría, k: corte, p: precio, … }      r.ocupa(p) → ['arriba','abajo'] …      r.seVe(p) → false en la ropa interior: se compra y se guarda, no se enseña puesta
//   r.inicio(idDelAvatar, 'f') → { interior: [ids], casual: [...], bano: [...], elegante: [...] }    con lo que llega todo avatar: un conjunto completo de cada una
//   r.pon(puesto, id) → el nuevo `puesto`, ya sin lo que estorba           puesto: { arriba, abajo, pies }   null: lo suyo, con lo que llegó · pies 'nada': descalzo
// Lo puesto viaja como texto: «arriba|abajo|pies» (lee y escribe). Prueba: herramientas/pruebas/ropero.mjs
const _RLR = 'Ricardo López Reyero';
export const LUGARES = ['arriba', 'abajo', 'pies'], CATEGORIAS = ['casual', 'bano', 'elegante', 'interior'];
export const sexoDe = avatar => (String(avatar || '')[0] === 'h' ? 'm' : 'f');
const hash = t => { let h = 2166136261; for (const c of String(t)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h ^ h >>> 13) >>> 0; };
export const escribe = o => { const t = LUGARES.map(l => o?.[l] || '').join('|'); return t === '||' ? '' : t; };
export const lee = t => { const l = String(t || '').split('|'); return Object.fromEntries(LUGARES.map((k, i) => [k, l[i] || null])); };

export function creaRopero(D) {
  const de = new Map(D.prendas.map(p => [p.id, p])), ocupa = p => D.cortes[p.s][p.k].ocupa, seVe = p => !D.cortes[p.s][p.k].sola, es = (c, s, ...lugares) => D.prendas.filter(p => p.c === c && p.s === s && ocupa(p).join() === lugares.join());
  const memo = new Map(), grupo = (c, s, ...l) => { const k = [c, s, ...l].join(); if (!memo.has(k)) memo.set(k, es(c, s, ...l)); return memo.get(k); };
  const r = {
    de, ocupa, seVe,
    /** Un conjunto completo de cada categoría, siempre el mismo para el mismo avatar. */
    inicio(id, s) {
      const uno = (c, ...l) => { const g = grupo(c, s, ...l); return g.length ? g[hash(`${id}|${c}|${l}`) % g.length].id : null; }, trae = (...l) => l.filter(Boolean);
      return {
        interior: s === 'f' ? trae(uno('interior', 'arriba', 'abajo')) : trae(uno('interior', 'arriba'), uno('interior', 'abajo')),
        casual: trae(uno('casual', 'arriba'), uno('casual', 'abajo'), uno('casual', 'pies')),
        bano: s === 'f' ? trae(uno('bano', 'arriba', 'abajo')) : trae(uno('bano', 'arriba'), uno('bano', 'abajo')),
        elegante: trae(uno('elegante', 'arriba', 'abajo'), uno('elegante', 'pies')),
      };
    },
    esDeInicio(id, avatar, s) { const i = r.inicio(avatar, s); return CATEGORIAS.some(c => i[c].includes(id)); },
    /** Ponerse una prenda: quita lo que estorba. El traje de baño deja descalzo. */
    pon(puesto, id) {
      const p = de.get(id), n = { ...lee(''), ...puesto }; if (!p || !seVe(p)) return n; const l = ocupa(p);
      for (const k of LUGARES) { const q = de.get(n[k]); if (q && ocupa(q).some(x => l.includes(x))) n[k] = null; }
      n[l[0]] = id; if (p.c === 'bano' && !n.pies) n.pies = 'nada'; else if (p.c !== 'bano' && n.pies === 'nada' && !l.includes('pies')) n.pies = null; return n;
    },
    conjunto(ids, puesto = null) { return ids.reduce((n, id) => r.pon(n, id), puesto || lee('')); },
    /** ¿Ese texto es algo que de verdad se puede traer puesto en ese cuerpo? Lo devuelve limpio, o null. */
    bueno(t, s) {
      if (typeof t !== 'string' || t.length > 140) return null; if (!t) return ''; const o = lee(t);
      for (const l of LUGARES) { if (!o[l] || (l === 'pies' && o[l] === 'nada')) continue; const p = de.get(o[l]); if (!p || p.s !== s || !seVe(p) || ocupa(p)[0] !== l) return null; for (const x of ocupa(p)) if (x !== l && o[x]) return null; }
      return escribe(o);
    },
    ids: t => { const o = lee(t); return LUGARES.map(l => o[l]).filter(x => x && x !== 'nada'); },
  };
  return r;
}
// RLR · fin
