// RLR · Isla La Encantada — Ricardo López Reyero
// Capa «yo»: el cuerpo del visitante y sus cámaras. Por omisión se mira en primera persona; con V se cambia a
// verse por detrás, de frente, de lado o desde arriba. El cuerpo vive en la capa de dibujo 1: la cámara en
// primera persona no lo ve (no estorba), pero los espejos sí. También sienta al visitante y lo pone a nadar.
//   ?yo=v56        qué cuerpo usa (de los que hace el Avatar: gente/generador.js)
//   ?vista=detras  con qué cámara empieza (primera, detras, frente, lado, arriba)
import * as THREE from 'three';
import { adelantaDetalle, moldea, TOCADOR } from './molde_gente.js';
import { dotaFino, esFino, mueveFino } from './fino.js';
import { respira } from '../nucleo/carga.js';
import { comun, cuerpoDe, generadas, suelta as suelta3D } from './generador.js';
import { afina } from './pelo_fino.js';
import { viste as vistePrendas } from './ropa.js';
import { ropaDe } from '../nucleo/closet.js';
import { lee as leeRopa } from '../nucleo/ropero.js';
import { huesosDe, posaSentado, posaRecostado, INCLINA_RECOSTADO, posaNado, altoPelvis, giraCabeza, separaBrazos, guardaPose, devuelvePose } from './pose.js';
import { anchos } from './medida.js';

export const CAPA_CUERPO = 1;
const VISTAS = ['primera', 'detras', 'frente', 'lado', 'arriba'];
const NOMBRE = { primera: 'Primera persona', detras: 'Por detrás', frente: 'De frente', lado: 'De lado', arriba: 'Desde arriba' };
const LUNA = 0.45;               // luz que un espejo le devuelve a quien se ve en él, de día (de noche, la mitad)
const ASIENTO_OJOS = 0.74;        // altura de los ojos sobre el asiento

export async function monta(mundo) {
  const { jugador, camara: cam } = mundo;
  const guarda = (k, v) => { try { localStorage.setItem(k, v); } catch { /* sin almacenamiento */ } };
  const lee = k => { try { return localStorage.getItem(k); } catch { return null; } };
  let vista = VISTAS.includes(mundo.q.get('vista')) ? mundo.q.get('vista') : (VISTAS.includes(lee('isla-vista')) ? lee('isla-vista') : 'primera');
  const pide = mundo.q.get('yo') || lee('isla-yo');

  const yo = { obj: null, huesos: null, mezcla: null, caminar: null, quieto: null, pelvis: 0.95, velocidad: 1.3 };
  let sentado = null;               // { pos, rumbo, frente, relajado, asiento, mece, k, ojos, desde }
  const parado = { k: 1, ojos: new THREE.Vector3() };          // al levantarse, la vista sube desde donde estaba
  const suave = u => u * u * (3 - 2 * u), TARDA = 0.65;        // segundos que toma sentarse
  let distancia = 3.2, aviso = null, tAviso = 0, vitrina = null;

  // El cuerpo se carga sin detener la entrada al mundo
  let turno = 0; const viste = async id => {
    const mio = ++turno, hay = await generadas(), ficha = hay.find(f => f.id === id) || hay.find(f => !f.uniforme); if (!ficha) return;      // quien traía un cuerpo de los de antes estrena uno; si el Avatar no contesta, hoy no se ve a sí mismo
    const gltf = await cuerpoDe(ficha.id); await adelantaDetalle();                                    // la trama de piel y tela, en pedacitos: de golpe congelaba la imagen
    const obj = gltf.scene, c = ficha.tintables;
    moldea(gltf, ficha, { mundo, anisotropia: 8, camisa: c.camisa, abajo: c.pantalon }); if (mundo.calidad.fino && !mundo.q.has('sinfino')) await afina(obj, { ...mundo.calidad.fino, espera: () => respira() || new Promise(r => setTimeout(r)) });
    const trae = ropaDe(ficha.id); let prendas = null; if (trae) try { prendas = await vistePrendas(obj, ficha, leeRopa(trae), { sombra: true }); prendas.pon(); } catch (err) { prendas = null; console.error('[yo] su ropa', err); }      // entra ya vestido
    obj.traverse(m => {
      m.layers.set(CAPA_CUERPO);
      if (!m.isMesh) return;
      m.frustumCulled = false;
    });
    obj.rotation.order = 'YXZ';
    obj.name = 'Yo';
    const n = { huesos: huesosDe(obj), fino: null, mezcla: new THREE.AnimationMixer(obj), caminar: null, quieto: null }; { const c = await comun(ficha.sexo); n.huesos.apoyo = c.apoyo; yo.velocidad = c.velocidad; }
    obj.traverse(m => { if (m.isSkinnedMesh && !n.fino && esFino(m.skeleton)) n.fino = dotaFino(m.skeleton); });
    const clip = k => gltf.animations.find(c => c.name === k) || gltf.animations[0];
    if (gltf.animations.length) {
      n.caminar = n.mezcla.clipAction(clip('caminar')); n.quieto = n.mezcla.clipAction(clip('quieto'));
      n.caminar.play(); n.quieto.play(); n.caminar.setEffectiveWeight(0);
      n.mezcla.update(0);
    }
    n.pelvis = altoPelvis(obj, n.huesos); await mundo.estrena(obj); if (mio !== turno) return suelta3D(obj);                    // ya se escogió otro
    const era = yo.obj; Object.assign(yo, n, { brazos: null, limpia: null, obj, ficha, prendas, trae: prendas ? trae : '' }); mundo.escena.add(obj); if (era) { mundo.escena.remove(era); suelta3D(era); } const q = ropaDe(ficha.id); if (q !== yo.trae && quiere === null) cambiaRopa(q);
  };
  /** Se cambia de ropa sin soltar el cuerpo: lo que traía se queda puesto hasta que lo nuevo está listo. Si se cambia varias veces seguidas, sólo cuenta la última. */
  let quiere = null, cambiando = null; const cambiaRopa = t => { quiere = t || ''; return cambiando ||= (async () => { try { while (yo.obj && quiere !== null && quiere !== yo.trae) { const obj = yo.obj, t = quiere; const q = t ? await vistePrendas(obj, yo.ficha, leeRopa(t), { capa: CAPA_CUERPO, sombra: true }) : null; if (q?.mallas.length) { const g = new THREE.Group(); g.add(...q.mallas); g.traverse(m => m.layers.set(CAPA_CUERPO)); await mundo.estrena(g); } if (obj !== yo.obj || quiere !== t) { q?.quita(); if (obj !== yo.obj) break; continue; } yo.prendas?.quita(); q?.pon(); yo.prendas = q; yo.trae = t; } } finally { cambiando = null; quiere = null; } })(); };
  viste(pide).catch(err => console.error('[yo] no pude cargar el cuerpo', pide, err));

  // Rótulo breve al cambiar de vista
  const ui = document.getElementById('ui');
  if (ui && !mundo.q.has('captura')) { aviso = document.createElement('div'); aviso.className = 'aviso-vista'; aviso.style.cssText = 'position:absolute;left:50%;top:84px;transform:translateX(-50%);padding:7px 16px;border-radius:999px;background:#0d1517c9;color:#fff;font:600 13px system-ui;letter-spacing:.05em;opacity:0;transition:opacity .3s;pointer-events:none'; ui.append(aviso); }

  const _f = new THREE.Vector3(), _fh = new THREE.Vector3(), _obj = new THREE.Vector3(), _pos = new THREE.Vector3(), _dir = new THREE.Vector3();
  const _rayo = new THREE.Ray(), _claro = new THREE.Vector3();

  /** Acorta la cámara si entre el cuerpo y ella hay un muro o el terreno. */
  function despeja(objetivo, deseada) {
    _dir.subVectors(deseada, objetivo);
    let d = _dir.length(); _dir.divideScalar(d || 1);
    const bvh = mundo.colisiones?.bvh;
    if (bvh) {
      _rayo.origin.copy(objetivo); _rayo.direction.copy(_dir);
      const g = bvh.raycastFirst(_rayo, THREE.DoubleSide, 0, d + 0.3);
      if (g) d = Math.max(0.5, g.distance - 0.3);
    }
    for (let k = 1; k <= 4; k++) {                                   // el terreno (lomas, taludes)
      const s = d * k / 4, y = objetivo.y + _dir.y * s, piso = mundo.altura(objetivo.x + _dir.x * s, -(objetivo.z + _dir.z * s)) + 0.25;
      if (y < piso) { d = Math.max(0.5, d * (k - 1) / 4 + 0.2); break; }
    }
    return d;
  }

  /** Qué tan lejos se puede parar la cámara para verlo de cuerpo entero ahí donde está: busca el lado más libre, lo deja en la vitrina y dice los metros. */
  function enfrente(pos) {
    const t = mundo.capas.tienda, lleno = t?.dentro ? t.libre : null; let mejor = -1;
    for (let i = 0; i < 24; i++) {
      const r = jugador.rumbo + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * Math.PI / 12, x = Math.sin(r), z = -Math.cos(r); let d = 3.1;
      for (const l of [0, -0.28, 0.28]) { _obj.set(pos.x - z * l, pos.y + 1.0, pos.z + x * l); _pos.set(_obj.x + x * 3.4, _obj.y + 0.1, _obj.z + z * 3.4); d = Math.min(d, despeja(_obj, _pos)); }
      if (lleno) d = Math.min(d, lleno(pos, x, z, d)); const k = d - Math.ceil(i / 2) * 0.025; if (k > mejor) { mejor = k; vitrina.rumbo = r; }
    }
    return mejor;
  }
  /** Entre percheros no hay lugar para verse: da unos pasos al claro más cercano. */
  function aUnClaro() {
    const p = jugador.pos, x0 = p.x, y0 = p.y, z0 = p.z; let mejor = enfrente(p), x = x0, z = z0, rumbo = vitrina.rumbo;
    for (let n = 1; n <= 4 && mejor < 2.3; n++) for (let i = 0; i < 12; i++) {
      const a = i * Math.PI / 6, px = x0 + Math.sin(a) * n * 0.7, pz = z0 + Math.cos(a) * n * 0.7, q = mundo.colisiones.empuja(px, y0 + 0.02, pz, 0.3, 1.7); if (Math.hypot(q.x - px, q.z - pz) > 0.05) continue;
      _obj.set(x0, y0 + 1, z0); _pos.set(px, y0 + 1, pz); if (despeja(_obj, _pos) < n * 0.7 - 0.05) continue;      // del otro lado de un muro no
      _claro.set(px, y0, pz); const d = enfrente(_claro) - n * 0.03; if (d > mejor) { mejor = d; x = px; z = pz; rumbo = vitrina.rumbo; }
    }
    vitrina.rumbo = rumbo; if (x !== x0 || z !== z0) jugador.coloca(x, -z, jugador.rumbo * 180 / Math.PI, y0 + 0.02);
  }

  const suelta = () => { if (sentado?.asiento) sentado.asiento.ocupado = false; };
  const api = {
    get vista() { return vista; },
    get sentado() { return !!sentado; },
    /** Dónde está sentado: { pos, rumbo (radianes), relajado } o null. Lo usan los otros visitantes para verlo ahí (social/capa_visitantes.js). */
    get asiento() { return sentado; },
    /** Dónde estaba parado antes de sentarse (o null si no está sentado): ahí vuelve si cierra la página (nucleo/sitio.js). */
    get dePie() { return sentado?.de || null; },
    get cuerpo() { return yo.obj; },
    /** Cambia de cuerpo sin salir de la isla: el de antes se queda puesto hasta que el nuevo está listo. */
    viste,
    get ficha() { return yo.ficha; }, get trae() { return yo.trae || ''; },
    /** Se pone esa ropa («arriba|abajo|pies», nucleo/ropero.js). Quien decide y guarda es nucleo/closet.js. */
    ropa: cambiaRopa,
    /** Se mira de cuerpo entero mientras escoge ropa: la cámara se para enfrente, donde haya lugar. `hueco` = { x, y, an, al }, la parte de la pantalla que la hoja deja libre (0 a 1). null: como estaba. */
    vitrina(hueco) {
      if (!hueco) { if (!vitrina) return; vitrina = null; cam.clearViewOffset(); mundo.capas.visitantes?.reacomoda?.(); return; }
      if (sentado) api.levanta(); if (!vitrina) { vitrina = { rumbo: 0, giro: 0.25, hueco, lejos: 2.4, k: 0 }; if (hueco.rumbo !== undefined) { vitrina.rumbo = hueco.rumbo; vitrina.giro = 0; } else if (enfrente(jugador.pos) < 2.3) aUnClaro(); } vitrina.hueco = hueco;
    },
    get enVitrina() { return !!vitrina; },
    giraVitrina(a) { if (vitrina) vitrina.giro += a; },
    vistas: VISTAS,
    ponVista(v) {
      if (!VISTAS.includes(v)) return;
      vista = v; guarda('isla-vista', v);
      if (aviso) { aviso.textContent = NOMBRE[v]; aviso.style.opacity = 1; tAviso = 1.6; }
    },
    cambiaVista() { api.ponVista(VISTAS[(VISTAS.indexOf(vista) + 1) % VISTAS.length]); },
    /** Sienta al visitante: `pos` es el punto del asiento donde va la cadera; `rumbo` (grados) hacia dónde mira; `relajado` 1 = recostado (camastro).
     *  `asiento` = su ficha en la capa de gente: queda ocupado mientras lo use, para que nadie se le siente encima. `mece` = 1 si se columpia (hamaca). */
    sienta(pos, rumbo = 0, relajado = 0, { asiento = null, mece = 0 } = {}) {
      if (sentado) suelta();
      const r = THREE.MathUtils.degToRad(rumbo);
      sentado = { pos: new THREE.Vector3(pos.x, pos.y, pos.z), rumbo: r, frente: new THREE.Vector3(Math.sin(r), 0, -Math.cos(r)), relajado, de: jugador.pos.clone(), asiento, mece, k: 0, t: 0, ojos: cam.position.clone(), desde: jugador.rumbo, giro: Math.atan2(Math.sin(r - jugador.rumbo), Math.cos(r - jugador.rumbo)), incl: jugador.incl };
      if (asiento) asiento.ocupado = true;
      jugador.libre = false;
    },
    levanta() {
      if (!sentado) return;
      const s = sentado; suelta(); sentado = null;
      jugador.pos.set(s.pos.x + s.frente.x * 0.55, s.pos.y + 0.3, s.pos.z + s.frente.z * 0.55);
      jugador.vel?.set(0, 0); jugador.velY = 0; parado.k = 0; parado.ojos.set(s.pos.x, s.pos.y + ASIENTO_OJOS, s.pos.z);
    },

    actualiza(dt, t) {
      if (aviso && tAviso > 0) { tAviso -= dt; if (tAviso <= 0) aviso.style.opacity = 0; }
      // Sentado: el cuerpo no se mueve del asiento; cualquier tecla de caminar lo levanta
      if (sentado) {
        const k = jugador.teclas, p = jugador.palanca, c = jugador.mando;
        if (jugador.libre || (k && ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'Space'].some(c => k.has(c))) || (p && Math.hypot(p.x, p.y) > 0.35) || Math.hypot(c.x, c.y) > 0.35 || c.sube) api.levanta();
        else {
          jugador.pos.set(sentado.pos.x, sentado.pos.y - 0.42, sentado.pos.z);
          jugador.vel?.set(0, 0); jugador.velY = 0; jugador.enSuelo = true;
          cam.position.set(sentado.pos.x, sentado.pos.y + ASIENTO_OJOS, sentado.pos.z);
          if (sentado.k < 1) {                                        // se acomoda: la vista baja y gira hacia el frente del asiento
            sentado.k = Math.min(1, sentado.k + dt / TARDA); const u = suave(sentado.k);
            cam.position.lerpVectors(sentado.ojos, cam.position, u); jugador.rumbo = sentado.desde + sentado.giro * u; jugador.incl = sentado.incl * (1 - u);
            cam.rotation.set(jugador.incl, -jugador.rumbo, 0, 'YXZ');
          } else if (sentado.mece) {                                  // la hamaca se columpia: fuerte al acostarse, luego apenas
            sentado.t += dt; const a = sentado.mece * (0.035 + 0.16 * Math.exp(-sentado.t / 9)) * Math.sin(sentado.t * 1.55);
            cam.position.x += Math.cos(sentado.rumbo) * a; cam.position.z += Math.sin(sentado.rumbo) * a; cam.position.y += a * a * 0.8;
          }
        }
      } else if (parado.k < 1) { parado.k = Math.min(1, parado.k + dt / 0.45); cam.position.lerpVectors(parado.ojos, cam.position, suave(parado.k)); }
      const volando = jugador.libre, nadando = !!jugador.nadando && !sentado;
      const sr = Math.sin(jugador.rumbo), cr = Math.cos(jugador.rumbo), ci = Math.cos(jugador.incl);
      _f.set(sr * ci, Math.sin(jugador.incl), -cr * ci); _fh.set(sr, 0, -cr);

      // Mientras se ve (en el clóset o frente al espejo) le da una luz pareja de camerino, de frente y un poco de arriba; a pleno sol casi no hace falta
      // y frente a cualquier espejo de la isla, un poco: la que la luna le devuelve a la cara
      { const u = TOCADOR.value, luna = mundo.capas.espejos?.cara, meta = vitrina ? (mundo.capas.tienda?.dentro ? 1.5 : 0.7) : luna ? luna.fuerza * LUNA * (1 - 0.5 * (mundo.amb.noche ?? 0)) : 0, r = vitrina?.hueco.espejo ? jugador.rumbo : vitrina?.rumbo; u.w += (meta - u.w) * Math.min(1, dt * 5); if (!vitrina && luna?.fuerza) { u.x = luna.x; u.y = 0.25; u.z = luna.z; } if (vitrina) { u.x = Math.sin(r); u.y = 0.45; u.z = -Math.cos(r); } }
      // ── El cuerpo ──
      const o = yo.obj;
      if (o) {
        o.visible = !volando || !!vitrina;
        const v = jugador.vel ? jugador.vel.length() : 0;
        if (yo.caminar) {
          const anda = sentado ? 0 : nadando ? 1 : THREE.MathUtils.clamp(v / 0.5, 0, 1);
          const w = yo.caminar.getEffectiveWeight() + (anda - yo.caminar.getEffectiveWeight()) * Math.min(1, dt * 8);
          yo.caminar.setEffectiveWeight(w); yo.quieto.setEffectiveWeight(1 - w);
          yo.caminar.timeScale = nadando ? 1.5 : THREE.MathUtils.clamp(v / yo.velocidad, 0.5, 2.3);
          const B = yo.brazos ||= ['brazo_i', 'brazo_d', 'cuello', 'cabeza'].map(k => yo.huesos[k]).filter(Boolean); if (yo.limpia) devuelvePose(B, yo.limpia); else yo.limpia = new Float32Array(B.length * 4 + 3);      // el clip sigue desde su pose
          yo.mezcla.update(dt); guardaPose(B, yo.limpia);
        }
        if (yo.anchosDe !== (yo.prendas || o)) { const l = []; o.traverse(m => l.push(m)); yo.anchos = anchos(l); yo.anchosDe = yo.prendas || o; } yo.huesos.falda = yo.anchos.falda;      // se mide al cambiarse, aunque ya esté sentada
        if (sentado) {
          if (sentado.relajado >= 1) {                                // camastro: el cuerpo entero se recuesta
            const q = INCLINA_RECOSTADO, atras = yo.pelvis * Math.sin(-q);
            o.position.set(sentado.pos.x + sentado.frente.x * atras, sentado.pos.y + 0.10 - yo.pelvis * Math.cos(q), sentado.pos.z + sentado.frente.z * atras);
            o.rotation.set(q, Math.PI - sentado.rumbo, 0);
            posaRecostado(yo.huesos, sentado.frente);
          } else {
            o.position.set(sentado.pos.x, sentado.pos.y + 0.10 - yo.pelvis, sentado.pos.z);
            o.rotation.set(0, Math.PI - sentado.rumbo, 0);
            posaSentado(yo.huesos, sentado.frente, 1, sentado.relajado);
          }
        } else if (nadando) {
          const hondo = jugador.sumergido ? jugador.incl : 0;
          o.position.set(jugador.pos.x - _fh.x * 0.95, cam.position.y - 0.28 - (jugador.sumergido ? 0.1 : 0), jugador.pos.z - _fh.z * 0.95);
          o.rotation.set(1.42 - hondo, Math.PI - jugador.rumbo, 0);
          posaNado(yo.huesos, _fh, t, 1);
        } else {
          o.position.copy(jugador.pos);
          o.rotation.set(0, Math.PI - (vitrina ? (vitrina.hueco.espejo ? jugador.rumbo - 0.25 : vitrina.rumbo) + vitrina.giro : jugador.rumbo), 0);
        }
        if (!sentado && !nadando) {
          separaBrazos(o, yo.huesos, yo.anchos);
          if (vitrina) { const g = Math.PI - vitrina.rumbo - o.rotation.y, a = Math.atan2(Math.sin(g), Math.cos(g)); yo.voltea = (yo.voltea || 0) + ((Math.abs(a) < 1.5 ? THREE.MathUtils.clamp(a, -0.9, 0.9) * 0.75 : 0) - (yo.voltea || 0)) * Math.min(1, dt * 6); giraCabeza(yo.huesos, yo.voltea); } else yo.voltea = 0;      // mientras escoge ropa, voltea hacia quien la ve (la cámara todavía no se acomoda en este cuadro: se usa el rumbo de la vitrina)
        }
        if (o.cara) o.cara.fija = !!vitrina;
        yo.modo = sentado ? 'sentado' : 'pie'; mueveFino(yo, dt);
      }

      // ── La cámara ──
      const tercera = vista !== 'primera' && !volando && !mundo.capas.buceo?.dentro;      // bajo la piedra no cabe la cámara de atrás
      if (tercera) cam.layers.enable(CAPA_CUERPO); else cam.layers.disable(CAPA_CUERPO);
      if (vitrina && !nadando) {                                      // de cuerpo entero, en el hueco que deja la hoja
        const h = vitrina.hueco, W = innerWidth, H = innerHeight; cam.setViewOffset(W, H, W * (0.5 - h.x - h.an / 2), H * (0.5 - h.y - h.al / 2), W, H);
        if (h.espejo) {      // parado frente al espejo: se ve en él, completo y al centro del hueco
          const lejos = 3.8, k = Math.max(1, 2.05 / (2 * lejos * Math.tan(cam.fov * Math.PI / 360) * h.al), 0.9 / (2 * lejos * Math.tan(cam.fov * Math.PI / 360) * cam.aspect * h.an));
          cam.setViewOffset(W, H, W * (0.5 - (h.x + h.an / 2) * k), H * (0.5 - (h.y + h.al / 2) * k), W * k, H * k);
          cam.layers.disable(CAPA_CUERPO); cam.position.set(jugador.pos.x, jugador.pos.y + 1.42, jugador.pos.z); cam.rotation.set(-0.13, -jugador.rumbo, 0, 'YXZ'); return;
        }
        const tan = Math.tan(cam.fov * Math.PI / 360), pide = Math.max(1.02 / (tan * h.al), 0.52 / (tan * cam.aspect * h.an)); cam.layers.enable(CAPA_CUERPO);
        _obj.copy(jugador.pos); _obj.y += 0.93; _pos.set(_obj.x + Math.sin(vitrina.rumbo) * pide, _obj.y + 0.14, _obj.z - Math.cos(vitrina.rumbo) * pide); let d = despeja(_obj, _pos); const t = mundo.capas.tienda; if (t?.dentro) d = t.libre(jugador.pos, Math.sin(vitrina.rumbo), -Math.cos(vitrina.rumbo), d, false); vitrina.lejos += (Math.min(d, pide) - vitrina.lejos) * Math.min(1, dt * 6);
        _dir.subVectors(_pos, _obj).normalize(); cam.position.copy(_obj).addScaledVector(_dir, vitrina.lejos); cam.lookAt(_obj); return;
      }
      if (!tercera) return;
      _obj.copy(cam.position); _obj.y -= sentado ? 0.05 : 0.12;       // a la altura del cuello
      let lejos = 3.2;
      if (vista === 'detras') { _pos.copy(_obj).addScaledVector(_f, -3.2); _pos.y += 0.35; }
      else if (vista === 'frente') { _pos.copy(_obj).addScaledVector(_fh, 2.7); _pos.y += 0.05 - Math.sin(jugador.incl) * 1.2; lejos = 2.7; }
      else if (vista === 'lado') { _pos.set(_obj.x + cr * 3.0, _obj.y + 0.1 - Math.sin(jugador.incl) * 1.2, _obj.z + sr * 3.0); lejos = 3.0; }
      else { _pos.copy(_obj).addScaledVector(_fh, -2.6); _pos.y += 8.5; lejos = 9; }
      const d = despeja(_obj, _pos);
      distancia += (Math.min(d, lejos + 0.5) - distancia) * Math.min(1, dt * (d < distancia ? 30 : 4));
      _dir.subVectors(_pos, _obj).normalize();
      cam.position.copy(_obj).addScaledVector(_dir, distancia); if (jugador.seco && cam.position.y < 0.12) cam.position.y = 0.12;      // en un cuarto más abajo que el mar, la cámara no se agacha hasta donde empieza el agua
      if (vista === 'detras') cam.rotation.set(jugador.incl, -jugador.rumbo, 0, 'YXZ');
      else cam.lookAt(_obj);
    },
  };
  return api;
}
