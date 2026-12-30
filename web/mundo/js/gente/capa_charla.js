// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de charla: platicar con los habitantes de la isla, por escrito o de viva voz.
//  · Al acercarse a alguien aparece su nombre y «Hablar con …» (tecla E, clic o toque).
//  · El chat muestra la plática; se contesta escribiendo o dictando (el dictado se transcribe y se envía solo).
//  · Qué dice cada quien lo decide el algoritmo de naturalidad (naturalidad.js). Si el Worker tiene cerebro
//    (/api/charla), la frase la redacta el modelo de lenguaje con el guion de esa persona; si no, sale del propio
//    algoritmo, al instante y sin costo. Las frases de la cuenta son siempre las mismas, palabra por palabra.
//  · Si se acepta una invitación a la mesa, «Ir juntos» los sienta frente a frente; al final llega la cuenta.
//  · Si es a caminar, se van platicando por las calles (compania.js): «Espérame», «Vamos en carrito», «Quédate aquí».
//    Se puede invitar («¿me acompañas al otro lado de la isla?»), te pueden decir que no, y también te invitan a ti.
//  · La voz es la de ElevenLabs si el sitio la tiene, y si no la del navegador (voz.js).
// Para probar sin teclado: mundo.capas.charla.abre(idPersona) · .di('hola') · .cierra()
import { gesto } from './molde_gente.js';
import * as N from './naturalidad.js';
import { LUGARES } from '../nucleo/lugares.js';
import { creaVoz } from './voz.js';
import { creaCompania } from './compania.js';
import { haz } from './gestos.js';
import { queHacemos, contesta, pasos, ideas, deParado } from './juntos.js';

const ICONO = {
  mic: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg>',
  voz: '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path class="ondas" d="M15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.8 7.8 0 0 1 0 11"/></svg>',
  envia: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h13M12.5 6l6 6-6 6"/></svg>',
};
const el = (etiqueta, clase, html) => { const x = document.createElement(etiqueta); if (clase) x.className = clase; if (html != null) x.innerHTML = html; return x; };
const pausa = ms => new Promise(r => setTimeout(r, ms));
const pesos = n => '$' + Math.round(n).toLocaleString('es-MX');
const FRASE_FIJA = new Set(['cuenta_mitad', 'cuenta_agradece']);      // las dice tal cual, sin pasar por el modelo
const RADIO = 3.3, LEJOS = 7.5;
const CERQUITA = 420;                 // hasta estos metros se van a pie sin preguntar; más lejos se ofrece el carrito
const SILENCIO = 17;                  // segundos sin hablar, de camino, para que diga algo

export async function monta(mundo) {
  const { THREE, jugador } = mundo, gente = mundo.capas.gente;
  if (!gente || !gente.personas?.length) return { actualiza() {} };
  const tactil = matchMedia('(pointer: coarse)').matches;

  // ── Lo que se recuerda entre visitas (en este navegador): con quién se platicó y cómo se llama el visitante ──
  let memoria = { p: {} };
  try { memoria = { p: {}, ...JSON.parse(localStorage.getItem('isla-charla') || '{}') }; } catch { /* sin memoria */ }
  const guarda = () => { try { localStorage.setItem('isla-charla', JSON.stringify(memoria)); } catch { /* lleno o privado */ } };

  // ── Piezas en pantalla ───────────────────────────────────────────────────────────────────
  const raiz = el('div', 'charla');
  const etiqueta = el('div', 'ch-nombre oculto'), globo = el('div', 'ch-globo oculto'), velo = el('div', 'ch-velo');
  const panel = el('section', 'ch-panel oculto');
  panel.innerHTML = `<header><i class="ch-punto"></i><div class="ch-quien"><b></b><span></span></div>
    <button type="button" class="ch-voz" title="Voz de quien te habla">${ICONO.voz}</button><button type="button" class="ch-cierra" title="Terminar la plática">×</button></header>
    <div class="ch-mensajes"></div><div class="ch-acciones"></div>
    <form class="ch-entrada"><button type="button" class="ch-mic" title="Hablar">${ICONO.mic}</button><input type="text" maxlength="400" autocomplete="off" autocapitalize="sentences" enterkeyhint="send"><button type="submit" class="ch-envia" title="Enviar">${ICONO.envia}</button></form>`;
  raiz.append(etiqueta, globo, panel, velo);
  document.body.append(raiz);
  const $ = s => panel.querySelector(s);
  const lista = $('.ch-mensajes'), acciones = $('.ch-acciones'), entrada = $('input'), bMic = $('.ch-mic'), bVoz = $('.ch-voz');

  let abierta = null;                 // { o, p, e, hist, ocupado, porVoz, cuentaVista, pagada }
  let cerca = null;                   // la persona más próxima con la que se puede hablar
  const compania = creaCompania(mundo), voz = creaVoz(mundo), dia = Math.floor(Date.now() / 864e5);
  const ctx = () => ({ hora: mundo.amb.hora, sitio: sitio(), dia, hayCuevas: !!mundo.capas.cuevas?.cuevas?.length, minutos: Math.round(compania.falta / 1.45 / 60) });
  function sitio() {
    const yo = jugador.mapa; let mejor = null, dm = 140;
    for (const l of LUGARES) { if (l.secreto) continue; let p; try { p = l.punto(); } catch { continue; } const d = Math.hypot(p.e - yo.e, p.n - yo.n); if (d < dm) { dm = d; mejor = l; } }
    return mejor ? mejor.nombre.toLowerCase() : null;
  }

  // ── El dictado del visitante (la voz de ellos está en voz.js) ─────────────────────────────
  const Dictado = window.SpeechRecognition || window.webkitSpeechRecognition;
  let oyendo = null;
  const calla = () => voz.calla();
  function escucha() {
    if (!Dictado || oyendo || !abierta) return;
    calla();
    const r = new Dictado();
    r.lang = /^es/i.test(navigator.language || '') ? navigator.language : 'es-MX';
    r.interimResults = true; r.maxAlternatives = 1;
    r.onresult = ev => {
      let fin = '', va = '';
      for (const res of ev.results) (res.isFinal ? (fin += res[0].transcript) : (va += res[0].transcript));
      entrada.value = (fin + ' ' + va).trim();
      if (fin && !va) { const t = entrada.value; sordo(); entrada.value = ''; turno(t, true); }
    };
    r.onerror = r.onend = () => { if (oyendo === r) { oyendo = null; bMic.classList.remove('on'); entrada.placeholder = pista(); } };
    try { r.start(); oyendo = r; bMic.classList.add('on'); entrada.placeholder = 'Te escucho…'; } catch { oyendo = null; }
  }
  function sordo() { const r = oyendo; oyendo = null; bMic.classList.remove('on'); try { r?.stop(); } catch { /* ya paró */ } }
  if (!Dictado) bMic.classList.add('oculto');
  bMic.onclick = () => (oyendo ? sordo() : escucha());
  const pintaVoz = () => { bVoz.classList.toggle('on', voz.activa); bVoz.classList.toggle('oculto', !voz.hay); };
  bVoz.onclick = () => { voz.cambia(); voz.despierta(); pintaVoz(); };
  pintaVoz();

  // ── El cerebro remoto (opcional) ─────────────────────────────────────────────────────────
  let remoto = mundo.q.get('cerebro') === 'local' ? false : null;      // null = aún no se sabe si hay
  async function pideRemoto(c, d, alAvance) {
    if (remoto === false) return null;
    const corta = new AbortController(), tope = setTimeout(() => corta.abort(), remoto ? 12000 : 5000);
    try {
      const e = c.e;
      const r = await fetch('/api/charla', {
        method: 'POST', headers: { 'content-type': 'application/json' }, signal: corta.signal,
        body: JSON.stringify({ id: c.p.id, acto: d.acto, extra: d.extra, lugar: d.lugar, motivo: d.motivo, hora: mundo.amb.hora, sitio: sitio(),
          estado: { visitante: e.visitante, veces: e.veces, enMesa: e.enMesa, paseando: !!e.paseo, invito: e.invito, seguidas: e.seguidas }, mensajes: c.hist.slice(-14) }),
      });
      if (!r.ok || !r.body) { if (remoto === null || [403, 404, 405, 429, 501, 503].includes(r.status)) remoto = false; return null; }
      remoto = true;
      const lector = r.body.getReader(), dec = new TextDecoder();
      let todo = '';
      for (;;) { const { done, value } = await lector.read(); if (done) break; clearTimeout(tope); todo += dec.decode(value, { stream: true }); alAvance(todo); }
      return todo.trim() || null;
    } catch { if (remoto === null) remoto = false; return null; } finally { clearTimeout(tope); }
  }

  // ── El chat ──────────────────────────────────────────────────────────────────────────────
  const pista = () => (abierta ? `Escríbele a ${abierta.p.nombre}…` : '');
  function pinta(de, texto, escribiendo) {
    const b = el('div', `ch-m ch-${de}${escribiendo ? ' escribe' : ''}`);
    b.textContent = texto;
    if (escribiendo) b.innerHTML = '<i></i><i></i><i></i>';
    lista.append(b); lista.scrollTop = lista.scrollHeight;
    return b;
  }
  function boton(texto, alTocar, clase = '') { const b = el('button', clase); b.type = 'button'; b.textContent = texto; b.onclick = alTocar; acciones.append(b); return b; }

  /** Abre la plática. `invitado`: esa persona acaba de invitar al visitante a ese lugar y le dijeron que sí. */
  function abre(o, invitado = null) {
    if (typeof o === 'number') o = gente.porId.get(o);
    if (!o?.persona || abierta?.o === o) return;
    if (abierta) cierra();
    const p = o.persona, rec = memoria.p[p.id];
    const c = abierta = { o, p, e: N.nuevoEstado(rec ? { veces: rec, nombre: memoria.v } : null), hist: [], ocupado: false };
    o.atento = true; voz.despierta(); quitaPropuesta(); gente.vida.atiende(o);
    panel.querySelector('.ch-punto').style.background = p.avatar?.camisa || '#d9b77a';
    panel.querySelector('.ch-quien b').textContent = `${p.nombre} ${p.apellidos.split(' ')[0]}`;
    panel.querySelector('.ch-quien span').textContent = p.rol === 'equipo' ? `${p.oficio} · equipo de la isla` : `${p.oficio} · ${p.ciudad}`;
    lista.textContent = ''; entrada.value = ''; entrada.placeholder = pista();
    panel.classList.remove('oculto'); globo.classList.add('oculto');
    document.exitPointerLock?.();
    if (!tactil) setTimeout(() => entrada.focus(), 80);
    if (invitado) { c.hist.push({ de: 'h', texto: invitado.texto }); pinta('h', invitado.texto); N.invitaDeEntrada(c.e, p, invitado.lugar); c.e.dijo.push('nombre'); turno('Sí, vamos'); return; }
    // Quien es sociable (o atiende) saluda primero; los demás esperan a que los saluden
    if (p.rol === 'equipo' || (p.sociable ?? 0.6) >= 0.5 || rec) { c.ocupado = true; responde(c, N.decide(c.e, N.lee(''), p, ctx()), N.lee('')).finally(() => libera(c)); }
    else ofrece(c);
  }

  function cierra() {
    const c = abierta; if (!c) return;
    if (compania.paseo?.o === c.o) compania.para();
    abierta = null; c.o.atento = false; clearTimeout(c.boca); gesto(c.o.obj, { habla: false });
    sordo(); calla();
    if (c.e.turnos > 0) { memoria.p[c.p.id] = (memoria.p[c.p.id] || 0) + 1; if (c.e.visitante) memoria.v = c.e.visitante; guarda(); }
    panel.classList.add('oculto'); entrada.blur();
  }

  /** Terminó de contestar: si mientras tanto le dijeron algo más, sigue con eso. */
  function libera(c) {
    c.ocupado = false; const s = c.espera; if (!s) return; c.espera = null;
    if (abierta !== c) return s.ok();
    queueMicrotask(async () => { if (c.ocupado) while (c.ocupado) await pausa(100); if (abierta === c) await turno(s.texto, s.porVoz, true); s.ok(); });
  }

  async function turno(texto, porVoz = false, yaPintado = false) {
    const c = abierta; texto = String(texto || '').trim().slice(0, 400);
    if (!c || !texto) return;
    if (c.ocupado) {                               // está hablando o pensando: se queda apuntado y le contesta en cuanto termine
      pinta('v', texto); voz.despierta(); const antes = c.espera;
      return new Promise(ok => { c.espera = { texto: antes ? antes.texto + ' ' + texto : texto, porVoz, ok: () => { antes?.ok(); ok(); } }; });
    }
    c.ocupado = true; c.porVoz = porVoz; calla(); voz.despierta();
    if (!yaPintado) pinta('v', texto); c.hist.push({ de: 'v', texto });
    const plan = (!c.e.paseo || c.e.paseo.quieto) && c.e.invitacion !== 'propuesta' && !(c.e.cuenta && c.e.cuenta !== 'cerrada') ? queHacemos(texto) : null;      // «¿bailamos?», «chócala»: se hace y ya, sin preguntarle al modelo
    if (plan) { try { await juntos(c, plan); } finally { libera(c); } return; }
    const I = N.lee(texto), d = N.decide(c.e, I, c.p, ctx());
    if (I.pido && c.e.enMesa) c.e.pedido = I.pido;
    if (d.acto === 'aguarda' || d.acto === 'retoma') compania.espera(d.acto === 'aguarda');
    try { await responde(c, d, I); } finally { libera(c); }
    // aceptó ir a caminar (o el visitante aceptó su invitación): se echan a andar sin tocar nada más
    if (abierta === c && c.e.invitacion === 'aceptada' && !N.CITAS[c.e.lugar]?.cuenta) { if (c.e.lugar === 'libre') sigueme(c); else caminar(c, c.e.lugar); }
  }

  /** Algo que hacen los dos en ese momento (juntos.js): contesta, lo hace y propone otra cosa. */
  const porHacer = [];                                       // los gestos que faltan de lo que están haciendo juntos, con su hora
  async function juntos(c, plan) {
    acciones.textContent = ''; c.e.turnos++; c.hechas = (c.hechas || 0) + 1; c.e.presentado = true;
    const b = pinta('h', '', true), texto = contesta(plan, c.p, c.hechas); await pausa(420 + texto.length * 6);
    if (abierta !== c) { b.remove(); return; }
    b.classList.remove('escribe'); b.textContent = texto; lista.scrollTop = lista.scrollHeight; c.hist.push({ de: 'h', texto });
    gente.vida.atiende(c.o); const total = pasos(plan).reduce((s, p) => s + (p.dura || 2.4) + 0.15, 0); let t = 0;
    if (deParado(plan) && c.o.modo === 'sentado') t = gente.movimiento.levanta(c.o, total + 2) ? 1.4 : 0;
    const parado = c.o.modo !== 'recostado' && (c.o.modo !== 'sentado' || t > 0);
    porHacer.length = 0;                                     // si pides otra cosa, lo que faltaba de la anterior ya no va
    for (const p of pasos(plan)) { if (!parado && /baila|estira_pierna/.test(p.n)) p.n = 'aplaude'; porHacer.push({ o: c.o, n: p.n, dura: p.dura, a: reloj + t }); t += (p.dura || 2.4) + 0.15; }
    const cuerpo = c.o.obj; clearTimeout(c.boca); gesto(cuerpo, { habla: true, sonrisa: 0.9 }); c.boca = setTimeout(() => gesto(cuerpo, { habla: false, sonrisa: null }), Math.min(9000, 500 + texto.length * 62));
    c.dicho = reloj; if (voz.activa) voz.locutor(c.p, { alCallar: () => { c.dicho = reloj; if (abierta === c && c.porVoz && !c.e.fin) escucha(); } }).fin(texto.replace(/♪/g, ''));
    ofrece(c);
  }

  async function responde(c, d, I) {
    acciones.textContent = '';
    const b = pinta('h', '', true), t0 = performance.now();
    let locutor = null;
    const habla = () => (locutor ||= voz.locutor(c.p, {
      alHablar: () => { clearTimeout(c.boca); gesto(c.o.obj, { habla: true, sonrisa: null }); c.boca = setTimeout(() => gesto(c.o.obj, { habla: false }), 14000); },
      alCallar: () => { clearTimeout(c.boca); if (voz.activa) gesto(c.o.obj, { habla: false }); c.dicho = reloj; if (abierta === c && c.porVoz && !c.e.fin) escucha(); },
    }));
    let texto = FRASE_FIJA.has(d.acto) || d.acto === 'camino' ? null : await pideRemoto(c, d, parcial => { if (abierta === c) { b.classList.remove('escribe'); b.textContent = parcial; lista.scrollTop = lista.scrollHeight; habla().mas(parcial); } });
    gente.vida.atiende(c.o);
    if (texto) c.e.seguidas = /\?\s*$/.test(texto) ? c.e.seguidas + 1 : 0;
    else { if (locutor) { calla(); locutor = null; } texto = N.local(c.e, d, c.p, I, ctx()); const falta = N.ritmo(texto) - (performance.now() - t0); if (falta > 0) await pausa(falta); }
    if (abierta !== c) { b.remove(); return; }
    b.classList.remove('escribe'); b.textContent = texto; lista.scrollTop = lista.scrollHeight; gente.vida.dice(c.o, texto);
    c.hist.push({ de: 'h', texto });
    // La boca acompaña lo que se oye; con la voz apagada, lo que tardaría en decirlo
    if (!voz.activa) { const cuerpo = c.o.obj; clearTimeout(c.boca); gesto(cuerpo, { habla: true, sonrisa: null }); c.boca = setTimeout(() => gesto(cuerpo, { habla: false }), Math.min(14000, 500 + texto.length * 62)); }
    c.dicho = reloj; habla().fin(texto);
    ofrece(c);
    if (c.e.fin) setTimeout(() => { if (abierta === c) cierra(); }, 1200 + texto.length * 55);
  }

  /** Lo que se puede hacer ahora con un toque: saludar, invitar, ir juntos, pedir o pagar la cuenta. */
  function ofrece(c) { ofreceAhora(c); lista.scrollTop = lista.scrollHeight; }
  function ofreceAhora(c) {
    acciones.textContent = '';
    const e = c.e, cita = N.CITAS[e.lugar] || N.CITAS.restaurante, com = N.comidaDe(mundo.amb.hora);
    if (e.fin) return;
    if (e.paseo) {
      const quieto = e.paseo.quieto, seguir = e.paseo.id === 'libre';
      if (seguir) { boton('Quédate aquí', () => termina(c, 'Gracias, aquí me quedo contigo.')); masDestinos(c); return; }
      boton(quieto ? 'Sigamos' : 'Espérame', () => turno(quieto ? 'Sigamos' : 'Espérame tantito'), quieto ? 'oro' : '');
      if (compania.falta > 170) boton('Vamos en carrito', () => enCarrito(c));
      boton('Mejor aquí', () => termina(c, 'Va, aquí está bien.'));
      return;
    }
    if (e.invitacion === 'aceptada') { if (cita.cuenta) boton(`Ir juntos ${cita.a}`, () => vamos(c), 'oro'); return; }
    if (e.invitacion === 'propuesta') { boton('Sí, vamos', () => turno('Sí, vamos'), 'oro'); boton('Ahorita no', () => turno('Ahorita no, gracias')); return; }
    if (e.enMesa && e.cuenta && e.cuenta !== 'cerrada') {
      if (!c.cuentaVista) { c.cuentaVista = N.cuentaDe(c.p, e.pedido); pintaCuenta(c.cuentaVista); }
      boton('Yo pago', () => turno('Yo pago'), 'oro'); boton('Mitad y mitad', () => turno('Mitad y mitad'));
      if (e.cuenta === 'ofrecio') boton('Gracias, acepto', () => turno('Gracias, acepto')); else if (e.cuenta === 'llego') boton('Paga tú', () => turno('Paga tú'));
      return;
    }
    if (e.cuenta === 'cerrada' && !c.pagada) {
      const k = c.cuentaVista || N.cuentaDe(c.p, e.pedido), mio = e.paga === 'visitante' ? k.total : e.paga === 'mitad' ? Math.round(k.total / 2) : 0;
      c.pagada = { total: k.total, paga: e.paga, visitante: mio, persona: c.p.id, lugar: e.lugar };
      const r = el('div', 'ch-recibo');
      r.textContent = e.paga === 'visitante' ? `Pagaste ${pesos(mio)} · invitaste tú` : e.paga === 'mitad' ? `Mitad y mitad · tu parte: ${pesos(mio)}` : `Invitó ${c.p.nombre} · ${pesos(k.total)}`;
      lista.append(r); lista.scrollTop = lista.scrollHeight;
      // aviso para lo que venga después (cobro real, puntos…): hoy la cuenta es simulada
      window.dispatchEvent(new CustomEvent('isla:cuenta', { detail: c.pagada }));
    }
    if (e.enMesa && !e.cuenta) { boton('Pedir la cuenta', () => turno('¿Pedimos la cuenta?')); return; }
    if (e.turnos === 0) { boton('Hola', () => turno('Hola')); boton('¿Cómo estás?', () => turno('Hola, ¿cómo estás?')); }
    else if (e.turnos <= 2) boton('¿Qué me recomiendas?', () => turno('¿Qué me recomiendas hacer aquí?'));
    if (e.turnos) for (const { k, boton: b } of ideas(mundo.amb.hora, jugador.pos.y < 4.5 ? 'playa' : '', e.turnos, e.turnos + (c.hechas || 0), e.turnos > 2 ? 2 : 1)) boton(b, () => turno(b)).dataset.junto = k;
    if (e.enMesa) return;
    masDestinos(c);
    if (!e.invitacion) boton(com.lugar === 'bar' ? 'Te invito un trago' : `Te invito a ${com.verbo}`, () => turno(com.lugar === 'bar' ? 'Te invito un trago en el bar' : `Te invito a ${com.verbo} al restaurante`));
  }
  /** A dónde invitarlo a caminar: dos lugares que no han visto, que van cambiando. */
  function masDestinos(c) {
    const e = c.e, ya = e.visto || [], l = ['otro_lado', 'playa', 'mirador', 'marina', 'villa', 'spa'].filter(x => !ya.includes(x) && x !== e.lugar);
    if (ctx().hayCuevas && !ya.includes('cueva') && e.confianza >= 1) l.unshift('cueva');
    const i = (e.turnos + c.p.id) % Math.max(1, l.length);
    if (!e.paseo) boton('Ven conmigo', () => turno('Ven conmigo'));
    for (const k of new Set([l[i], l[(i + 1) % l.length]])) if (k) boton(k === 'cueva' ? '¿Me acompañas a una cueva?' : `¿Vamos ${N.CITAS[k].a}?`, () => turno(k === 'cueva' ? '¿Me quieres acompañar a una cueva?' : `¿Me quieres acompañar ${N.CITAS[k].a}?`));
  }
  function pintaCuenta(k) {
    const t = el('div', 'ch-cuenta');
    t.innerHTML = `<h5>La cuenta</h5>${k.renglones.map(([n, x]) => `<p><span></span><b>${pesos(x)}</b></p>`).join('')}<p class="serv"><span>Servicio 15%</span><b>${pesos(k.servicio)}</b></p><p class="total"><span>Total</span><b>${pesos(k.total)} MXN</b></p>`;
    t.querySelectorAll('p:not(.serv):not(.total) span').forEach((s, i) => { s.textContent = k.renglones[i][0]; });
    lista.append(t); lista.scrollTop = lista.scrollHeight;
  }

  // ── Irse caminando, platicando ───────────────────────────────────────────────────────────
  const aOscuras = async f => { velo.classList.add('on'); await pausa(420); f(); await pausa(260); velo.classList.remove('on'); };
  function sigueme(c) { c.e.invitacion = 'cumplida'; c.e.paseo = { id: 'libre', quieto: false }; compania.sigue(c.o); entrada.blur(); c.o.atento = true; ofrece(c); }
  function caminar(c, id) {
    const pl = compania.plan(id);
    if (!pl) { c.e.invitacion = null; ofrece(c); return; }
    if (!pl.apie && pl.largo > CERQUITA) return pregunta('En carrito', 'Subirse', () => enCarrito(c, pl));          // sin calle hasta la puerta
    if (pl.largo <= CERQUITA) return echaAndar(c, pl);
    pregunta(`Caminando, ${pl.minutos} min`, '', () => echaAndar(c, pl), 'En carrito y caminamos el final', () => { echaAndar(c, pl); enCarrito(c); });
    function pregunta(a, _, fa, b, fb) { acciones.textContent = ''; boton(a, fa, b ? '' : 'oro'); if (b) boton(b, fb, 'oro'); boton('Mejor no', () => { c.e.invitacion = null; ofrece(c); }); lista.scrollTop = lista.scrollHeight; }
  }
  function echaAndar(c, pl) {
    c.e.invitacion = 'cumplida'; c.e.paseo = { id: pl.id, quieto: false };
    if (tactil) entrada.blur(); else { entrada.blur(); mundo.renderer.domElement.focus?.(); }          // las flechas vuelven a ser para caminar
    compania.ir(c.o, pl, { alLlegar: () => llegamos(c), alAtorarse: aOscuras });
    c.o.atento = true; c.dicho = reloj; ofrece(c);
  }
  function enCarrito(c, pl) {
    if (c.enCarrito) return; c.enCarrito = true; acciones.textContent = '';
    if (pl && !pl.apie) return void vamos(c).finally(() => { c.enCarrito = false; });
    c.e.paseo.quieto = false; compania.espera(false);
    aOscuras(() => compania.adelanta()).then(() => { c.enCarrito = false; if (abierta === c) ofrece(c); });
  }
  async function llegamos(c) {
    compania.para(); c.o.atento = true; if (abierta !== c) return;
    while (c.ocupado) await pausa(200);
    if (abierta !== c) return; c.ocupado = true;
    try { await responde(c, N.llegada(c.e), N.lee('')); } finally { libera(c); }
  }
  /** Dejan de caminar donde estén y siguen platicando. */
  function termina(c, texto) {
    compania.para(); c.o.atento = true; c.e.paseo = null; c.e.invitacion = null; c.e.propuso = c.e.turnos; pinta('h', texto); c.hist.push({ de: 'h', texto }); calla(); voz.locutor(c.p).fin(texto); ofrece(c);
  }

  // ── Ir juntos a la mesa (o en carrito hasta la puerta) ─────────────────────────────────────────────────────────────────
  const frenteDe = rumbo => { const r = rumbo * Math.PI / 180; return new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)); };
  /** Dos asientos libres de la misma mesa, de preferencia frente a frente y cerca de donde está el visitante. */
  function mesaPara(pieza) {
    const libres = gente.asientos.filter(a => !a.ocupado && !a.propio && a.lugar === pieza && !/camastro|cama|tumbona|hamaca/.test(a.tipo));
    let mejor = null, nm = 1e9;
    const u = new THREE.Vector3();
    for (let i = 0; i < libres.length; i++) for (let j = i + 1; j < libres.length; j++) {
      const a = libres[i], b = libres[j], d = a.pos.distanceTo(b.pos);
      if (d < 0.7 || d > 2.6 || Math.abs(a.pos.y - b.pos.y) > 0.25) continue;
      u.subVectors(b.pos, a.pos).setY(0).normalize();
      const cara = frenteDe(a.rumbo).dot(u) - frenteDe(b.rumbo).dot(u);          // 2 = frente a frente
      const nota = -cara * 3 + a.pos.distanceTo(jugador.pos) * 0.01 + Math.abs(d - 1.5);
      if (nota < nm) { nm = nota; mejor = [a, b]; }
    }
    return mejor;
  }
  async function vamos(c) {
    if (c.ocupado) return;
    c.ocupado = true; acciones.textContent = ''; calla();
    const cita = N.CITAS[c.e.lugar] || N.CITAS.restaurante, yo = mundo.capas.yo;
    velo.classList.add('on'); await pausa(420);
    yo?.levanta?.();
    const mesa = cita.cuenta ? mesaPara(cita.pieza) || mesaPara('restaurante') : null;
    if (mesa && yo?.sienta) {
      const [a, b] = mesa;
      for (const s of mesa) { s.ocupado = true; const i = mundo.interacciones.findIndex(it => it.pos && it.pos.distanceToSquared(s.pos) < 0.04); if (i >= 0) mundo.interacciones.splice(i, 1); }
      jugador.pos.set(a.pos.x, a.pos.y - 0.42, a.pos.z);
      yo.sienta(a.pos, a.rumbo, 0);
      gente.mueve(c.o, b.pos, b.rumbo, 'sentado');
      // verse de frente: la mirada del visitante hacia su acompañante
      jugador.rumbo = Math.atan2(b.pos.x - a.pos.x, -(b.pos.z - a.pos.z)); jugador.incl = -0.06;
    } else {
      const id = { bar: 'playa', restaurante: 'restaurante' }[c.e.lugar] || c.e.lugar, l = LUGARES.find(x => x.id === id) || LUGARES[0], p = l.punto();
      jugador.coloca(p.e, p.n, p.rumbo, p.h, p.alto);
      const f = frenteDe(p.rumbo), pos = new THREE.Vector3(jugador.pos.x + f.x * 1.5, jugador.pos.y, jugador.pos.z + f.z * 1.5);
      gente.mueve(c.o, pos, p.rumbo + 180, 'pie');
    }
    c.o.atento = true;
    await pausa(380); velo.classList.remove('on');
    if (abierta !== c) return;
    try { await responde(c, N.llegada(c.e), N.lee('')); } finally { libera(c); }
  }

  // ── Teclado y ratón ──────────────────────────────────────────────────────────────────────
  panel.querySelector('form').onsubmit = ev => { ev.preventDefault(); const t = entrada.value; entrada.value = ''; sordo(); turno(t); };
  panel.querySelector('.ch-cierra').onclick = cierra;
  entrada.addEventListener('keydown', ev => { if (ev.code === 'Escape') { ev.stopPropagation(); entrada.blur(); cierra(); } });
  addEventListener('keydown', ev => {
    if (!abierta || ev.target.tagName === 'INPUT') return;
    if (ev.code === 'Enter' || ev.code === 'KeyT') { ev.preventDefault(); document.exitPointerLock?.(); entrada.focus(); }      // volver a escribir sin soltar el mundo
  });
  for (const tipo of ['pointerdown', 'mousedown', 'click', 'touchstart', 'wheel']) panel.addEventListener(tipo, ev => ev.stopPropagation());

  // ── «Hablar con …», el nombre sobre la cabeza y los saludos al pasar ──────────────────────
  const fuera = new THREE.Vector3(0, -9999, 0);
  const hablar = { pos: fuera.clone(), radio: RADIO, texto: () => (cerca ? (propuesta?.o === cerca ? `Aceptar e ir con ${cerca.persona.nombre}` : `Hablar con ${cerca.persona.nombre}`) : ''), accion: () => cerca && (propuesta?.o === cerca ? acepta() : abre(cerca)) };
  mundo.interacciones.push(hablar);
  const mirando = new Set(), v = new THREE.Vector3();
  let reloj = 0, propuesta = null, tPropuesta = 45;      // la primera invitación llega a los 45 s de andar por la isla
  let espera = 0, ultimoSaludo = -99, tGlobo = 0, duenoGlobo = null;
  const cabeza = o => v.set(o.pos.x, o.pos.y + (o.modo === 'sentado' ? 0.98 : o.modo === 'recostado' ? 0.7 : o.modo === 'yoga' ? 1.25 : 1.86 * (o.obj?.scale.y || 1)), o.pos.z);
  /** Pone un elemento sobre la cabeza de `o`; devuelve false si queda detrás de la cámara. */
  function sobre(elem, o, dy = 0) {
    cabeza(o); v.y += dy;
    v.applyMatrix4(mundo.camara.matrixWorldInverse);
    if (v.z > -0.3) return false;
    v.applyMatrix4(mundo.camara.projectionMatrix);
    const medio = elem.offsetWidth / 2 + 8, x = Math.min(Math.max((v.x * 0.5 + 0.5) * innerWidth, Math.min(medio, innerWidth / 2)), Math.max(innerWidth - medio, innerWidth / 2));   // siempre entero dentro de la pantalla
    elem.style.transform = `translate(-50%, -100%) translate(${x.toFixed(1)}px, ${Math.max((-v.y * 0.5 + 0.5) * innerHeight, elem.offsetHeight + 8).toFixed(1)}px)`;
    return true;
  }
  function saludoAlPaso(o, t) {
    const p = o.persona, h = mundo.amb.hora, sh = h >= 5 && h < 12 ? 'Buenos días' : h < 20.5 && h >= 12 ? 'Buenas tardes' : 'Buenas noches';   // anochece a las 20:30
    const recibe = o.anfitrion && !o.saludo, tu = (memoria.v || '').split(' ')[0];
    const lista = recibe ? [`${sh}${tu ? ', ' + tu : ''}. Te damos la bienvenida a Isla La Encantada.`] : o.frase && !o.saludo ? [o.frase.replace(/^Buenas noches/, sh)] : p.rol === 'equipo' ? [`${sh}.`, `${sh}, bienvenido.`] : (p.entusiasmo ?? 0.6) > 0.72 ? ['¡Hola!', `¡${sh}!`, '¡Qué tal!'] : ['Hola.', `${sh}.`, 'Qué tal.'];
    globo.textContent = lista[(p.id + (t | 0)) % lista.length]; globo.classList.remove('oculto');
    gente.vida.dice(o, globo.textContent, { g: recibe || p.rol === 'equipo' ? 'reverencia' : 'saluda' });
    duenoGlobo = o; tGlobo = recibe ? 7 : globo.textContent.length > 40 ? 5 : 3.2; ultimoSaludo = t; o.saludo = t;
  }

  // ── «¿Me quieres acompañar a…?»: alguien que va pasando se anima a invitar ───────────────
  function propon(o, lugar = null) {
    if (abierta || propuesta || !o?.persona) return false;
    const p = o.persona; lugar ||= ctx().hayCuevas && (p.id + dia) % 4 === 0 ? 'cueva' : N.seLeAntoja(p, dia);
    const texto = `¡Hola! Soy ${p.nombre}. ${lugar === 'cueva' ? '¿Me quieres acompañar a una cueva? Casi nadie la conoce.' : `¿Me quieres acompañar ${N.CITAS[lugar].a}?`}`;
    propuesta = { o, lugar, texto }; o.atento = true; o.saludo = reloj; ultimoSaludo = reloj;
    globo.textContent = texto; globo.classList.add('invita'); globo.classList.remove('oculto'); duenoGlobo = o; tGlobo = 14;
    const f = el('div', 'ch-si'), si = el('button', 'oro', 'Sí, vamos'), no = el('button', '', 'Ahorita no'); si.type = no.type = 'button'; f.append(si, no); globo.append(f);
    si.onclick = acepta; no.onclick = () => { const q = propuesta; quitaPropuesta(); if (q) { globo.textContent = 'No te preocupes, otro día.'; globo.classList.remove('oculto'); duenoGlobo = q.o; tGlobo = 3; } };
    gente.vida.dice(o, texto, { g: 'pase_usted' }); gesto(o.obj, { habla: true, sonrisa: 0.6 }); setTimeout(() => gesto(o.obj, { habla: false }), 3200);
    voz.locutor(p).fin(texto);
    return true;
  }
  function acepta() { const q = propuesta; if (!q) return; propuesta = null; globo.classList.remove('invita'); globo.classList.add('oculto'); tGlobo = 0; abre(q.o, q); }
  function quitaPropuesta() { if (!propuesta) return; const o = propuesta.o; propuesta = null; tPropuesta = reloj + 210; if (abierta?.o !== o) o.atento = false; globo.classList.remove('invita'); globo.classList.add('oculto'); tGlobo = 0; }
  globo.addEventListener('pointerdown', ev => ev.stopPropagation());

  /** Pone al visitante frente a `o`, a distancia de plática. */
  function llegaCon(o) {
    const a = o.obj ? o.obj.rotation.y : o.giro, x = o.pos.x + Math.sin(a) * 2.1, z = o.pos.z + Math.cos(a) * 2.1;
    mundo.capas.yo?.levanta?.();
    jugador.coloca(x, -z, Math.atan2(o.pos.x - x, -(o.pos.z - z)) * 180 / Math.PI, o.modo === 'pie' || o.modo === 'camina' ? o.pos.y : undefined);
  }
  // ?habla=<id>: viene del directorio de habitantes; en cuanto esa persona tiene cuerpo (y el visitante ya entró), se le lleva con ella
  const cita = Number(mundo.q.get('habla'));
  if (cita) {
    let n = 0;
    const reloj = setInterval(() => {
      const o = gente.porId.get(cita), ayuda = document.querySelector('.ayuda');
      if (++n > 400) clearInterval(reloj);
      if (o && !o.obj) gente.encarna?.(o);                              // los cuerpos se crean al acercarse: a esta persona la queremos ya
      if (!o?.obj || (ayuda && !ayuda.classList.contains('oculto'))) return;
      clearInterval(reloj); llegaCon(o); setTimeout(() => abre(o), 600);
    }, 400);
  }

  return {
    llegaCon, compania, voz, sobre, propon, acepta,
    get propuesta() { return propuesta; },
    get abierta() { return abierta; }, get cerca() { return cerca; }, get remoto() { return remoto; },
    abre, cierra, di: turno, vamos: () => abierta && vamos(abierta),
    actualiza(dt, t) {
      reloj = t; compania.actualiza(dt);
      if (porHacer.length && t >= porHacer[0].a) { const p = porHacer.shift(); if (p.o.obj) haz(p.o, p.n, { dura: p.dura }); }
      const c = abierta;                                     // de camino, si nadie habla en un rato, comenta algo
      if (c?.e.paseo && !c.e.paseo.quieto && !c.ocupado && !oyendo && !entrada.value && t - (c.dicho ?? t) > SILENCIO && (c.caminos ?? 0) < 9) {
        c.caminos = (c.caminos ?? 0) + 1; c.dicho = t; c.ocupado = true;
        responde(c, N.deCamino(), N.lee('')).finally(() => libera(c));
      }
      espera -= dt;
      if (espera <= 0) {
        espera = 0.14;
        const yo = jugador.pos, r = jugador.rumbo, fx = Math.sin(r), fz = -Math.cos(r);
        let mejor = null, nm = 1e9;
        for (const o of mirando) if (!o.visible || o.pos.distanceToSquared(yo) > 36) { o.mira = false; mirando.delete(o); }
        if (!jugador.libre) for (const o of gente.personas) {
          if (!o.persona || !o.visible || !o.obj) continue;
          const dx = o.pos.x - yo.x, dz = o.pos.z - yo.z;
          if (dx > 5.5 || dx < -5.5 || dz > 5.5 || dz < -5.5 || Math.abs(o.pos.y - yo.y) > 2.4) continue;
          const d = Math.hypot(dx, dz), frente = d < 0.6 ? 1 : (dx * fx + dz * fz) / d;
          if (d < 4.6 && frente > 0.2 && !o.mira && (o.persona.sociable ?? 0.6) > 0.35) { o.mira = true; mirando.add(o); gente.vida.notado(o); }      // voltea a ver a quien pasa
          if (o.anfitrion && !o.saludo && !abierta && d < 5.2 && frente > 0.1 && (document.querySelector('.ayuda')?.classList.contains('oculto') ?? true)) saludoAlPaso(o, t);   // recibe a quien acaba de llegar
          if (d > RADIO || frente < 0.15) continue;
          const nota = d * (1.7 - frente);
          if (nota < nm) { nm = nota; mejor = o; }
          if (!abierta && !propuesta && t > tPropuesta && d < 3.1 && frente > 0.55 && (o.modo === 'camina' || o.modo === 'pie' || o.modo === 'sentado') && !o.staff && !o.con && o.persona.rol !== 'equipo' && (o.persona.sociable ?? 0.6) > 0.66) { tPropuesta = t + 210; if (propon(o)) continue; }
          // quien es sociable saluda al pasar (uno a la vez, sin abrumar)
          if (!abierta && !propuesta && d < 3 && frente > 0.6 && t - ultimoSaludo > 9 && !(t - (o.saludo ?? -999) < 120) && ((o.persona.sociable ?? 0.6) > 0.62 || o.persona.rol === 'equipo') && (o.persona.alegria ?? 0.7) > 0.5) saludoAlPaso(o, t);
        }
        cerca = abierta ? null : mejor;
        if (cerca) hablar.pos.copy(cerca.pos); else hablar.pos.copy(fuera);
        if (abierta && !abierta.ocupado && compania.paseo?.o !== abierta.o && abierta.o.pos.distanceTo(yo) > LEJOS) cierra();
        const quien = abierta?.o || cerca;
        if (quien) { const p = quien.persona; const txt = `${p.nombre}|${p.oficio}`; if (etiqueta.dataset.t !== txt) { etiqueta.dataset.t = txt; etiqueta.innerHTML = '<b></b><span></span>'; etiqueta.firstChild.textContent = p.nombre; etiqueta.lastChild.textContent = p.oficio; } }
        etiqueta.dataset.o = quien ? '1' : '';
      }
      const quien = abierta?.o || cerca;
      etiqueta.classList.toggle('oculto', !(quien && sobre(etiqueta, quien, 0.16)));
      if (tGlobo > 0) { tGlobo -= dt; if (tGlobo <= 0 || !duenoGlobo.visible || abierta || !sobre(globo, duenoGlobo, quien === duenoGlobo ? 0.42 : 0.16)) { if (propuesta) quitaPropuesta(); globo.classList.add('oculto'); tGlobo = 0; } }
    },
  };
}
