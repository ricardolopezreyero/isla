// RLR · Isla La Encantada — Ricardo López Reyero
// La isla en 3D de la portada: el mismo relieve del mundo (mundo/datos/alturas.bin) vestido con fotos del mundo tomadas desde
// arriba (img/isla-arriba.webp el color, img/isla-bulto.webp cuánto sobresalen árboles y edificios; las hace
// herramientas/maqueta.cjs). Gira sola; se gira con el dedo o el ratón, y al tocar un lugar se acerca y enseña cómo se ve por
// dentro, con el botón para aparecer ahí. Se carga hasta que la sección está por verse, y deja de dibujar si no se ve.
//   monta(contenedor)   el contenedor trae dentro .mq-foto (lo que se ve mientras carga o si no hay 3D)
import * as THREE from 'three';
import { cargaDatos, D, altura } from '/mundo/js/nucleo/datos.js';
import { LUGARES } from '/mundo/js/nucleo/lugares.js';

const MEDIA = 2600, ALZA = 1.25;                 // media isla fotografiada (m) y cuánto se exagera la altura para que se lea de lejos
const SE_VEN = { lobby: 'img/mundo-lobby.jpg', suite: 'img/mundo-suite.jpg', spa: 'img/mundo-spa.jpg', marina: 'img/mundo-marina.jpg', mirador: 'img/mundo-mirador.jpg', pista: 'img/mundo-pista.jpg', playa: 'img/mundo-playa.jpg', restaurante: 'img/mundo-restaurante.jpg', horizonte: 'img/mundo-horizonte-noche.jpg', villa: 'img/mundo-villa-noche.jpg', alberca: 'img/mundo-gente.jpg' };
const FRASE = { alberca: 'La alberca principal, con el volcán de fondo', lobby: 'La recepción del hotel de 800 habitaciones', playa: 'Palapas, camastros y arena blanca', suite: 'La suite más grande del hotel', restaurante: 'La carta completa, frente al mar', horizonte: 'La villa más especial de la isla', villa: 'Una de las 80 villas de ultra lujo', spa: 'Masajes y cabinas entre jardines', marina: 'Veleros, yates y el club náutico', pista: 'La pista donde aterrizas', mirador: 'La orilla del cráter' };

const imagen = url => new Promise((si, no) => new THREE.TextureLoader().load(url, si, undefined, no));
const el = (t, c, txt) => { const x = document.createElement(t); if (c) x.className = c; if (txt) x.textContent = txt; return x; };

export async function monta(caja) {
  const [, color, bulto] = await Promise.all([cargaDatos('/mundo/datos/'), imagen('/img/isla-arriba.webp'), imagen('/img/isla-bulto.webp')]);
  const chico = matchMedia('(pointer: coarse)').matches || innerWidth < 760, quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' }); r.setPixelRatio(Math.min(devicePixelRatio, chico ? 1.75 : 2));
  const lienzo = r.domElement; lienzo.className = 'mq-lienzo'; lienzo.setAttribute('aria-label', 'Modelo en 3D de la isla. Arrastra para girarla.');
  const escena = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 50, 20000);
  color.colorSpace = THREE.SRGBColorSpace; color.anisotropy = Math.min(8, r.capabilities.getMaxAnisotropy());

  // ── El relieve: suelo + lo que sobresale ──
  const cv = document.createElement('canvas'); cv.width = cv.height = 1024; const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(bulto.image, 0, 0, 1024, 1024); const B = g.getImageData(0, 0, 1024, 1024).data;
  const N = chico ? 300 : 560, pos = new Float32Array((N + 1) ** 2 * 3), uv = new Float32Array((N + 1) ** 2 * 2), hondo = new Float32Array((N + 1) ** 2), ix = new Uint32Array(N * N * 6);
  for (let i = 0, p = 0; i <= N; i++) for (let j = 0; j <= N; j++, p++) {
    const u = j / N, v = i / N, e = (u * 2 - 1) * MEDIA, n = (1 - v * 2) * MEDIA, h = altura(e, n), b = B[(Math.min(1023, v * 1024 | 0) * 1024 + Math.min(1023, u * 1024 | 0)) * 4] / 255 * 45;
    pos[p * 3] = e; pos[p * 3 + 1] = (Math.max(0, h) + (h > -3 ? b : 0)) * ALZA; pos[p * 3 + 2] = -n; uv[p * 2] = u; uv[p * 2 + 1] = 1 - v; hondo[p] = h;
  }
  for (let i = 0, k = 0; i < N; i++) for (let j = 0; j < N; j++) { const a = i * (N + 1) + j, c = a + N + 1; ix[k++] = a; ix[k++] = c; ix[k++] = a + 1; ix[k++] = a + 1; ix[k++] = c; ix[k++] = c + 1; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setAttribute('hondo', new THREE.BufferAttribute(hondo, 1)); geo.setIndex(new THREE.BufferAttribute(ix, 1)); geo.computeVertexNormals();
  const uT = { value: 0 };
  // La foto ya trae su luz; aquí sólo se agrega un poco de volumen, el brillo del sol en el mar y la orilla que se desvanece en el fondo
  const mat = new THREE.ShaderMaterial({ transparent: true, uniforms: { t: { value: color }, uT, uSol: { value: new THREE.Vector3(-0.55, 0.62, 0.42).normalize() }, uR: { value: MEDIA } },
    vertexShader: 'attribute float hondo; varying vec2 vU; varying vec3 vN, vP; varying float vH; void main(){ vU = uv; vN = normal; vP = position; vH = hondo; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: `uniform sampler2D t; uniform float uT, uR; uniform vec3 uSol; varying vec2 vU; varying vec3 vN, vP; varying float vH;
      void main(){
        vec3 c = texture2D(t, vU).rgb, N = normalize(vN); float mar = smoothstep(.5, -2., vH);
        c *= mix(.95 + .85 * max(dot(N, uSol), 0.), 1.5, mar); c += mar * vec3(.0, .035, .055);
        vec3 V = normalize(cameraPosition - vP), O = normalize(vec3(sin(vP.x * .021 + uT * .7) * .05 + sin(vP.z * .047 - uT) * .035, 1., cos(vP.z * .025 + uT * .6) * .05 + sin((vP.x + vP.z) * .038 + uT * 1.2) * .035));
        c += mar * vec3(1., .93, .8) * pow(max(dot(reflect(-uSol, O), V), 0.), 90.) * .55;
        float a = 1. - smoothstep(uR * .84, uR * .99, length(vP.xz));
        gl_FragColor = vec4(c, a);
        #include <colorspace_fragment>
      }` });
  escena.add(new THREE.Mesh(geo, mat));

  // ── Los lugares ──
  const capa = el('div', 'mq-pines'), ficha = el('div', 'mq-ficha'), pines = []; ficha.hidden = true;
  for (const l of LUGARES) {
    if (l.secreto || l.id === 'llegada') continue;
    const p = l.punto(), b = el('button', 'mq-pin'); b.type = 'button'; b.append(el('i'), el('span', '', l.nombre)); b.onclick = () => (activo === l.id ? suelta() : ve(l.id)); capa.append(b);
    pines.push({ l, b, v: new THREE.Vector3(p.e, (Math.max(0, altura(p.e, p.n)) + 34) * ALZA, -p.n) });
  }
  caja.append(lienzo, capa, ficha); caja.classList.add('lista');

  // ── La mirada: gira alrededor de un punto ──
  const centro = new THREE.Vector3(0, 60, 0), meta = { c: new THREE.Vector3(0, 60, 0), d: 1, giro: 0.5, alto: 0.62 }, va = { d: 1.25, giro: 0.1, alto: 0.8, x: 0, y: 0 };
  let activo = null, dedo = null, movido = 0, ancho = 1, altoPx = 1, visible = false, ant = 0, suelto = 0, base = 7600;
  function ve(id) {
    const p = pines.find(x => x.l.id === id); if (!p) return; activo = id; meta.c.copy(p.v).setY(p.v.y * 0.7); meta.d = 0.26; meta.alto = 0.5;
    for (const q of pines) q.b.classList.toggle('on', q === p);
    ficha.textContent = ''; const f = SE_VEN[id]; if (f) { const i = el('img'); i.src = f; i.alt = p.l.nombre + ', por dentro del mundo'; ficha.append(i); }
    const a = el('a', 'boton', 'Aparecer aquí'), x = el('button', 'mq-x', '×'); a.href = '/mundo/?lugar=' + id; x.type = 'button'; x.setAttribute('aria-label', 'Ver toda la isla'); x.onclick = suelta;
    ficha.append(el('b', '', p.l.nombre), el('p', '', FRASE[id] || ''), a, x); ficha.hidden = false;
  }
  function suelta() { activo = null; meta.c.set(0, 60, 0); meta.d = 1; meta.alto = 0.62; ficha.hidden = true; for (const q of pines) q.b.classList.remove('on'); }
  lienzo.addEventListener('pointerdown', e => { dedo = { x: e.clientX, y: e.clientY }; movido = 0; });
  addEventListener('pointermove', e => { if (!dedo) return; const dx = e.clientX - dedo.x, dy = e.clientY - dedo.y; dedo.x = e.clientX; dedo.y = e.clientY; movido += Math.abs(dx) + Math.abs(dy); meta.giro -= dx * 0.006; if (e.pointerType === 'mouse') meta.alto = Math.min(1.35, Math.max(0.22, meta.alto + dy * 0.004)); suelto = 0; });
  for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => { if (dedo && movido < 5 && activo) suelta(); dedo = null; });
  const mide = () => { ancho = caja.clientWidth; altoPx = caja.clientHeight; r.setSize(ancho, altoPx, false); cam.aspect = ancho / altoPx; cam.updateProjectionMatrix(); base = 6900 * Math.max(1, 1.4 / cam.aspect); };
  new ResizeObserver(mide).observe(caja); mide();

  const _v = new THREE.Vector3(); let cadaTanto = 0;
  /** Si dos nombres se enciman, se lee el de adelante y del otro queda el punto (aparece al acercarse o al pasar el ratón). */
  function acomoda() {
    pines.sort((a, b) => (b.l.id === activo) - (a.l.id === activo) || (b.y || 0) - (a.y || 0));
    for (let i = 0; i < pines.length; i++) { const p = pines[i]; p.w ||= p.b.offsetWidth; p.solo = false; for (let j = 0; j < i && !p.solo; j++) { const q = pines[j]; if (!q.solo && Math.abs(p.x - q.x) < (p.w + q.w) / 2 && Math.abs(p.y - q.y) < 30) p.solo = true; } p.b.classList.toggle('solo', p.solo); }
  }
  function cuadro(ms) {
    if (!visible) return; requestAnimationFrame(cuadro);
    const dt = Math.min(0.05, (ms - ant) / 1000 || 0.016); ant = ms; uT.value += dt; suelto += dt;
    if (!dedo && !quieto && suelto > 1.2) meta.giro += dt * (activo ? 0.05 : 0.075);
    const k = 1 - Math.exp(-dt * 3.2); centro.lerp(meta.c, k); va.d += (meta.d - va.d) * k; va.giro += (meta.giro - va.giro) * (1 - Math.exp(-dt * 9)); va.alto += (meta.alto - va.alto) * k;
    va.x += ((activo && ancho > 700 ? 0.14 : 0) - va.x) * k; va.y += ((activo && ancho <= 700 ? 0.27 : 0) - va.y) * k; cam.setViewOffset(ancho, altoPx, ancho * va.x, altoPx * va.y, ancho, altoPx);      // deja libre el lugar de la ficha
    const d = base * va.d; cam.position.set(centro.x + Math.sin(va.giro) * Math.cos(va.alto) * d, centro.y + Math.sin(va.alto) * d, centro.z + Math.cos(va.giro) * Math.cos(va.alto) * d); cam.lookAt(centro);
    r.render(escena, cam);
    if ((cadaTanto = (cadaTanto + 1) % 12) === 0) acomoda();
    for (const p of pines) { _v.copy(p.v).project(cam); p.x = (_v.x * 0.5 + 0.5) * ancho; p.y = (-_v.y * 0.5 + 0.5) * altoPx; p.b.style.transform = `translate(-50%, -100%) translate(${p.x.toFixed(1)}px, ${p.y.toFixed(1)}px)`; p.b.style.zIndex = 900 - (_v.z * 900 | 0) + (p.l.id === activo ? 900 : 0); }
  }
  new IntersectionObserver(([x]) => { const antes = visible; visible = x.isIntersecting; if (visible && !antes) requestAnimationFrame(t => { ant = t; cuadro(t); }); }, { rootMargin: '80px' }).observe(caja);
  return { ve, suelta };
}
