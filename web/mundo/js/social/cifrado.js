// RLR · Isla La Encantada — Ricardo López Reyero
// El candado del chat. Todo se cierra y se abre aquí, en el aparato de cada quien; al servidor sólo llega lo ya cerrado.
//   · Cada aparato tiene un par de llaves (ECDH P-256): la pública se reparte, la privada no sale de aquí más que sellada con el código de
//     recuperación, que sólo tiene su dueño (sella / abreSello).
//   · Cada sala tiene su llave (AES-256-GCM). A cada persona se le manda en un SOBRE que sólo su llave privada abre (sobre / abreSobre).
//   · Cada mensaje va amarrado a su sala, su autor y su número: si alguien lo moviera de lugar o le cambiara el nombre, no abre.
//   · Cada foto y cada audio lleva su propia llave, que viaja dentro del mensaje.
// Sin nada de pantalla, para poder probarlo con Node: herramientas/pruebas/plaza.mjs
const _RLR = 'Ricardo López Reyero', C = globalThis.crypto, S = C.subtle, CURVA = { name: 'ECDH', namedCurve: 'P-256' };
const letras = new TextEncoder(), lee = new TextDecoder();

export const aTexto = b => { b = new Uint8Array(b); let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s); };
export const deTexto = t => Uint8Array.from(atob(t), c => c.charCodeAt(0));
export const azar = n => aTexto(C.getRandomValues(new Uint8Array(n))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '');
const junta = (...l) => { const r = new Uint8Array(l.reduce((n, x) => n + x.byteLength, 0)); let i = 0; for (const x of l) { r.set(new Uint8Array(x), i); i += x.byteLength; } return r; };
const huella = async (b, n) => [...new Uint8Array(await S.digest('SHA-256', b))].slice(0, n).map(x => x.toString(16).padStart(2, '0')).join('');
export const kidDe = publica => huella(letras.encode(publica), 8);

const aes = (b, usos = ['encrypt', 'decrypt']) => S.importKey('raw', b, 'AES-GCM', false, usos);
async function cierra(llave, claro, amarre) { const iv = C.getRandomValues(new Uint8Array(12)); return junta(iv, await S.encrypt({ name: 'AES-GCM', iv, additionalData: letras.encode(amarre) }, llave, claro)); }
const abre = (llave, dato, amarre) => S.decrypt({ name: 'AES-GCM', iv: dato.subarray(0, 12), additionalData: letras.encode(amarre) }, llave, dato.subarray(12));
async function deriva(secreto, sal, para) { return S.deriveKey({ name: 'HKDF', hash: 'SHA-256', salt: sal, info: letras.encode(para) }, await S.importKey('raw', secreto, 'HKDF', false, ['deriveKey']), { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); }

// ── Las llaves de este aparato ──
/** Un par nuevo: { kid, publica, privada (ya no se puede sacar), cruda (sólo para sellarla ahora mismo) } */
export async function estrena() {
  const p = await S.generateKey(CURVA, true, ['deriveBits']), publica = aTexto(await S.exportKey('raw', p.publicKey)), cruda = new Uint8Array(await S.exportKey('pkcs8', p.privateKey));
  return { kid: await kidDe(publica), publica, privada: await guardable(cruda), cruda };
}
const guardable = cruda => S.importKey('pkcs8', cruda, CURVA, false, ['deriveBits']);

const ABC = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';                       // sin 0, O, 1 ni I: se dicta y se copia a mano sin confundirse
/** Código de recuperación: 5 grupos de 4 (100 bits al azar). */
export const codigoNuevo = () => [...C.getRandomValues(new Uint8Array(20))].map((b, i) => (i && i % 4 === 0 ? '-' : '') + ABC[b % 32]).join('');
const limpio = c => String(c).toUpperCase().replace(/[^2-9A-Z]/g, '');
export const codigoBueno = c => limpio(c).length === 20 && [...limpio(c)].every(x => ABC.includes(x));
export async function sella(cruda, codigo, kid) { const sal = C.getRandomValues(new Uint8Array(16)); return aTexto(junta(sal, await cierra(await deriva(letras.encode(limpio(codigo)), sal, 'isla|respaldo'), cruda, kid))); }
/** Con el código bueno devuelve { privada, cruda (sólo para volver a sellarla con otro código, ahí mismo) }; con otro, truena. */
export async function abreSello(sellado, codigo, kid) { const d = deTexto(sellado), cruda = new Uint8Array(await abre(await deriva(letras.encode(limpio(codigo)), d.subarray(0, 16), 'isla|respaldo'), d.subarray(16), kid)); return { cruda, privada: await guardable(cruda) }; }

// ── Las llaves de las salas ──
export const llaveNueva = () => C.getRandomValues(new Uint8Array(32));
/** La huella de la llave de una sala. Va junto a los sobres: si a alguien le dan otra llave, no coincide y se da cuenta. De la huella no se saca la llave. */
export const pruebaDe = cruda => huella(junta(letras.encode('isla|prueba|'), cruda), 16);
/** `amarre`: para quién, para qué grupo y qué época. */
export async function sobre(cruda, publicaDe, amarre) {
  const mio = await S.generateKey(CURVA, true, ['deriveBits']), suya = await S.importKey('raw', deTexto(publicaDe), CURVA, false, []), mia = new Uint8Array(await S.exportKey('raw', mio.publicKey));
  return aTexto(junta(mia, await cierra(await deriva(await S.deriveBits({ name: 'ECDH', public: suya }, mio.privateKey, 256), mia, 'isla|sobre'), cruda, amarre)));
}
export async function abreSobre(s, privada, amarre) {
  const d = deTexto(s), suya = d.slice(0, 65), llave = await deriva(await S.deriveBits({ name: 'ECDH', public: await S.importKey('raw', suya, CURVA, false, []) }, privada, 256), suya, 'isla|sobre');
  return new Uint8Array(await abre(llave, d.subarray(65), amarre));
}
export const amarreSobre = (con, epoca, persona, kid) => `${con.join(',')}|${epoca}|${persona}|${kid}`;
export const paraUsar = cruda => aes(cruda);

// ── Mensajes, fotos y audios ──
export const amarreMensaje = (con, epoca, de, cid) => `${con.join(',')}|${epoca}|${de}|${cid}`;
export const cifra = async (llave, algo, amarre) => aTexto(await cierra(llave, letras.encode(JSON.stringify(algo)), amarre));
export const descifra = async (llave, dato, amarre) => JSON.parse(lee.decode(await abre(llave, deTexto(dato), amarre)));
export async function cifraPieza(bytes) { const k = llaveNueva(); return { dato: await cierra(await aes(k), bytes, 'pieza'), llave: aTexto(k) }; }
export const descifraPieza = async (dato, llave) => new Uint8Array(await abre(await aes(deTexto(llave)), new Uint8Array(dato), 'pieza'));
