// RLR · Isla La Encantada — Ricardo López Reyero
// El control de Wii, que el navegador no reconoce como los demás: se le habla directo por Bluetooth (WebHID; sólo Chrome y Edge en computadora).
// Entrega un «mando» con la misma forma que los de navigator.getGamepads(), para que nucleo/control.js no note la diferencia.
//   puedeWii() · const m = await conectaWii(true)  pide permiso (hace falta un clic) · conectaWii(false) sólo los que ya tienen permiso
//   m = { id, mapping: 'wii', connected, axes: [x, y, 0, 0], buttons: [17], nunchuk, suelta() }
// Con Nunchuk la palanca camina y la cruceta voltea; sin él, la cruceta camina y gira. Los códigos son los del manejador de Linux (hid-wiimote).
const _RLR = 'Ricardo López Reyero', MARCA = 0x057e, MODELOS = [0x0306, 0x0330], filtros = MODELOS.map(productId => ({ vendorId: MARCA, productId }));
// [byte, bit, a qué botón de los normales equivale]: A usar · B correr · − mapa · + ajustes · casa chat · 1 regresar · 2 vista · cruceta
const BOTONES = [[1, 0x08, 0], [1, 0x04, 5], [1, 0x10, 8], [0, 0x10, 9], [1, 0x80, 3], [1, 0x02, 1], [1, 0x01, 4], [0, 0x08, 12], [0, 0x04, 13], [0, 0x01, 14], [0, 0x02, 15]];
export const puedeWii = () => !!navigator.hid;

export async function conectaWii(pide = false, alCaer = () => {}) {
  if (!navigator.hid) return null; const suyo = d => d.vendorId === MARCA && MODELOS.includes(d.productId);
  let d = (await navigator.hid.getDevices()).find(suyo); if (!d && pide) [d] = await navigator.hid.requestDevice({ filters: filtros }); if (!d) return null; if (!d.opened) await d.open();
  const boton = () => ({ pressed: false, value: 0 }), m = { id: 'Nintendo Wii Remote', mapping: 'wii', connected: true, index: 'wii', axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, boton), nunchuk: false };
  const pon = (i, si) => { const b = m.buttons[i]; b.pressed = !!si; b.value = si ? 1 : 0; }, di = (rep, ...x) => d.sendReport(rep, new Uint8Array(x)).catch(() => {}), espera = ms => new Promise(r => setTimeout(r, ms));
  const escribe = (dir, v) => { const x = new Uint8Array(21); x[0] = 0x04; x[1] = dir >> 16; x[2] = dir >> 8; x[3] = dir; x[4] = 1; x[5] = v; return d.sendReport(0x16, x).catch(() => {}); };
  /** Que mande los botones siempre, y con el Nunchuk si lo trae. */
  async function modo(con) { m.nunchuk = con; if (con) { await escribe(0xa400f0, 0x55); await espera(20); await escribe(0xa400fb, 0x00); await espera(20); } else { m.axes[0] = m.axes[1] = 0; pon(2, 0); pon(7, 0); } await di(0x12, 0x04, con ? 0x32 : 0x30); }
  const oye = ({ reportId: r, data: v }) => {
    if (r === 0x20) { modo(!!(v.getUint8(2) & 0x02)); return; }                   // se conectó o se quitó algo abajo
    if (r < 0x30 || r > 0x37) return; const b0 = v.getUint8(0), b1 = v.getUint8(1); for (const [byte, bit, i] of BOTONES) pon(i, (byte ? b1 : b0) & bit);
    if (r === 0x32 && v.byteLength >= 8) { const eje = q => { const x = (q - 128) / 96; return Math.abs(x) < 0.12 ? 0 : Math.max(-1, Math.min(1, x)); }, f = v.getUint8(7); m.axes[0] = eje(v.getUint8(2)); m.axes[1] = -eje(v.getUint8(3)); pon(2, !(f & 2)); pon(7, !(f & 1)); }      // C habla · Z salta
  };
  const cae = e => { if (e.device !== d) return; m.connected = false; m.suelta(); alCaer(m); };
  m.suelta = () => { d.removeEventListener('inputreport', oye); navigator.hid.removeEventListener('disconnect', cae); m.connected = false; };
  d.addEventListener('inputreport', oye); navigator.hid.addEventListener('disconnect', cae); await di(0x11, 0x10); await di(0x15, 0x00); return m;      // la primera lucecita, y ¿qué traes conectado?
}
