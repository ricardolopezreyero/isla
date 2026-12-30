// RLR · Isla La Encantada — Ricardo López Reyero
// Pases de mentiras para las pruebas: una llave nueva cada vez, que sólo vale para el servidor local al que se le pasa como JWKS_PRUEBA.
const _RLR = 'Ricardo López Reyero', b = x => Buffer.from(x).toString('base64url');
export async function firma() {
  const k = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']), pub = { ...(await crypto.subtle.exportKey('jwk', k.publicKey)), kid: 'prueba' };
  const pase = async sub => { const t = b(JSON.stringify({ alg: 'ES256', kid: 'prueba' })) + '.' + b(JSON.stringify({ iss: 'https://login.capitaltorreon.com', aud: 'localhost', sub, exp: Date.now() / 1000 + 3600 })); return t + '.' + b(await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, k.privateKey, Buffer.from(t))); };
  return { jwks: { keys: [pub] }, pase };
}
