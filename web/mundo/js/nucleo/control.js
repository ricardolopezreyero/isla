// RLR · Isla La Encantada — Ricardo López Reyero
// Los controles de PlayStation, Xbox, Nintendo y casi cualquier otro: caminar, mirar, usar lo que hay enfrente, platicar y moverse por los menús sin soltar el control.
//   creaControl(mundo) → mundo.control = { hay, tipo, nombre, letra('usar'), enseña(), conectaWii(), actualiza(dt) }
//   · Palanca izquierda camina, derecha mira. Escribe en jugador.mando { x, y, corre, sube, baja } y jugador.rumbo / incl; el caminante no sabe de qué control viene.
//   · Si hay algo abierto (la entrada, un mapa, Ajustes, el chat), la cruceta escoge el botón y «usar» lo pica. Los menús son botones de verdad: nada se programa dos veces.
//   · Un control raro (que el navegador no sabe acomodar) se enseña una vez en Ajustes y se guarda en este aparato (nucleo/gustos.js, 'control:…').
// Lo que hace cada botón está en ACCIONES y en ningún otro lado: de ahí salen también los letreros y la lista de Ajustes.
import { gustos } from './gustos.js';
import { conectaWii, puedeWii } from './wii.js';

const _RLR = 'Ricardo López Reyero', MUERTA = 0.16, TOPE = 1.45;
/** acción → [botón normal, qué hace]. En Nintendo los de la cara van volteados (A está a la derecha): de eso se encarga `numero`. */
export const ACCIONES = {
  usar: [0, 'Usar lo que tienes enfrente, o saltar'], atras: [1, 'Regresar, cerrar, levantarte'], habla: [2, 'Mantener para hablar en tu plática'], chat: [3, 'Abrir o minimizar el chat'],
  vista: [4, 'Cambiar de vista'], corre: [5, 'Mantener para correr'], baja: [6, 'Bucear o bajar'], sube: [7, 'Saltar, salir a flote o subir'], mapa: [8, 'Mapa de la isla'], ajustes: [9, 'Ajustes'],
  trota: [10, 'Correr sin mantener'], centra: [11, 'Mirar al frente'], arriba: [12, ''], abajo: [13, ''], izquierda: [14, ''], derecha: [15, ''],
};
const CARA = { usar: 1, atras: 0, habla: 2, chat: 3 };                                                // Nintendo: A a la derecha confirma, B abajo regresa
const LETRAS = {
  playstation: ['✕', '○', '□', '△', 'L1', 'R1', 'L2', 'R2', 'Create', 'Options', 'L3', 'R3'], xbox: ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'Vista', 'Menú', 'LS', 'RS'],
  nintendo: ['B', 'A', 'Y', 'X', 'L', 'R', 'ZL', 'ZR', '−', '+', 'Palanca izq.', 'Palanca der.'], wii: ['A', '1', 'C', 'Casa', '2', 'B', '', 'Z', '−', '+', '', ''],
};
const NOMBRES = { playstation: 'PlayStation', xbox: 'Xbox', nintendo: 'Nintendo', wii: 'Wii', otro: 'Tu control' };
/** Los pasos para enseñar un control desconocido. */
const LECCION = [['camina arriba', 'Empuja la palanca de caminar hacia arriba'], ['camina derecha', 'Ahora la misma, hacia la derecha'], ['mira arriba', 'Empuja la otra palanca hacia arriba'], ['mira derecha', 'La misma, hacia la derecha'],
  ['usar', 'Aprieta el botón que quieras para usar las cosas'], ['atras', 'El botón para regresar'], ['habla', 'El botón para hablar'], ['chat', 'El botón para abrir el chat'], ['corre', 'El botón para correr'], ['sube', 'El botón para saltar'], ['baja', 'El botón para bucear'],
  ['mapa', 'El botón para el mapa'], ['ajustes', 'El botón para Ajustes'], ['arriba', 'La cruceta, hacia arriba'], ['abajo', 'La cruceta, hacia abajo'], ['izquierda', 'La cruceta, a la izquierda'], ['derecha', 'La cruceta, a la derecha']];

export function tipoDe(id, mapping) {
  if (mapping === 'wii') return 'wii'; const s = String(id).toLowerCase();
  return /054c|playstation|dualshock|dualsense|ps[345]|^wireless controller/.test(s) ? 'playstation' : /057e|nintendo|joy-?con|switch|pro controller/.test(s) ? 'nintendo' : /045e|xbox|xinput|x-box/.test(s) ? 'xbox' : 'otro';
}

export function creaControl(mundo) {
  const { jugador } = mundo, mando = jugador.mando, antes = {}, ya = {}, repite = {}; let pad = null, tipo = 'otro', mapa = null, trota = false, wii = null, marcado = null, centro = null, hablando = false, leccion = null, usado = -9, enUso = false, reloj = 0, aviso = null, tAviso = 0;
  const visible = e => { if (!e?.isConnected || e.disabled) return false; const r = e.getBoundingClientRect(); if (!r.width || !r.height) return false; const c = getComputedStyle(e); return c.visibility !== 'hidden' && c.opacity !== '0' && c.pointerEvents !== 'none'; };
  const di = txt => { if (!aviso) { aviso = document.createElement('div'); aviso.className = 'aviso-control'; aviso.setAttribute('role', 'status'); document.body.append(aviso); } aviso.textContent = txt; aviso.classList.add('ve'); tAviso = 3.4; };

  // ── Leer el control, sea cual sea ──
  const numero = a => (tipo === 'nintendo' && a in CARA ? CARA[a] : ACCIONES[a][0]);
  const crudo = q => { if (!q) return 0; if ('b' in q) { const b = pad.buttons[q.b]; return b ? Math.max(b.value, b.pressed ? 1 : 0) : 0; } const v = pad.axes[q.e] ?? 0; return 'v' in q ? (Math.abs(v - q.v) < 0.12 ? 1 : 0) : Math.max(0, (v - (q.r || 0)) * q.s); };
  const valor = a => { if (mapa) return crudo(mapa[a]); const b = pad.buttons[numero(a)]; return b ? Math.max(b.value, b.pressed ? 1 : 0) : 0; };
  const eje = i => { if (!mapa) return pad.axes[i] ?? 0; const q = mapa[i < 2 ? (i ? 'camina arriba' : 'camina derecha') : (i === 3 ? 'mira arriba' : 'mira derecha')]; if (!q || !('e' in q)) return 0; const v = ((pad.axes[q.e] ?? 0) - (q.r || 0)) * q.s; return i % 2 ? -v : v; };
  /** Quita el temblor del centro y suaviza: poquito se mueve poquito. */
  const palanca = (x, y, s) => { const l = Math.hypot(x, y); if (l < MUERTA) { s.x = s.y = 0; return s; } const f = Math.min(1, (l - MUERTA) / (0.94 - MUERTA)) / l; s.x = x * f; s.y = y * f; return s; };
  const pi = { x: 0, y: 0 }, pd = { x: 0, y: 0 };

  function toma(p) {
    pad = p; const t = p ? tipoDe(p.id, p.mapping) : 'otro', guardado = p && gustos.lee('control:' + p.id, null); mapa = guardado; tipo = t; trota = false; for (const a in ACCIONES) antes[a] = true;      // lo que ya venía apretado no cuenta
    if (!p) { suelta(); return; } api.falta = !mapa && p.mapping !== 'standard' && p.mapping !== 'wii'; di(api.falta ? 'Este control no lo conozco. Enséñamelo en Ajustes: es una sola vez.' : tipo === 'otro' ? 'Control listo' : `Control de ${NOMBRES[tipo]} listo`); api.alCambiar?.();
  }
  function suelta() { mando.x = mando.y = 0; mando.corre = mando.sube = mando.baja = false; desmarca(); enUso = false; document.body.classList.remove('con-control'); if (hablando) { hablando = false; mundo.capas.visitantes?.chat?.habla(false, true); } }
  function busca() {
    let mejor = null; if (wii?.connected) mejor = wii; const l = navigator.getGamepads?.() || [];
    for (let i = 0; i < l.length; i++) { const p = l[i]; if (!p?.connected || (!p.buttons.length && !p.axes.length)) continue; if (pad && p.id === pad.id && p.index === pad.index) { mejor = p; break; } mejor ||= p; }
    if (mejor && pad && mejor.id === pad.id && mejor.index === pad.index) pad = mejor; else if (mejor || pad) toma(mejor);
  }

  // ── Los menús ──
  /** Lo que está abierto encima de todo, o null si se está caminando. `suave`: hay menú, pero el mundo sigue caminando (el chat). */
  const ARRIBA = ['.pl-visor:not(.oculto)', '#ui > .mapa:not(.oculto)', '#ui > .ayuda:not(.oculto)', '.obra'], SUAVES = ['.pl-aviso[data-pide]', '.ll-globo.conBotones:not(.oculto)', '.pl-panel:not(.oculto)', '.ch-panel:not(.oculto)'];
  let barraAbierta = false, tMenu = 0, menu = null, suave = false;
  function miraMenu() { menu = null; suave = false; for (const s of ARRIBA) { const e = document.querySelector(s); if (e && visible(e)) { menu = e; return; } } if (barraAbierta) { menu = document.getElementById('ui'); return; } for (const s of SUAVES) { const e = document.querySelector(s); if (e && visible(e)) { menu = e; suave = true; return; } } }
  const PICABLE = 'button, .pl-caja, select, textarea, input:not([type=file]):not([type=hidden])', medio = e => { const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, r }; };
  function marca(e) { if (marcado === e) return; marcado?.classList.remove('con-marca'); marcado = e; if (e) { e.classList.add('con-marca'); e.focus({ preventScroll: true }); e.scrollIntoView({ block: 'nearest', inline: 'nearest' }); centro = medio(e); } }
  function desmarca() { marcado?.classList.remove('con-marca'); marcado?.blur?.(); marcado = null; }
  const opciones = () => [...menu.querySelectorAll(PICABLE)].filter(visible);
  function mueve(dx, dy) {
    if (marcado?.matches('input[type=range]') && dx) { marcado.value = +marcado.value + dx * Math.max(+marcado.step || 1, (marcado.max - marcado.min) / 40); marcado.dispatchEvent(new Event('input', { bubbles: true })); marcado.dispatchEvent(new Event('change', { bubbles: true })); return; }
    const l = opciones(); if (!l.length) return; if (!marcado || !visible(marcado) || !menu.contains(marcado)) { const c = marcado && centro; marca(c ? l.reduce((a, b) => { const p = medio(a), q = medio(b); return Math.hypot(q.x - c.x, q.y - c.y) < Math.hypot(p.x - c.x, p.y - c.y) ? b : a; }) : (barraAbierta && menu.querySelector('.botones button')) || [...menu.querySelectorAll('button.oro')].find(visible) || l.find(e => !e.matches('.cierra')) || l[0]); return; }
    const c = medio(marcado); let mejor = null, nm = 1e9;
    for (const e of l) { if (e === marcado) continue; const q = medio(e), av = (q.x - c.x) * dx + (q.y - c.y) * dy, fuera = dx ? Math.max(0, q.r.top - c.r.bottom, c.r.top - q.r.bottom) : Math.max(0, q.r.left - c.r.right, c.r.left - q.r.right); if (av < 4) continue; const n = av + fuera * 3 + Math.abs(dx ? q.y - c.y : q.x - c.x) * 0.35; if (n < nm) { nm = n; mejor = e; } }
    if (mejor) marca(mejor); else if (dy) { const caja = marcado.closest('.pl-cuerpo, .hoja, .mapa') || menu; caja.scrollBy({ top: dy * 120, behavior: 'smooth' }); }
  }
  function pica() {
    if (!marcado || !visible(marcado) || !menu.contains(marcado)) return mueve(0, 1);
    if (marcado.tagName === 'SELECT') { marcado.selectedIndex = (marcado.selectedIndex + 1) % marcado.options.length; marcado.dispatchEvent(new Event('change', { bubbles: true })); return; }
    if (marcado.isContentEditable) { di(`Mantén ${letra('habla')} y habla: se escribe solo`); return; } marcado.click(); tMenu = 0;
  }
  function regresa() {
    const chat = mundo.capas.visitantes?.chat; if (hablando) { hablando = false; chat?.habla(false, true); return; }
    if (barraAbierta) { barraAbierta = false; desmarca(); return; } if (menu) { if (menu.matches('.ayuda')) return pica(); const x = menu.querySelector('.cierra, .ch-cierra'); if (x) x.click(); else if (menu.matches('.pl-aviso')) menu.querySelector('div button:last-child')?.click(); else if (menu.matches('.pl-panel')) chat?.cierra(); else menu.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', code: 'Escape', bubbles: true })); desmarca(); return; }
    if (mundo.capas.yo?.sentado) mundo.capas.yo.levanta(); else if (jugador.libre) mundo.usa?.vuela();
  }

  // ── Botones ──
  const pulso = {
    usar() { if (menu && !(suave && !marcado)) return pica(); if (jugador.libre) return; if (!mundo.usa?.()) ya.salto = 0.12; }, atras: regresa,
    chat() { const c = mundo.capas.visitantes?.chat; if (!c) return; if (c.abierto) { c.cierra(); desmarca(); } else { c.abre(); tMenu = 0; } }, vista() { mundo.capas.yo?.cambiaVista?.(); },
    mapa() { mundo.usa?.mapa(); tMenu = 0; desmarca(); }, ajustes() { mundo.ajustes?.alterna(); tMenu = 0; desmarca(); }, trota() { trota = !trota; }, centra() { ya.centra = true; },
    habla() { const v = mundo.capas.visitantes; if (!v?.p?.ahora && !v?.chat?.vista) return di('Primero acércate a alguien y platica con esa persona'); hablando = true; v.chat.habla(true); },
  };
  const DIR = { arriba: [0, -1], abajo: [0, 1], izquierda: [-1, 0], derecha: [1, 0] };
  function direccion(a, si, dt) {
    if (!si) { repite[a] = 0; return; } const nuevo = !repite[a]; repite[a] = (repite[a] || 0) + dt; if (!nuevo && repite[a] < 0.42) return; if (!nuevo) repite[a] -= 0.13;
    if (!menu) { if (!nuevo || tipo === 'wii') return; barraAbierta = true; miraMenu(); } mueve(...DIR[a]);
  }
  const letra = a => { const i = tipo === 'nintendo' && a in CARA ? CARA[a] : ACCIONES[a][0]; return mapa && tipo === 'otro' ? ACCIONES[a][1] : (LETRAS[tipo] || LETRAS.xbox)[i] || ''; };

  // ── Enseñar un control ──
  function escucha() {
    const l = leccion; if (l.espera) { let quieto = true; for (let i = 0; i < pad.axes.length; i++) if (Math.abs(pad.axes[i] - l.ejes[i]) > 0.25) quieto = false; for (const b of pad.buttons) if (b.pressed) quieto = false; if (quieto) { l.espera = false; l.di?.(l.paso); } return; }
    const [que] = LECCION[l.paso], esPalanca = que.includes(' '); let q = null;
    if (!esPalanca) for (let i = 0; i < pad.buttons.length; i++) if (pad.buttons[i].pressed) { q = { b: i }; break; }
    if (!q) for (let i = 0; i < pad.axes.length; i++) { const d = pad.axes[i] - l.ejes[i]; if (Math.abs(d) > 0.55) { q = esPalanca || Math.abs(l.ejes[i]) <= 1.01 && Math.abs(Math.abs(pad.axes[i]) - 1) < 0.05 && !DIR[que] ? { e: i, s: Math.sign(d), r: l.ejes[i] } : { e: i, v: pad.axes[i] }; break; } }
    if (q) { l.mapa[que] = q; sigue(); }
  }
  function sigue() { const l = leccion; l.paso++; l.espera = true; if (l.paso < LECCION.length) return; leccion = null; gustos.pon('control:' + pad.id, l.mapa); mapa = l.mapa; api.falta = false; for (const a in ACCIONES) antes[a] = true; di('Listo, ya me lo aprendí'); l.di?.(-1); }

  const api = {
    get hay() { return !!pad; }, get tipo() { return tipo; }, get nombre() { return pad ? NOMBRES[tipo] : ''; }, get id() { return pad?.id || ''; }, get usado() { return !!pad && reloj - usado < 12; }, letra, falta: false, alCambiar: null, puedeWii: puedeWii(), lecciones: LECCION,
    get aprendido() { return !!mapa; }, olvida() { if (pad) { gustos.pon('control:' + pad.id, null); toma(pad); } },
    /** Empieza a aprender: alPaso(número de paso, o −1 al terminar). Devuelve { salta(), deja() }. */
    enseña(alPaso) { if (!pad) return null; const l = leccion = { paso: 0, mapa: {}, ejes: [...pad.axes], espera: true, di: alPaso }; return { salta() { if (leccion === l) sigue(); }, deja() { if (leccion === l) { leccion = null; for (const a in ACCIONES) antes[a] = true; } } }; },
    async conectaWii(pide = true) { const m = await conectaWii(pide, () => { wii = null; busca(); }); if (m) { wii = m; if (pad !== m) toma(m); } return !!m; },
    vibra(ms = 160) { if (gustos.lee('vibra', true)) pad?.vibrationActuator?.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: 0.35, weakMagnitude: 0.6 })?.catch?.(() => {}); },
    actualiza(dt) {
      reloj += dt; if (tAviso > 0 && (tAviso -= dt) <= 0) aviso.classList.remove('ve'); if (!pad && !api.oido) return; busca(); if (!pad) return; if (leccion) { mando.x = mando.y = 0; return escucha(); }
      if ((tMenu -= dt) < 0) { tMenu = 0.15; const era = menu; miraMenu(); if (menu !== era) { if (!menu) desmarca(); else if (!suave && usado > reloj - 60) { marcado = null; mueve(0, 1); } } else if (marcado && !marcado.isConnected && menu) mueve(0, 1); }
      palanca(eje(0), eje(1), pi); palanca(eje(2), eje(3), pd); let algo = pi.x || pi.y || pd.x || pd.y;
      for (const a in ACCIONES) { const v = valor(a) > 0.45; if (v) algo = 1; if (DIR[a]) { if (tipo === 'wii' && (!menu || suave && !marcado)) continue; direccion(a, v, dt); } else if (v && !antes[a]) { antes[a] = v; pulso[a]?.(); } else if (!v && antes[a] && a === 'habla' && hablando) { hablando = false; mundo.capas.visitantes?.chat?.habla(false); } antes[a] = v; }
      if (algo) { if (!enUso) { enUso = true; document.body.classList.add('con-control'); } usado = reloj; }
      // Caminar y mirar (con un menú encima, la palanca izquierda escoge)
      if (tipo === 'wii' && (!menu || suave && !marcado)) { const lx = valor('derecha') - valor('izquierda'), ly = valor('abajo') - valor('arriba'); pd.x = lx * 0.7; if (pad.nunchuk) pd.y = ly * 0.6; else pi.y = ly; }
      const quieto = menu && !suave; if (quieto) { const x = Math.abs(pi.x) > Math.abs(pi.y) ? pi.x : 0, y = x ? 0 : pi.y; direccion('_i', x < -0.6, dt); direccion('_d', x > 0.6, dt); direccion('_a', y < -0.6, dt); direccion('_b', y > 0.6, dt); if (Math.abs(pd.y) > 0.3) (menu.querySelector('.hoja') || menu).scrollBy(0, pd.y * dt * 900); }
      mando.x = quieto ? 0 : pi.x; mando.y = quieto ? 0 : pi.y; if (!mando.x && !mando.y) trota = false; mando.corre = !quieto && (trota || valor('corre') > 0.45); ya.salto = Math.max(0, (ya.salto || 0) - dt); mando.sube = !quieto && (ya.salto > 0 || valor('sube') > 0.45); mando.baja = !quieto && valor('baja') > 0.45;
      if (!quieto && (pd.x || pd.y)) { const v = gustos.lee('giro', 1), k = 2.5 * v * dt, x = pd.x * (0.35 + 0.65 * Math.abs(pd.x)), y = pd.y * (0.35 + 0.65 * Math.abs(pd.y)) * (gustos.lee('voltea', false) ? -1 : 1); if (!jugador.desvia?.(x * k * 420, y * k * 420, false)) { jugador._miro = jugador._reloj; jugador.rumbo += x * k; jugador.incl = Math.max(-TOPE, Math.min(TOPE, jugador.incl - y * k * 0.72)); ya.centra = false; } }
      if (ya.centra) { jugador.incl *= Math.exp(-dt * 9); if (Math.abs(jugador.incl) < 0.01) ya.centra = false; }
    },
  };
  Object.assign(DIR, { _i: DIR.izquierda, _d: DIR.derecha, _a: DIR.arriba, _b: DIR.abajo });
  // El navegador sólo dice que hay control cuando se aprieta algo: hasta entonces no se gasta nada
  addEventListener('gamepadconnected', () => { api.oido = true; }); addEventListener('gamepaddisconnected', () => busca()); if ([...(navigator.getGamepads?.() || [])].some(Boolean)) api.oido = true;
  for (const ev of ['mousemove', 'mousedown', 'touchstart', 'keydown']) addEventListener(ev, e => { if (usado > 0 && e.isTrusted && !(ev === 'mousemove' && Math.abs(e.movementX) + Math.abs(e.movementY) < 4)) { usado = -99; enUso = false; document.body.classList.remove('con-control'); if (marcado) { marcado.classList.remove('con-marca'); marcado = null; } barraAbierta = false; } }, { capture: true, passive: true });
  if (api.puedeWii) api.conectaWii(false).catch(() => {}); addEventListener('blur', () => { if (pad) { mando.x = mando.y = 0; mando.corre = mando.sube = mando.baja = false; } }); return mundo.control = api;
}
