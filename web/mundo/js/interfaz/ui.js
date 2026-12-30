// RLR · Isla La Encantada — Ricardo López Reyero
// Interfaz del recorrido: marca y lugar actual, mapa con teletransporte, hora del día, calidad, vuelo,
// tarjetas de los lugares y el menú del restaurante. Todo vive aquí: el mundo no sabe nada de botones.
import { D, altura } from '../nucleo/datos.js';
import { LUGARES } from '../nucleo/lugares.js';

const FICHAS = {
  horizonte: ['Villa Horizonte', 'La villa más especial de la isla: 25 suites para 60 personas, alberca de 40 m y vista de 270° sobre la península norte.'],
  restaurante: ['Restaurante principal', 'Salón de doble altura y tres terrazas en abanico, de frente al atardecer. 100 platillos de autor.', 'menu'],
  suite: ['Suite Retorno 100', '100 m² con terraza, alberca de inmersión y baño de mármol. Está abierta: pasa y recórrela.'],
  alberca: ['Alberca principal', '48 × 20 m con bar dentro del agua, asoleadero y jacuzzi, entre el lobby y la playa.'],
  lobby: ['Lobby', 'Gran palapa abierta con espejo de agua: la llegada a La Encantada.'],
  spa: ['Spa', 'Patio de agua, sala de relajación y 8 cabinas privadas entre jardines.'],
  club_playa: ['Club de playa', 'Bar de palapa sobre la arena de la bahía sur.'],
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
const RADIO = { horizonte: 120, restaurante: 80, suite: 26, alberca: 60, lobby: 50, spa: 45, club_playa: 26, club_nautico: 40, mirador: 22, pista: 140, villa: 30, ala: 42, tienda: 16, yate_insignia: 30, yate: 22, yate_b: 22, yate_c: 22 };

const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };
const horaTexto = h => `${String(Math.floor(h)).padStart(2, '0')}:${String(Math.floor((h % 1) * 60)).padStart(2, '0')}`;

/** Pinta el mapa de la isla (relieve, playa, laguna, calles y edificios) en un lienzo cuadrado. */
function pintaMapa(lado) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = lado;
  const g = cv.getContext('2d'), img = g.createImageData(lado, lado), { media } = D.meta;
  for (let y = 0; y < lado; y++) for (let x = 0; x < lado; x++) {
    const e = (x / (lado - 1) * 2 - 1) * media, n = (1 - y / (lado - 1) * 2) * media;
    const h = altura(e, n), i = (y * lado + x) * 4;
    let r, v, a;
    if (h < 0) { const t = Math.min(1, -h / 9); r = 70 - 58 * t; v = 200 - 120 * t; a = 205 - 75 * t; }
    else {
      const luz = 0.86 + Math.max(-0.3, Math.min(0.35, (altura(e - 9, n + 9) - h) * -0.035));
      if (h < 2.4) { r = 232; v = 218; a = 184; }
      else if (h > 300) { r = 118; v = 96; a = 84; }
      else { const t = Math.min(1, h / 260); r = 86 - 30 * t; v = 140 - 38 * t; a = 70 - 20 * t; }
      r *= luz; v *= luz; a *= luz;
    }
    img.data[i] = r; img.data[i + 1] = v; img.data[i + 2] = a; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const X = e => (e / media + 1) / 2 * lado, Y = n => (1 - n / media) / 2 * lado;
  g.lineJoin = 'round';
  for (const c of D.caminos) {
    g.strokeStyle = 'rgba(255,246,225,0.9)'; g.lineWidth = Math.max(1, lado / 420);
    g.beginPath(); c.pts.forEach(([e, n], k) => k ? g.lineTo(X(e), Y(n)) : g.moveTo(X(e), Y(n))); g.stroke();
  }
  for (const p of D.piezas) {
    if (p.tipo === 'pista') { g.fillStyle = '#d9d4c8'; g.fillRect(X(p.e - 22), Y(p.n + 900), X(p.e + 22) - X(p.e - 22), Y(p.n - 900) - Y(p.n + 900)); continue; }
    const s = { ala: 3.4, villa: 2.2, horizonte: 6, restaurante: 5, lobby: 4, alberca: 4 }[p.tipo] || 2.4;
    g.fillStyle = p.tipo === 'alberca' ? '#4fd3e0' : '#fff7ea';
    g.fillRect(X(p.e) - s * lado / 1024, Y(p.n) - s * lado / 1024, 2 * s * lado / 1024, 2 * s * lado / 1024);
  }
  return { cv, X, Y, E: x => (x / lado * 2 - 1) * media, N: y => (1 - y / lado * 2) * media };
}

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
  const boton = (txt, tecla, f) => { const b = el('button', '', `${txt}${tecla && !tactil ? `<kbd>${tecla}</kbd>` : ''}`); b.onclick = e => { e.stopPropagation(); f(); b.blur(); }; botones.append(b); return b; };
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
      d.onclick = e => { e.stopPropagation(); ir(p.e, p.n, p.rumbo, p.alto); };
      caja.append(d);
      const b = el('button', '', l.nombre); b.onclick = () => ir(p.e, p.n, p.rumbo, p.alto);
      mapa.querySelector('.lista').append(b);
    });
    // Sitios de buceo y snorkel (los declara la capa del arrecife)
    for (const s of mundo.capas.arrecife?.sitios || []) {
      const d = el('b', 'pin mar', `<span>${s.nombre}</span>`);
      d.style.left = M.X(s.e) / 6.4 + '%'; d.style.top = M.Y(s.n) / 6.4 + '%';
      d.onclick = e => { e.stopPropagation(); ir(s.e, s.n, s.rumbo ?? 180); };
      caja.append(d);
      const b = el('button', 'mar', `Buceo · ${s.nombre}`); b.onclick = () => ir(s.e, s.n, s.rumbo ?? 180);
      mapa.querySelector('.lista').append(b);
    }
    caja.onclick = e => {
      const r = M.cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * 640, y = (e.clientY - r.top) / r.height * 640;
      const pe = M.E(x), pn = M.N(y);
      if (altura(pe, pn) > 0.6) ir(pe, pn, jugador.mapa.rumbo);
    };
    mini = el('canvas'); mini.width = mini.height = 176;
    mm.append(mini, el('i', 'yo'));
    mm.onclick = () => abre(mapa);
  };
  function ir(e, n, rumbo, alto) { jugador.libre = false; bVuelo.classList.remove('on'); jugador.coloca(e, n, rumbo, undefined, alto); cierra(); }

  // ── Menú del restaurante ─────────────────────────────────────────────────────────────────
  const carta = el('section', 'mapa carta oculto');
  carta.innerHTML = `<div class="hoja"><button class="cierra">×</button><h2>La carta</h2><p>Restaurante principal · La Encantada</p><div class="platos"></div></div>`;
  raiz.append(carta);
  let cartaLista = false;
  async function abreCarta() {
    if (!cartaLista) {
      cartaLista = true;
      try {
        const m = await fetch('./datos/menu.json').then(r => r.json());
        carta.querySelector('.platos').innerHTML = m.secciones.map(s => `<h3>${s.titulo}</h3>` + s.platos.map(p => `<article><b>${p.nombre}</b><span>${p.descripcion}</span></article>`).join('')).join('');
      } catch { carta.querySelector('.platos').textContent = 'La carta no está disponible en este momento.'; }
    }
    abre(carta);
  }

  // ── Ayuda / entrada ──────────────────────────────────────────────────────────────────────
  const ayuda = el('section', 'ayuda');
  let tuNombre = ''; try { tuNombre = (JSON.parse(localStorage.getItem('isla-charla') || '{}').v || '').split(' ')[0]; } catch { /* sin memoria */ }
  const hola = `<h1>${tuNombre ? 'Hola, ' + tuNombre.replace(/[<>&"]/g, '') : 'Isla La Encantada'}</h1><p class="pista">Enfrente te espera alguien del equipo de la isla: acércate y platica, escribiendo o hablando.</p>`;
  ayuda.innerHTML = tactil
    ? `<div>${hola}<p>Lado izquierdo de la pantalla: caminar.<br>Lado derecho: mirar alrededor.<br>Toca «Hablar» cuando estés junto a alguien.</p><button>Empezar a caminar</button></div>`
    : `<div>${hola}<p><kbd>↑</kbd><kbd>↓</kbd><kbd>←</kbd><kbd>→</kbd> caminar y girar <span class="opcion">(o <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd>)</span> · <kbd>Shift</kbd> correr · <kbd>Espacio</kbd> saltar<br>Ratón para mirar · <kbd>M</kbd> mapa · <kbd>F</kbd> volar · <kbd>V</kbd> verte desde otro ángulo · <kbd>E</kbd> o clic: platicar, sentarte, encender luces · en el mar: <kbd>C</kbd> bajar, <kbd>Espacio</kbd> subir · <kbd>N</kbd> sonido · <kbd>Esc</kbd> soltar el ratón</p><button>Empezar a caminar</button></div>`;
  raiz.append(ayuda);
  const entra = () => { ayuda.classList.add('oculto'); if (!tactil) mundo.renderer.domElement.requestPointerLock?.(); };
  ayuda.querySelector('button').onclick = entra;

  // ── Tarjeta del lugar cercano ────────────────────────────────────────────────────────────
  const tarjeta = el('aside', 'tarjeta oculto');
  raiz.append(tarjeta);
  let cercana = null;

  // ── Interacciones: sentarse, apagadores, abrir un cajón… lo que cada capa registre en mundo.interacciones ──
  // Las de `punto: true` son cosas chicas (capa_usos.js): se eligen con la mirada y llevan un puntito dorado encima, que en el celular también se toca.
  const pide = el('button', 'pide oculto'), punto = el('button', 'punto oculto');
  punto.setAttribute('aria-hidden', 'true'); punto.tabIndex = -1;
  raiz.append(punto, pide);
  let actual = null, esperaI = 0;
  const _pp = new mundo.THREE.Vector3(), _pd = new mundo.THREE.Vector3();
  const usa = () => {
    const yo = mundo.capas.yo;
    if (yo?.sentado && !actual) { yo.levanta(); esperaI = 0; return; }
    if (!actual) return;
    try { actual.accion(actual); } catch (err) { console.error('[interacción]', err); }
    esperaI = 0;
  };
  pide.onclick = punto.onclick = e => { e.stopPropagation(); usa(); };
  const teclea = tactil ? '' : '<kbd>E</kbd>';
  const lienzo = mundo.renderer.domElement;
  lienzo.addEventListener('mousedown', e => {
    if (jugador.desvia) return;                                                                                   // trae algo en la mano y lo está girando
    if (!document.pointerLockElement) { if (!tactil && mundo.capas.botones?.toca(e.clientX, e.clientY)) esperaI = 0; return; }      // con el ratón suelto se pica directo sobre el botón
    if (mundo.capas.botones?.cerca.length) buscaInteraccion();                                                     // picando rápido, que cuente a dónde miras AHORA
    if (actual || mundo.capas.yo?.sentado) usa();
  });
  // Con el dedo: un toque corto y quieto encima de un botón lo pica (arrastrar sigue siendo caminar o mirar)
  const dedos = new Map();
  lienzo.addEventListener('touchstart', e => { for (const t of e.changedTouches) dedos.set(t.identifier, [t.clientX, t.clientY, performance.now()]); }, { passive: true });
  lienzo.addEventListener('touchend', e => { for (const t of e.changedTouches) { const d = dedos.get(t.identifier); dedos.delete(t.identifier); if (d && performance.now() - d[2] < 350 && Math.hypot(t.clientX - d[0], t.clientY - d[1]) < 14 && mundo.capas.botones?.toca(t.clientX, t.clientY)) esperaI = 0; } });
  function buscaInteraccion() {
    const yo = jugador.mapa, r = yo.rumbo * Math.PI / 180, fx = Math.sin(r), fz = -Math.cos(r);
    let mejor = null, pm = 1e9; const tecla = mundo.capas.botones?.mira();      // un botón al que le apuntas gana siempre (objetos/capa_botones.js)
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
    if (txt && pide.dataset.t !== txt) { pide.dataset.t = txt; pide.innerHTML = teclea + txt; }
    punto.classList.toggle('oculto', !txt || !actual?.punto);
  }
  /** El puntito dorado sigue a la cosa en la pantalla. */
  function siguePunto() {
    if (!actual?.punto) return;
    _pp.copy(actual.pos).project(mundo.camara); if (_pp.z > 1 || Math.abs(_pp.x) > 1.05 || Math.abs(_pp.y) > 1.05) { punto.classList.add('oculto'); return; }
    punto.style.transform = `translate(${((_pp.x + 1) / 2 * innerWidth).toFixed(1)}px, ${((1 - _pp.y) / 2 * innerHeight).toFixed(1)}px)`;
  }

  // ── Abrir / cerrar hojas ─────────────────────────────────────────────────────────────────
  const hojas = [mapa, carta];
  function abre(h) { creaMapas(); hojas.forEach(x => x.classList.toggle('oculto', x !== h)); document.exitPointerLock?.(); }
  function cierra() { hojas.forEach(x => x.classList.add('oculto')); }
  const conCierre = h => { h.querySelector('.cierra').onclick = cierra; h.onclick = e => { if (e.target === h) cierra(); }; };
  hojas.forEach(conCierre);
  /** Una capa abre su propia hoja (la carta de bebidas) o cierra la que haya: mundo.hoja(h) · mundo.hoja(null). */
  mundo.hoja = h => { if (!h) return cierra(); if (!hojas.includes(h)) { hojas.push(h); conCierre(h); } if (!h.isConnected) raiz.append(h); abre(h); };

  boton('Mapa', 'M', () => mapa.classList.contains('oculto') ? abre(mapa) : cierra());
  boton('Hora', 'H', () => hora.classList.toggle('abierta'));
  const bVuelo = boton('Volar', 'F', () => { jugador.libre = !jugador.libre; bVuelo.classList.toggle('on', jugador.libre); if (jugador.libre) jugador.pos.y += 1.7; });
  boton('Vista', 'V', () => mundo.capas.yo?.cambiaVista?.());
  let mudo = false;
  const bSonido = boton('Sonido', 'N', () => { mudo = !mudo; mundo.capas.sonido?.silencia?.(mudo); bSonido.classList.toggle('on', !mudo); });
  bSonido.classList.add('on');
  const sel = el('select', 'calidad', ['alta', 'media', 'baja'].map(c => `<option value="${c}"${c === mundo.calidad.nombre ? ' selected' : ''}>Calidad ${c}</option>`).join(''));
  sel.onchange = () => { localStorage.setItem('isla-calidad', sel.value); const u = new URL(location.href); u.searchParams.delete('calidad'); location.href = u; };
  botones.append(sel);

  addEventListener('keydown', e => {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
    if (e.code === 'KeyM') mapa.classList.contains('oculto') ? abre(mapa) : cierra();
    else if (e.code === 'KeyH') hora.classList.toggle('abierta');
    else if (e.code === 'KeyF') bVuelo.click();
    else if (e.code === 'KeyE' && (actual || mundo.capas.yo?.sentado)) usa();
    else if (e.code === 'KeyE' && cercana?.accion === 'menu' && !jugador.libre) abreCarta();
    else if (e.code === 'KeyV') mundo.capas.yo?.cambiaVista?.();
    else if (e.code === 'KeyN') bSonido.click();
    else if (e.code === 'Escape') cierra();
    else if (e.code === 'Enter' && !ayuda.classList.contains('oculto')) entra();
  });

  let espera = 0;
  return {
    actualiza(dt) {
      if (corre) { amb.fijaHora(amb.hora + dt * 0.05); desliza.value = amb.hora < 5 ? 24 : amb.hora; salida.textContent = horaTexto(amb.hora); }
      esperaI -= dt;
      if (esperaI <= 0) { esperaI = 0.12; buscaInteraccion(); }
      siguePunto();
      espera -= dt;
      if (espera > 0) return;
      espera = 0.25;
      const yo = jugador.mapa;
      // Lugar más cercano con ficha
      let mejor = null, dm = 1e9;
      const bajo = mundo.capas.buceo?.dentro;                          // nada de lo de arriba se anuncia aquí abajo
      if (!bajo) for (const p of D.piezas) {
        const R = RADIO[p.tipo]; if (!R) continue;
        const d = Math.hypot(p.e - yo.e, p.n - yo.n) / R;
        if (d < 1 && d < dm) { dm = d; mejor = p; }
      }
      if (!bajo) for (const capa of Object.values(mundo.capas)) for (const f of capa?.fichas || []) {      // las que aporta cada capa: { e, n, radio, nombre, texto }
        const d = Math.hypot(f.e - yo.e, f.n - yo.n) / f.radio;
        if (d < 1 && d < dm) { dm = d; mejor = f; }
      }
      if (mejor !== cercana?.pieza) {
        if (mejor) {
          const [titulo, texto, accion] = mejor.texto ? [mejor.nombre, mejor.texto] : FICHAS[mejor.tipo];
          cercana = { pieza: mejor, accion };
          tarjeta.innerHTML = `<h3>${titulo || mejor.nombre || ''}</h3><p>${texto}</p>${accion === 'menu' ? `<button>Ver la carta${tactil ? '' : ' <kbd>E</kbd>'}</button>` : ''}`;
          const b = tarjeta.querySelector('button'); if (b) b.onclick = abreCarta;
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
