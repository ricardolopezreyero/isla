// RLR · Isla La Encantada — Ricardo López Reyero
// Interfaz del recorrido: marca y lugar actual, mapa con teletransporte, hora del día, calidad, vuelo,
// tarjetas de los lugares (con su precio, si se contratan) y las hojas de Contratar y de Ajustes. Todo vive aquí: el mundo no sabe nada de botones.
import { escribiendo } from '../social/caja.js';
import { D, altura } from '../nucleo/datos.js';
import { LUGARES, lugarDe } from '../nucleo/lugares.js';
import { pintaMapa } from './mapa.js';
import { montaAjustes } from './ajustes_hoja.js';
import { montaGuardaLugar } from './guarda_lugar.js';
import { montaComparte } from './comparte.js';
import { montaRecibe } from './recibe.js';
import { nuevo, toca as leToca } from '../nucleo/visitas.js';
import { montaContrata } from './contrata.js';
import { montaVestidor } from './vestidor.js';
import { primerosPasos } from './primeros_pasos.js';

const FICHAS = {
  horizonte: ['Villa Horizonte', 'La villa más especial de la isla: 25 suites para 60 personas, alberca de 40 m y vista de 270° sobre la península norte.'],
  restaurante: ['Restaurante principal', 'Salón de doble altura y tres terrazas en abanico, de frente al atardecer. Cocina mexicana, peruana, americana e internacional.', 'alimentos', 'Ver la carta'],
  suite: ['Suite Retorno 100', '100 m² con terraza, alberca de inmersión y baño de mármol. Está abierta: pasa y recórrela.'],
  alberca: ['Alberca principal', '48 × 20 m con bar dentro del agua, asoleadero y jacuzzi, entre el lobby y la playa.'],
  lobby: ['Lobby', 'Gran palapa abierta con espejo de agua: la llegada a La Encantada.'],
  spa: ['Spa', 'Patio de agua, sala de relajación y 8 cabinas privadas entre jardines.', 'spa', 'Ver los masajes'],
  club_playa: ['Club de playa', 'Bar de palapa sobre la arena de la bahía sur.'],
  muelle_llegada: ['Muelle de Bienvenida', 'Desde aquí se ve toda la isla: el volcán, los yates y las villas. El mapa gigante te lleva a donde quieras.'],
  portal: ['Mapa gigante', 'Toca un lugar del mapa y viajas ahí. Hay seis en la isla.'],
  tienda_moda: [null, 'Seis pisos de ropa. Al entrar, casual; arriba, trajes de baño, fiesta y el Salón de Noche; abajo, ropa interior y el Salón de los Espejos, con los zapatos y la pasarela a la orilla del agua. Toca una prenda para probártela. Hay un mapa en cada piso, junto a la escalera y el elevador de cristal.', 'ropa', 'Ver la ropa'],
  club_nautico: ['Marina y club náutico', 'Siete yates amarrados, de 41 a 58 metros. Sube por la pasarela: se recorren enteros.'],
  mirador: ['Mirador del cráter', 'A casi 400 m de altura: toda la isla y la laguna a tus pies.'],
  pista: ['Pista aérea', '1,800 m sobre el mar para jets privados, unida a la isla por una calzada.'],
  villa: [null, 'Villa de dos niveles con alberca infinita privada, terraza de teca y comedor bajo pérgola.'],
  ala: [null, 'Ala del hotel: 40 habitaciones con terraza y vista al mar, y bar en la azotea.'],
  tienda: [null, 'Boutique del paseo del lobby.'],
  yate_insignia: [null, '58 metros y tres cubiertas: puente de mando, salón con piano, cinco camarotes con baño, jacuzzi arriba y club de playa a ras de agua.'],
  yate: [null, '41 metros en roble claro y turquesa: salón, comedor puesto para la cena, cinco camarotes con baño, jacuzzi y club de playa.'],
  yate_b: [null, '41 metros en nogal, coral y latón: salón, comedor puesto para la cena, cinco camarotes con baño, jacuzzi y club de playa.'],
  yate_c: [null, '41 metros en madera oscura y bronce: salón, comedor puesto para la cena, cinco camarotes con baño, jacuzzi y club de playa.'],
};
const RADIO = { muelle_llegada: 14, portal: 8, horizonte: 120, restaurante: 80, suite: 26, alberca: 60, lobby: 50, spa: 45, club_playa: 26, club_nautico: 40, mirador: 22, pista: 140, villa: 30, ala: 42, tienda: 16, tienda_moda: 21, yate_insignia: 30, yate: 22, yate_b: 22, yate_c: 22 };

const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };
const horaTexto = h => `${String(Math.floor(h)).padStart(2, '0')}:${String(Math.floor((h % 1) * 60)).padStart(2, '0')}`;

export function montaUI(mundo) {
  const raiz = document.getElementById('ui');
  if (!raiz || mundo.q.get('ui') === '0' || mundo.q.has('captura')) return { actualiza() {} };
  const { jugador, amb } = mundo;
  const tactil = matchMedia('(pointer: coarse)').matches;

  // ── Barra superior ───────────────────────────────────────────────────────────────────────
  const barra = el('header', 'barra');
  barra.append(el('a', 'logo', '<b>ISLA</b><span>La Encantada</span>'));
  barra.querySelector('.logo').href = '../';
  const lugar = el('div', 'lugar', '');
  const botones = el('nav', 'botones');
  const boton = (txt, tecla, f) => { const b = el('button', '', `${txt}${tecla && !tactil ? `<kbd>${tecla}</kbd>` : ''}`); b.onclick = e => { e.stopPropagation(); f(); b.blur(); }; if (leToca(txt)) botones.append(b); if (nuevo(txt)) b.classList.add('nuevo'); return b; };      // los botones van apareciendo conforme vuelve (nucleo/visitas.js)
  barra.append(lugar, botones);
  raiz.append(barra);

  // ── Hora del día ─────────────────────────────────────────────────────────────────────────
  const hora = el('section', 'hora');
  hora.innerHTML = `<button class="corre" title="Que el tiempo avance">▶</button><output></output>
    <input type="range" min="5" max="24" step="0.05">
    <div class="pre"><button data-h="8">Mañana</button><button data-h="13">Mediodía</button><button data-h="17.5">Tarde</button><button data-h="19.9">Atardecer</button><button data-h="22">Noche</button></div>`;
  raiz.append(hora);
  const desliza = hora.querySelector('input'), salida = hora.querySelector('output'), bCorre = hora.querySelector('.corre');
  let corre = false;
  const ponHora = h => { amb.fijaHora(h); desliza.value = amb.hora < 5 ? 24 : amb.hora; salida.textContent = horaTexto(amb.hora); };
  desliza.oninput = () => ponHora(parseFloat(desliza.value));
  hora.querySelectorAll('.pre button').forEach(b => b.onclick = () => ponHora(parseFloat(b.dataset.h)));
  bCorre.onclick = () => { corre = !corre; bCorre.textContent = corre ? '❚❚' : '▶'; bCorre.classList.toggle('on', corre); };
  ponHora(amb.hora);

  // ── Mapa ─────────────────────────────────────────────────────────────────────────────────
  const mapa = el('section', 'mapa oculto');
  mapa.innerHTML = `<div class="hoja"><button class="cierra">×</button><h2>Mapa de la isla</h2><p>Toca cualquier punto en tierra para aparecer ahí.</p><div class="lienzo"></div><div class="lista"></div></div>`;
  raiz.append(mapa);
  let M = null, mini = null;
  const flecha = el('i', 'yo');
  const mm = el('div', 'minimapa');
  if (!tactil) raiz.append(mm);
  const creaMapas = () => {
    if (M) return;
    M = pintaMapa(640);
    const caja = mapa.querySelector('.lienzo');
    caja.append(M.cv, flecha);
    LUGARES.filter(l => !l.secreto).forEach(l => {
      const p = l.punto(), d = el('b', 'pin', `<span>${l.nombre}</span>`);
      d.style.left = M.X(p.e) / 6.4 + '%'; d.style.top = M.Y(p.n) / 6.4 + '%';
      d.onclick = e => { e.stopPropagation(); ir(p); };
      caja.append(d);
      const b = el('button', '', l.nombre); b.onclick = () => ir(p);
      mapa.querySelector('.lista').append(b);
    });
    // Sitios de buceo y snorkel (los declara la capa del arrecife)
    for (const s of mundo.capas.arrecife?.sitios || []) {
      const d = el('b', 'pin mar', `<span>${s.nombre}</span>`);
      d.style.left = M.X(s.e) / 6.4 + '%'; d.style.top = M.Y(s.n) / 6.4 + '%';
      d.onclick = e => { e.stopPropagation(); ir({ e: s.e, n: s.n, rumbo: s.rumbo ?? 180 }); };
      caja.append(d);
      const b = el('button', 'mar', `Buceo · ${s.nombre}`); b.onclick = () => ir({ e: s.e, n: s.n, rumbo: s.rumbo ?? 180 });
      mapa.querySelector('.lista').append(b);
    }
    caja.onclick = e => {
      const r = M.cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 640, y = (e.clientY - r.top) / r.height * 640;
      const pe = M.E(x), pn = M.N(y);
      if (altura(pe, pn) > 0.6) ir({ e: pe, n: pn, rumbo: jugador.mapa.rumbo });
    };
    mini = el('canvas'); mini.width = mini.height = 176;
    mm.append(mini, el('i', 'yo'));
    mm.onclick = () => abre(mapa);
  };
  function ir(p) { bVuelo.classList.remove('on'); cierra(); mundo.viaja(p); }

  // ── Ayuda / entrada ──────────────────────────────────────────────────────────────────────
  const ayuda = el('section', 'ayuda');
  let tuNombre = ''; try { tuNombre = (JSON.parse(localStorage.getItem('isla-charla') || '{}').v || '').split(' ')[0]; } catch { /* sin memoria */ }
  const hola = `<h1>${tuNombre ? 'Hola, ' + tuNombre.replace(/[<>&"]/g, '') : 'Isla La Encantada'}</h1><p class="pista">A tu izquierda está el mapa gigante: toca un lugar y viajas ahí. Alguien del equipo te espera junto a ti: acércate y platica.</p>`;
  const gratis = '<p class="pista gratis" hidden><b>Entrar es gratis.</b> Y por apertura, todo lo de adentro también: villas, yates, comida y experiencias con 100 % de descuento.</p>';
  const conControl = '<p class="pista">¿Tienes un control de PlayStation, Xbox o Nintendo? Conéctalo y aprieta un botón: toda la isla se puede jugar así.</p>';
  ayuda.innerHTML = tactil ? '<p class="gratis" hidden></p>'      // con el dedo no hay pantalla de texto: los primeros pasos van dibujados sobre el mundo (primeros_pasos.js)
    : `<div>${hola}<p><kbd>↑</kbd><kbd>↓</kbd><kbd>←</kbd><kbd>→</kbd> caminar y girar <span class="opcion">(o <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd>)</span> · <kbd>Shift</kbd> correr · <kbd>Espacio</kbd> saltar<br>Ratón para mirar · <kbd>M</kbd> mapa · <kbd>F</kbd> volar · <kbd>V</kbd> verte desde otro ángulo · <kbd>E</kbd> o clic: platicar, sentarte, encender luces · en el mar: <kbd>C</kbd> bajar, <kbd>Espacio</kbd> subir · <kbd>T</kbd> chat · <kbd>R</kbd> llamar a un mesero, limpieza o actividades · <kbd>X</kbd> contratar · <kbd>L</kbd> tu clóset · <kbd>N</kbd> sonido · <kbd>O</kbd> ajustes · <kbd>Esc</kbd> soltar el ratón</p>${gratis}${conControl}<button>Empezar a caminar</button></div>`;
  raiz.append(ayuda); if (tactil) ayuda.classList.add('oculto'); const pasos = primerosPasos(mundo, raiz); if (mundo.comienzo?.de === 'guardado') { ayuda.classList.add('oculto'); const s = el('div', 'dicho ve sigues', 'Sigues donde te quedaste'); raiz.append(s); setTimeout(() => s.classList.remove('ve'), 5200); setTimeout(() => s.remove(), 6200); }
  const entra = () => { ayuda.classList.add('oculto'); if (!tactil) mundo.renderer.domElement.requestPointerLock?.(); };
  if (!tactil) ayuda.querySelector('button').onclick = entra;

  // ── Tarjeta del lugar cercano ────────────────────────────────────────────────────────────
  const tarjeta = el('aside', 'tarjeta oculto');
  raiz.append(tarjeta);
  let cercana = null; const pies = new Map(D.piezas.filter(p => p.tipo.startsWith('yate')).map(p => [p, lugarDe(p)]));      // los yates se anuncian también desde el pie de su pasarela: si no, gana el de junto

  // ── Interacciones: sentarse, apagadores, abrir un cajón… lo que cada capa registre en mundo.interacciones ──
  // Las de `punto: true` son cosas chicas (capa_usos.js): se eligen con la mirada y llevan un puntito dorado encima, que en el celular también se toca.
  const pide = el('button', 'pide oculto'), punto = el('button', 'punto oculto');
  punto.setAttribute('aria-hidden', 'true'); punto.tabIndex = -1;
  raiz.append(punto, pide);
  let actual = null, esperaI = 0;
  const _pp = new mundo.THREE.Vector3(), _pd = new mundo.THREE.Vector3();
  /** Hace lo que se esté ofreciendo; dice si hubo algo que hacer (con un control, si no hay nada, ese botón salta). */
  const usa = mundo.usa = () => {
    const yo = mundo.capas.yo;
    if (yo?.sentado && !actual) { yo.levanta(); esperaI = 0; return true; }
    if (!actual) { if (!cercana?.accion || jugador.libre) return false; mundo.contrata.abre(cercana.accion); return true; }
    try { actual.accion(actual); } catch (err) { console.error('[interacción]', err); }
    esperaI = 0; return true;
  };
  pide.onclick = punto.onclick = e => { e.stopPropagation(); usa(); };
  const teclea = () => { const c = mundo.control; return c?.usado ? `<kbd>${c.letra('usar')}</kbd>` : tactil ? '' : '<kbd>E</kbd>'; };
  const lienzo = mundo.renderer.domElement, toca = (x, y) => !!(mundo.capas.botones?.toca(x, y) || mundo.capas.portales?.toca(x, y));
  lienzo.addEventListener('mousedown', e => {
    if (jugador.desvia) return;                                                                                   // trae algo en la mano y lo está girando
    if (!document.pointerLockElement) { if (!tactil && toca(e.clientX, e.clientY)) esperaI = 0; return; }      // con el ratón suelto se pica directo sobre el botón
    if (mundo.capas.botones?.cerca.length || mundo.capas.portales?.cerca) buscaInteraccion();                                                     // picando rápido, que cuente a dónde miras AHORA
    if (actual || mundo.capas.yo?.sentado) usa();
  });
  // Con el dedo: un toque corto y quieto encima de un botón lo pica (arrastrar sigue siendo caminar o mirar)
  const dedos = new Map();
  lienzo.addEventListener('touchstart', e => { for (const t of e.changedTouches) dedos.set(t.identifier, [t.clientX, t.clientY, performance.now()]); }, { passive: true });
  lienzo.addEventListener('touchend', e => { for (const t of e.changedTouches) { const d = dedos.get(t.identifier); dedos.delete(t.identifier); if (d && performance.now() - d[2] < 350 && Math.hypot(t.clientX - d[0], t.clientY - d[1]) < 14 && toca(t.clientX, t.clientY)) esperaI = 0; } });
  function buscaInteraccion() {
    const yo = jugador.mapa, r = yo.rumbo * Math.PI / 180, fx = Math.sin(r), fz = -Math.cos(r);
    let mejor = null, pm = 1e9; const boton = mundo.capas.botones?.mira(), mapa = mundo.capas.portales?.mira(), tecla = boton || mapa;      // un botón o un lugar del mapa gigante al que le apuntas gana siempre (objetos/capa_botones.js, capa_portales.js)
    if (tecla) mejor = tecla;
    else if (!jugador.libre) for (const it of mundo.interacciones) {
      if (it.manda) { mejor = it; pm = 0; break; }                    // lo que se trae en la mano va primero: soltarlo
      const dx = it.pos.x - yo.e, dz = it.pos.z + yo.n, R = it.radio || 1.6;
      if (dx > R || dx < -R || dz > R || dz < -R || Math.abs(it.pos.y - yo.h) > 2.6) continue;
      const d = Math.hypot(dx, dz);
      if (d > R) continue;
      let nota;
      if (it.punto) {                                                 // cosa chica: qué tan cerca está de donde miras (de lado cuenta más que de alto)
        const lado = Math.abs(Math.atan2(dx * fz - dz * fx, dx * fx + dz * fz)) * Math.min(1, d / 0.5), alto = Math.abs(Math.atan2(it.pos.y - mundo.camara.position.y, Math.max(0.3, d)) - jugador.incl);
        const ang = Math.hypot(lado, alto * 0.55); if (ang > 0.62) continue;
        nota = 0.12 * d + ang * 1.25;
        if (it.fino) {                                                // y las que están juntitas en un cajón, por el ángulo exacto
          _pp.copy(it.pos).sub(mundo.camara.position).normalize(); const ex = Math.acos(Math.min(1, _pp.dot(mundo.camara.getWorldDirection(_pd)))); if (ex > 0.34) continue;
          nota = 0.06 * d + ex * 1.25;
        }
      } else {
        const frente = d < 0.6 ? 1 : (dx * fx + dz * fz) / d;
        if (frente < 0.15) continue;
        nota = d * (1.7 - frente);
      }
      if (it === actual) nota *= 0.86;                                // lo que ya se está ofreciendo aguanta un poco: el aviso no brinca de uno a otro
      if (nota < pm) { pm = nota; mejor = it; }
    }
    actual = mejor;
    const sentado = mundo.capas.yo?.sentado && !tecla && !(mejor?.punto && pm < 0.45) && !mejor?.manda;      // sentado también se puede prender la lámpara de junto si la miras
    if (sentado) actual = null;
    const txt = sentado ? 'Levantarte' : mejor ? (typeof mejor.texto === 'function' ? mejor.texto(mejor) : mejor.texto) : '';
    pide.classList.toggle('oculto', !txt);
    const con = txt && teclea() + txt; if (txt && pide.dataset.t !== con) { pide.dataset.t = con; pide.innerHTML = con; }
    punto.classList.toggle('oculto', !txt || !actual?.punto);
  }
  /** El puntito dorado sigue a la cosa en la pantalla. */
  function siguePunto() {
    if (!actual?.punto) return;
    _pp.copy(actual.pos).project(mundo.camara); if (_pp.z > 1 || Math.abs(_pp.x) > 1.05 || Math.abs(_pp.y) > 1.05) { punto.classList.add('oculto'); return; }
    punto.style.transform = `translate(${((_pp.x + 1) / 2 * innerWidth).toFixed(1)}px, ${((1 - _pp.y) / 2 * innerHeight).toFixed(1)}px)`;
  }

  // ── Abrir / cerrar hojas ─────────────────────────────────────────────────────────────────
  const hojas = [mapa];
  function abre(h) { creaMapas(); if (!h.contains(document.activeElement)) document.activeElement?.blur?.(); hojas.forEach(x => x.classList.toggle('oculto', x !== h)); document.exitPointerLock?.(); }
  function cierra() { hojas.forEach(x => x.classList.add('oculto')); }
  const conCierre = h => { h.querySelector('.cierra').onclick = cierra; h.onclick = e => { if (e.target === h) cierra(); }; };
  hojas.forEach(conCierre);
  /** Una capa abre su propia hoja (la carta de bebidas) o cierra la que haya: mundo.hoja(h) · mundo.hoja(null). */
  mundo.hoja = h => { if (!h) return cierra(); if (!hojas.includes(h)) { hojas.push(h); conCierre(h); } if (!h.isConnected) raiz.append(h); abre(h); };

  boton('Mapa', 'M', () => mapa.classList.contains('oculto') ? abre(mapa) : cierra());
  boton('Contratar', 'X', () => mundo.contrata.alterna()).classList.add('oro');
  boton('Llamar', 'R', () => mundo.capas.llamadas?.alterna());
  boton('Clóset', 'L', () => mundo.vestidor.alterna());
  boton('Hora', 'H', () => hora.classList.toggle('abierta'));
  const bVuelo = boton('Volar', 'F', () => { jugador.libre = !jugador.libre; bVuelo.classList.toggle('on', jugador.libre); if (jugador.libre) jugador.pos.y += 1.7; });
  boton('Vista', 'V', () => mundo.capas.yo?.cambiaVista?.());
  let mudo = false;
  const bSonido = boton('Sonido', 'N', () => { mudo = !mudo; mundo.capas.sonido?.silencia?.(mudo); bSonido.classList.toggle('on', !mudo); });
  bSonido.classList.add('on');
  const sel = el('select', 'calidad', ['alta', 'media', 'baja'].map(c => `<option value="${c}"${c === mundo.calidad.nombre ? ' selected' : ''}>Calidad ${c}</option>`).join(''));
  sel.onchange = () => { localStorage.setItem('isla-calidad', sel.value); const u = new URL(location.href); u.searchParams.delete('calidad'); location.href = u; };
  mundo.contrata = montaContrata(mundo, { ponHora }); mundo.contrata.alListo(gratis => { ayuda.querySelector('.gratis').hidden = !gratis; cercana = null; });      // y la tarjeta de donde está parado, ya con precio
  mundo.vestidor = montaVestidor(mundo); montaAjustes(mundo); const guardaLugar = new URLSearchParams(location.search).has('captura') ? null : montaGuardaLugar(document.body, mundo), recibe = montaRecibe(mundo, raiz); boton('Ajustes', 'O', () => mundo.ajustes.alterna()); if (leToca('Calidad')) botones.append(sel); const compartir = montaComparte(mundo, raiz);
  mundo.usa.mapa = () => (mapa.classList.contains('oculto') ? abre(mapa) : cierra()); mundo.usa.vuela = () => bVuelo.click();

  addEventListener('keydown', e => {
    if (escribiendo(e)) return;
    if (e.code === 'KeyM') mapa.classList.contains('oculto') ? abre(mapa) : cierra();
    else if (e.code === 'KeyH') hora.classList.toggle('abierta');
    else if (e.code === 'KeyF') bVuelo.click();
    else if (e.code === 'KeyE') usa();
    else if (e.code === 'KeyR' && !e.ctrlKey && !e.metaKey && !e.repeat) mundo.capas.llamadas?.alterna();
    else if (e.code === 'KeyO') mundo.ajustes.alterna();
    else if (e.code === 'KeyK' && !e.ctrlKey && !e.metaKey) compartir.codigo();
    else if (e.code === 'KeyG' && !e.ctrlKey && !e.metaKey && !e.repeat) compartir.foto();
    else if (e.code === 'KeyV') mundo.capas.yo?.cambiaVista?.();
    else if (e.code === 'KeyN') bSonido.click();
    else if (e.code === 'Escape') cierra();
    else if (e.code === 'Enter' && !ayuda.classList.contains('oculto')) entra();
  });

  let espera = 0;
  return {
    /** La hora cambió por otro lado (la llegada, lo guardado): que el control lo diga. */
    ponHora,
    actualiza(dt) {
      if (corre) { amb.fijaHora(amb.hora + dt * 0.05); desliza.value = amb.hora < 5 ? 24 : amb.hora; salida.textContent = horaTexto(amb.hora); }
      esperaI -= dt;
      if (esperaI <= 0) { esperaI = 0.12; buscaInteraccion(); }
      siguePunto();
      espera -= dt;
      if (espera > 0) return;
      mundo.contrata.actualiza(0.25 - espera); mundo.closet.insiste(0.25 - espera); pasos.actualiza(0.25 - espera); recibe.actualiza(0.25 - espera); guardaLugar?.actualiza(0.25 - espera);
      espera = 0.25;
      const yo = jugador.mapa;
      // Lugar más cercano con ficha
      let mejor = null, dm = 1e9;
      const bajo = mundo.capas.buceo?.dentro;                          // nada de lo de arriba se anuncia aquí abajo
      if (!bajo) for (const p of D.piezas) {
        const R = RADIO[p.tipo]; if (!R) continue;
        const pie = pies.get(p), d = Math.min(Math.hypot(p.e - yo.e, p.n - yo.n) / R, pie ? Math.hypot(pie.e - yo.e, pie.n - yo.n) / 12 : 9);
        if (d < 1 && d < dm) { dm = d; mejor = p; }
      }
      if (!bajo) for (const capa of Object.values(mundo.capas)) for (const f of capa?.fichas || []) {      // las que aporta cada capa: { e, n, radio, nombre, texto }
        const d = Math.hypot(f.e - yo.e, f.n - yo.n) / f.radio;
        if (d < 1 && d < dm) { dm = d; mejor = f; }
      }
      if (mejor !== cercana?.pieza) {
        if (mejor) {
          const a = mundo.contrata.de(mejor.id), [titulo, texto, accion = a?.id, pide = 'Contratar'] = mejor.texto ? [mejor.nombre, mejor.texto] : FICHAS[mejor.tipo];
          cercana = { pieza: mejor, accion };
          tarjeta.innerHTML = `<h3>${titulo || mejor.nombre || ''}</h3><p>${texto}</p>${accion ? `<button>${pide}${tactil ? '' : ' <kbd>E</kbd>'}</button>` : ''}`;
          const b = tarjeta.querySelector('button'); if (b) b.onclick = () => mundo.contrata.abre(accion); if (a) { const p = mundo.contrata.precio(a); p.append(' ', a.unidad); b.before(p); mundo.contrata.cuenta.tomados().then(t => { const o = t.get(a.id); if (cercana?.pieza === mejor && o && (o.mio || o.n >= a.cupo)) { p.textContent = o.mio ? `Es tuyo hasta el ${mundo.contrata.cuando(o.mio)}` : `Ocupado hasta el ${mundo.contrata.cuando(o.hasta)}`; b.firstChild.data = o.mio ? 'Ver' : 'Ver precio'; } }); }
          lugar.textContent = titulo || mejor.nombre || '';
        } else { cercana = null; lugar.textContent = yo.h > 150 ? 'Volcán' : ''; }
        tarjeta.classList.toggle('oculto', !mejor);
      }
      // Yo en los mapas
      if (M) {
        const x = M.X(yo.e) / 6.4, y = M.Y(yo.n) / 6.4;
        flecha.style.cssText = `left:${x}%;top:${y}%;transform:translate(-50%,-50%) rotate(${yo.rumbo}deg)`;
        if (mini) {
          const g = mini.getContext('2d'), z = 2.2, sx = M.X(yo.e) - 88 / z, sy = M.Y(yo.n) - 88 / z;
          g.fillStyle = '#0c4a66'; g.fillRect(0, 0, 176, 176);
          g.drawImage(M.cv, sx, sy, 176 / z, 176 / z, 0, 0, 176, 176);
          mm.querySelector('.yo').style.transform = `translate(-50%,-50%) rotate(${yo.rumbo}deg)`;
        }
      } else if (!tactil && mundo.reloj.t > 1.5) creaMapas();
    },
  };
}
