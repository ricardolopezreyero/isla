// RLR · Isla La Encantada — Ricardo López Reyero
// De dónde llega la gente: si viene dentro de otra app (TikTok, Instagram…), la salida a su navegador, y el aviso a TikTok de quien llegó de ahí y aceptó.
// Lo usan la portada (web/index.html), la invitación a guardar tu lugar (interfaz/guarda_lugar.js) y Ajustes → Tu privacidad.
//   enApp() → 'TikTok' | 'Instagram' | … | ''        ahí Google no deja iniciar sesión: se entra como invitado
//   salida(avatar, { sitio, ropa }) → { android, liga }      la isla en su navegador, con la campaña que lo trajo, el avatar que escogió, lo que trae puesto y el punto donde está
//   trae(consulta) → { avatar, sitio, ropa }          lo mismo, del otro lado: la portada lo apunta y lo quita de la dirección
//   deTikTok() · respuesta() → 'si' | 'no' | '' · responde(si) · avisa(...eventos) → promesa que siempre termina, en segundo y medio a lo más
// Lo que promete el aviso de privacidad y aquí se cumple (lo vigila pruebas/de_tiktok.mjs):
//   · De TikTok no se baja nada hasta que quien llegó de ahí palomea la casilla (que lo dice) y toca «Entrar». Quien dijo «No avisarle», en la casilla o en Ajustes, se queda en «no».
//   · De quien llega por su cuenta no se le avisa nada a TikTok.
//   · El píxel vive sólo en la portada: nunca en /mundo/, donde se platica. Y no se prende si la dirección trae un código de invitación.
//   · No se le manda nombre, correo ni clave de cuenta (nunca se llama a identify).
const _RLR = 'Ricardo López Reyero', PIXEL = 'DCRDN3JC77U8HS87VA50', GUARDA = 'isla-tiktok', CAMPANA = 'isla-campana';
const lee = k => { try { return localStorage.getItem(k) || ''; } catch { return ''; } }, pon = (k, v) => { try { v ? localStorage.setItem(k, v) : localStorage.removeItem(k); } catch { /* sin memoria */ } };
const DEJA = /^(utm_(source|medium|campaign|content|term|id)|ttclid)$/, SANO = /^[\w.~-]{1,600}$/;

export function enApp(ua = navigator.userAgent || '') {
  return /TikTok|musical_ly|Bytedance|BytedanceWebview/i.test(ua) ? 'TikTok' : /Instagram/i.test(ua) ? 'Instagram' : /FBAN|FBAV/i.test(ua) ? 'Facebook' : /LinkedInApp/i.test(ua) ? 'LinkedIn' : /Snapchat/i.test(ua) ? 'Snapchat' : /Twitter/i.test(ua) ? 'X' : /; wv\)/.test(ua) ? 'otra app' : '';
}
const q = () => new URLSearchParams(location.search);
/** La campaña con la que llegó, para que no se pierda al cambiar de página ni de navegador. El número de clic de TikTok sólo se guarda si aceptó. */
function campana() { const c = new URLSearchParams(lee(CAMPANA)); for (const [k, v] of q()) if (DEJA.test(k) && SANO.test(v)) c.set(k, v); if (respuesta() !== 'si') c.delete('ttclid'); return c; }
export function apunta() { pon(CAMPANA, campana().toString()); }
export const deTikTok = () => enApp() === 'TikTok' || q().has('ttclid') || /^tiktok$/i.test(q().get('utm_source') || '');
export const respuesta = () => lee(GUARDA);
export function responde(si) { pon(GUARDA, si ? 'si' : 'no'); apunta(); if (!si) { try { window.ttq?.disableCookie?.(); window.ttq?.revokeConsent?.(); } catch { /* ya no estaba */ } } else prende(); }

const LLEVA = ['e', 'n', 'h', 'rumbo', 'hora'], esAvatar = a => /^[vh]\d{1,4}$/.test(a || ''), esRopa = r => /^[a-z0-9_]{0,60}(\|[a-z0-9_]{0,60}){2}$/.test(r || '');
export function trae(consulta) {
  const s = new URLSearchParams(consulta), n = (s.get('sitio') || '').split('_').map(x => x === '' ? NaN : Number(x)), ok = n.length === LLEVA.length && n.every(x => Number.isFinite(x) && Math.abs(x) < 9000);
  return { avatar: esAvatar(s.get('avatar')) ? s.get('avatar') : '', ropa: esRopa(s.get('ropa')) ? s.get('ropa') : '', sitio: ok ? Object.fromEntries(LLEVA.map((k, i) => [k, n[i]])) : null };
}
export function salida(avatar = '', { sitio = '', ropa = '' } = {}) {
  const u = new URL('/', location.origin), c = campana(); for (const [k, v] of c) u.searchParams.set(k, v); if (esAvatar(avatar)) { u.searchParams.set('avatar', avatar); if (esRopa(ropa)) u.searchParams.set('ropa', ropa); }
  try { const s = JSON.parse(sitio); if (!s.m && LLEVA.every(k => Number.isFinite(s[k]))) u.searchParams.set('sitio', LLEVA.map(k => s[k]).join('_')); } catch { /* todavía no camina: entra por el muelle */ }
  return { android: /Android/i.test(navigator.userAgent || ''), liga: u.href, abre: `intent://${u.host}${u.pathname}${u.search}#Intent;scheme=https;end` };
}

let puesto = false, bajo = null; const espera = ms => new Promise(r => setTimeout(r, ms));
const limpia = () => [...q().keys()].every(k => DEJA.test(k)) && !location.hash;
/** Prende el píxel: sólo con permiso, sólo en la portada y sólo con una dirección sin claves de nadie. */
export function prende() {
  if (puesto) return true; if (respuesta() !== 'si' || location.pathname !== '/' || navigator.globalPrivacyControl || !limpia()) return false; puesto = true;
  const t = window.ttq = window.ttq || []; window.TiktokAnalyticsObject = 'ttq'; t.methods = ['page', 'track', 'identify', 'instances', 'debug', 'on', 'off', 'once', 'ready', 'alias', 'group', 'enableCookie', 'disableCookie', 'holdConsent', 'revokeConsent', 'grantConsent'];
  t.setAndDefer = (o, m) => { o[m] = (...a) => { o.push([m, ...a]); }; }; for (const m of t.methods) t.setAndDefer(t, m); const url = 'https://analytics.tiktok.com/i18n/pixel/events.js';
  t._i = { [PIXEL]: Object.assign([], { _u: url }) }; t._t = { [PIXEL]: +new Date() }; t._o = { [PIXEL]: {} }; for (const m of t.methods) t.setAndDefer(t._i[PIXEL], m);
  const s = document.createElement('script'); s.async = true; s.src = `${url}?sdkid=${PIXEL}&lib=ttq`; bajo = new Promise(r => { s.onload = s.onerror = r; }); document.head.append(s); t.page(); return true;
}
/** Le dice a TikTok qué pasó: CustomizeProduct (escogió avatar) · CompleteRegistration (aceptó los términos y entró, con o sin cuenta: es lo que buscan los anuncios) · StartTrial (además, entró como invitado). Cada cosa, una vez por aparato. */
export async function avisa(...eventos) {
  const ya = lee('isla-tt-avisos').split(' ').filter(Boolean), van = eventos.filter(e => !ya.includes(e)); if (!van.length || !prende()) return false; pon('isla-tt-avisos', [...ya, ...van].join(' '));
  for (const e of van) window.ttq.track(e, { contents: [{ content_id: 'isla', content_type: 'product', content_name: 'Isla La Encantada' }] }); await Promise.race([bajo.then(() => espera(350)), espera(1600)]); return true;      // recién aceptado, el píxel apenas viene bajando: hay que dejarlo llegar
}
