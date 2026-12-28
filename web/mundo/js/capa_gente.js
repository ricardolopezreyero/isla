// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de gente: 100 personas vestidas que caminan por las calles (más algunas de pie en el lobby, la
// alberca, el bar de playa y el restaurante). Los modelos (modelos/gente/p01…p14.glb) comparten esqueleto y
// traen los clips «caminar» y «quieto». Se cargan en segundo plano para no retrasar la entrada al mundo.
// Sólo se animan y dibujan las personas cercanas al caminante; las demás siguen su ruta «en papel».
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as clona } from 'three/addons/utils/SkeletonUtils.js';
import { D, altura } from './datos.js';
import { azarDe } from './flora.js';

const RUTA = './modelos/gente/';
const VER = 150, SOLTAR = 170;        // metros: a partir de dónde se dibuja / se deja de dibujar

export async function monta(mundo) {
  const total = mundo.calidad.gente;
  const rutas = (mundo.capas.caminos?.rutas || []).filter(r => !r.puente && r.largo > 90);
  if (!total || !rutas.length) return { actualiza() {} };
  const r = azarDe(4107);
  const grupo = new THREE.Group();
  grupo.name = 'gente';
  mundo.escena.add(grupo);
  const personas = [];
  let info = null;

  // Peso de cada calle: las del hotel y el eje del lobby llevan más gente
  const peso = ruta => ruta.largo * (/hotel|lobby|alas|alberca/i.test(ruta.nombre) ? 2.6 : /spa|marina|restaurante/i.test(ruta.nombre) ? 1.3 : /norte/i.test(ruta.nombre) ? 0.15 : 0.8);
  const pesos = rutas.map(peso), suma = pesos.reduce((a, b) => a + b, 0);
  const eligeRuta = () => { let k = r() * suma; for (let i = 0; i < rutas.length; i++) { k -= pesos[i]; if (k <= 0) return rutas[i]; } return rutas[0]; };

  /** Punto de una ruta a `s` metros del inicio, corrido `lado` metros a la derecha del sentido `dir`. */
  const tmp = new THREE.Vector3();
  function enRuta(ruta, s, lado, dir, o) {
    const n = ruta.pts.length - 1, f = Math.max(0, Math.min(n - 1e-4, s / ruta.largo * n)), i = f | 0, t = f - i;
    const a = ruta.pts[i], b = ruta.pts[i + 1], tx = b[0] - a[0], tn = b[1] - a[1], l = Math.hypot(tx, tn) || 1;
    const e = a[0] + tx * t + (tn / l) * lado * dir, nn = a[1] + tn * t - (tx / l) * lado * dir;
    o.pos.set(e, altura(e, nn) + 0.07, -nn);
    o.giro = Math.atan2(tx * dir, -tn * dir) + Math.PI;      // frente del modelo = +Z
  }

  // Reparto: caminantes en las calles y gente de pie en los lugares de estar
  const sitios = [];
  const local = (p, x, y) => { const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a); return [p.e + x * c + y * s, p.n - x * s + y * c]; };
  const de = tipo => D.piezas.find(p => p.tipo === tipo);
  const pie = (tipo, x, y, mira, staff = false, h = 0.6) => { const p = de(tipo); if (!p) return; const [e, n] = local(p, x, y); sitios.push({ e, n, h: p.h + h, giro: -(p.mira + mira) * Math.PI / 180 + Math.PI, staff }); };
  pie('lobby', -2, -8.6, 0, true); pie('lobby', 2.5, -8.6, 0, true); pie('lobby', -9, -1.5, 90); pie('lobby', -8, -2.5, -60); pie('lobby', 6, 12, 180);
  pie('alberca', -36.4, -2, 90, true, 0.5); pie('alberca', -30, 3, -90, false, 0.5); pie('alberca', 5, -15, 0, false, 0.5); pie('alberca', 6.2, -15.4, 140, false, 0.5); pie('alberca', -8, 17, 180, false, 0.5); pie('alberca', 30, 12, 200, false, 0.5);
  pie('club_playa', 0.8, 1.2, 0, true, 0.35); pie('club_playa', 5, 2, -110, false, 0.35); pie('club_playa', 4.6, -3, -60, false, 0.35);
  pie('restaurante', 0, -15.5, 0, true, 2.4); pie('restaurante', -12, -3.5, 20, false, 2.4); pie('restaurante', -10.8, -3.2, -40, false, 2.4); pie('restaurante', 14, -3.4, 0, false, 2.4);
  pie('horizonte', -6, 13.6, 10); pie('horizonte', -4.8, 14, -50); pie('horizonte', 26, 30, 0);
  pie('club_nautico', -3, 6, 0, false, 0.5); pie('spa', 0, -6.5, 180, true, 0.5); pie('suite', -4.9, 6.6, 0, false, 0.5);

  const nPie = Math.min(sitios.length, Math.round(total * 0.24));
  for (let i = 0; i < total; i++) {
    const o = { pos: new THREE.Vector3(), giro: 0, visible: false, obj: null, mezcla: null, quieto: i < nPie, k: i };
    if (o.quieto) { const s = sitios[i]; o.pos.set(s.e, s.h, -s.n); o.giro = s.giro; o.staff = s.staff; }
    else {
      o.ruta = eligeRuta(); o.s = r() * o.ruta.largo; o.dir = r() < 0.5 ? 1 : -1;
      o.lado = 0.55 + r() * Math.max(0.2, o.ruta.ancho / 2 - 1.0);       // cada quien por su derecha
      o.vel = 0.92 + r() * 0.22;
      // parejas: uno de cada tres camina junto al anterior
      const ant = personas[i - 1];
      if (ant && !ant.quieto && i % 3 === 1) { o.ruta = ant.ruta; o.s = ant.s + 0.25; o.dir = ant.dir; o.lado = Math.max(0.3, ant.lado - 0.72); o.vel = ant.vel; }
      enRuta(o.ruta, o.s, o.lado, o.dir, o);
    }
    personas.push(o);
  }

  // ── Carga en segundo plano ──────────────────────────────────────────────────────────────
  (async () => {
    try {
      info = await fetch(RUTA + 'gente.json').then(x => x.json());
      const baja = mundo.calidad.nombre === 'baja';
      const hues = info.personas.filter(p => p.rol !== 'staff').slice(0, baja ? 7 : 99), staff = info.personas.filter(p => p.rol === 'staff').slice(0, baja ? 1 : 9);
      // A cada persona le toca un personaje fijo (los que atienden, de uniforme)
      personas.forEach((o, i) => { const lista = o.staff && staff.length ? staff : hues; o.archivo = lista[(i * 7 + 3) % lista.length].archivo; });
      const paleta = Object.values(info.paleta);
      const cargador = new GLTFLoader();
      for (const p of [...hues, ...staff]) {
        const gltf = await cargador.loadAsync(RUTA + p.archivo);
        gltf.scene.traverse(m => {
          if (!m.isMesh) return;
          m.castShadow = true; m.frustumCulled = false;
          if (m.material.map) m.material.map.anisotropy = 4;
          m.material.envMapIntensity = 0.8;
        });
        viste({ p, gltf, paleta });
      }
    } catch (err) { console.error('[gente]', err); }
  })();

  /** Da cuerpo a las personas a las que les toca el personaje recién cargado. */
  function viste(molde) {
    const esStaff = molde.p.rol === 'staff';
    for (const o of personas) {
      if (o.obj || o.archivo !== molde.p.archivo) continue;
      const obj = clona(molde.gltf.scene);
      const rr = azarDe(900 + o.k * 31);
      obj.traverse(m => {
        if (!m.isMesh) return;
        const nombre = m.material.name;
        if (!esStaff && molde.p.tintables?.[nombre] && rr() < 0.75) {       // cada quien con su ropa
          m.material = m.material.clone();
          const claro = nombre === 'pantalon' || nombre === 'falda' ? ['#f3f0e8', '#e6dcc8', '#d2bc98', '#2b3a55', '#26262b', '#2f5f6c'] : molde.paleta;
          m.material.color.set(claro[Math.floor(rr() * claro.length)]);
        }
      });
      obj.scale.setScalar(0.96 + rr() * 0.08);
      obj.visible = false;
      o.obj = obj;
      o.mezcla = new THREE.AnimationMixer(obj);
      const clip = molde.gltf.animations.find(c => c.name === (o.quieto ? 'quieto' : 'caminar')) || molde.gltf.animations[0];
      const acc = o.mezcla.clipAction(clip);
      acc.play();
      acc.time = rr() * clip.duration;
      o.ritmo = o.quieto ? 1 : (o.vel * info.velocidad) / (molde.p.velocidad || info.velocidad);
      o.rapidez = o.quieto ? 0 : o.vel * info.velocidad;
      grupo.add(obj);
    }
  }

  return {
    personas,
    get listas() { return personas.filter(o => o.obj).length; },
    actualiza(dt) {
      const cam = mundo.camara.position;
      for (const o of personas) {
        if (!o.quieto) {
          o.s += (o.rapidez ?? 1.25) * o.dir * dt;
          if (o.s > o.ruta.largo - 2) { o.s = o.ruta.largo - 2; o.dir = -1; } else if (o.s < 2) { o.s = 2; o.dir = 1; }
        }
        if (!o.obj) continue;
        const d2 = (o.quieto ? tmp.copy(o.pos) : tmp.copy(o.pos)).distanceToSquared(cam);
        const ver = o.visible ? d2 < SOLTAR * SOLTAR : d2 < VER * VER;
        if (!o.quieto && (ver || o.visible)) enRuta(o.ruta, o.s, o.lado, o.dir, o);
        else if (!o.quieto && (o.k + (mundo.reloj.t * 2 | 0)) % 8 === 0) enRuta(o.ruta, o.s, o.lado, o.dir, o);   // de lejos, de vez en cuando
        if (ver !== o.visible) { o.visible = ver; o.obj.visible = ver; }
        if (!ver) continue;
        o.obj.position.copy(o.pos);
        // gira suave hacia su rumbo
        let dg = o.giro - o.obj.rotation.y; dg = Math.atan2(Math.sin(dg), Math.cos(dg));
        o.obj.rotation.y += dg * Math.min(1, dt * 6);
        o.mezcla.update(dt * o.ritmo);
      }
    },
  };
}
