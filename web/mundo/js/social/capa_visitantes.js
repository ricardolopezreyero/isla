// RLR · Isla La Encantada — Ricardo López Reyero
// Capa «visitantes»: las personas de verdad que andan en la isla al mismo tiempo que tú. Se ven con el avatar que cada quien eligió, con su nombre arriba, caminan,
// nadan y se sientan donde ellas lo hacen; y si están en tu plática, les sale en una burbuja lo que te escriben y mueven la boca al decirlo.
//   · El cuerpo lo presta la capa de gente (gente.visita): son los mismos cuerpos y no cuestan ni un dibujo más.
//   · Dónde está cada quien llega por la plaza (linea.js). Cada aparato manda lo suyo sólo cuando cambia de rumbo o de paso; entre aviso y aviso se adivina.
//   · Con quién se platica y qué se puede leer lo decide platica.js; la ventana es chat.js.
//   mundo.capas.visitantes = { p (el cerebro), chat, llavero, vecino, pide(id), entra() }
// ?plaza=0 no se conecta. Las capturas y las pruebas sin botones tampoco (a menos que traigan ?plaza=1).
import * as THREE from 'three';
import { creaPlatica, esHab } from './platica.js';
import { cara, creaChat, nombres, porque } from './chat.js';
import { abreLlavero } from './llavero.js';
import { apiCruda, enchufa } from '../nucleo/red.js';
import { animado } from './animados.js';
import { gustos } from '../nucleo/gustos.js';
import { queAcepto } from '../nucleo/acuerdo.js';
import { misGif } from './paletas.js';
import { gesto } from '../gente/molde_gente.js';
import { haz } from '../gente/gestos.js';
import { ropaDe, ropaPara } from '../nucleo/closet.js';
import { sexoDe } from '../nucleo/ropero.js';

const _RLR = 'Ricardo López Reyero', PIE = 0, CAMINA = 1, NADA = 2, SENTADO = 3, VUELA = 4, BUCEA = 5, RECOSTADO = 6;
const ADIVINA = 4, NOMBRE_A = 32, ROTULOS = 24, PIDE_A = 3.4, AIRE = 0.72;      // segundos que se le sigue la caminata sin saber de alguien · metros a los que se lee su nombre · cuántos nombres a la vez · desde dónde se le habla · lo menos que quedan dos cuerpos
const vuelta = a => Math.atan2(Math.sin(a), Math.cos(a));

export async function monta(mundo) {
  const { q, jugador } = mundo, quiere = q.get('plaza'); if (quiere === '0' || (quiere !== '1' && (q.has('captura') || q.get('ui') === '0')) || !globalThis.crypto?.subtle) return { actualiza() {} };
  const lee = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const miNombre = () => { const g = gustos.lee('nombre', ''); if (g) return g; try { return (JSON.parse(lee('isla-charla') || '{}').v || '').split(' ')[0] || 'Visitante'; } catch { return 'Visitante'; } };
  const pon = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* sin memoria */ } };
  let deHoy = q.get('yo'); const miAvatar = () => deHoy || lee('isla-yo') || 'v51';
  const llavero = await abreLlavero(), gente = () => mundo.capas.gente;
  /** Un habitante de la isla como si fuera uno más de la plática: su nombre, su oficio y la cara que trae hoy. */
  const habitante = id => { const n = +id.slice(4), h = gente()?.censo?.get(n); return h ? { nombre: `${h.nombre} ${h.apellidos.split(' ')[0]}`, oficio: h.oficio, avatar: gente().porId.get(n)?.archivo || '' } : null; };

  // ── Dónde estoy yo ──
  const mia = [0, 0, 0, 0, 0, 0], dicha = [0, 0, 0, 0, 0, -1]; let tDicha = -9; const respaldadas = new Set();
  function leeMia() {
    const a = mundo.capas.yo?.asiento, j = jugador;
    if (a) { mia[0] = a.pos.x; mia[1] = a.pos.y; mia[2] = a.pos.z; mia[3] = Math.PI - a.rumbo; mia[4] = 0; mia[5] = a.relajado >= 1 ? RECOSTADO : SENTADO; return mia; }
    const v = Math.hypot(j.vel.x, j.vel.y), va = v > 0.15 && !j.libre; mia[0] = j.pos.x; mia[1] = j.nadando ? j.pos.y + j.ojos - 0.28 : j.pos.y; mia[2] = j.pos.z; mia[3] = va ? Math.atan2(j.vel.x, j.vel.y) : vuelta(Math.PI - j.rumbo); mia[4] = va ? v : 0;
    mia[5] = j.libre ? VUELA : j.nadando ? (j.sumergido ? BUCEA : NADA) : va ? CAMINA : PIE; return mia;
  }
  /** ¿Vale la pena avisar? Sólo si lo que los demás están adivinando ya no es cierto. */
  function avisa(t) {
    leeMia(); const pasa = t - tDicha, solo = !p.aqui.size, lejos = Math.hypot(mia[0] - dicha[0], mia[2] - dicha[2]);
    if (solo) { if (pasa < 1.5 || (lejos < 6 && mia[5] === dicha[5])) return; }
    else {
      if (pasa < (p.cuantos > 20 ? 0.5 : 0.2)) return; const s = Math.min(pasa, ADIVINA), x = dicha[0] + Math.sin(dicha[3]) * dicha[4] * s, z = dicha[2] + Math.cos(dicha[3]) * dicha[4] * s;
      if (Math.hypot(mia[0] - x, mia[2] - z) < 0.35 && Math.abs(mia[1] - dicha[1]) < 0.25 && Math.abs(vuelta(mia[3] - dicha[3])) < 0.2 && mia[5] === dicha[5] && (mia[4] < 0.1 || pasa < 3)) return;
    }
    for (let i = 0; i < 6; i++) dicha[i] = Math.round(mia[i] * 100) / 100; tDicha = t; p.mueve(dicha);
  }

  // ── El cerebro y la ventana ──
  let chat = null; const dentro = new Map();                                // id → { v, o, … } los que se ven
  const p = creaPlatica({ enchufa: () => enchufa('/api/plaza'), api: apiCruda, llavero, habitante, de: () => q.get('de') || lee('isla-de') || '', avatar: miAvatar, nombre: miNombre, pase: () => lee('ct_sesion') || '', acepto: queAcepto, pos: () => leeMia().slice(),
    alCambiar(que) { if (que === 'olvidada') return void adios(); if (que === 'gente' || que === 'dentro') acomoda(); if (que === 'dentro') { mundo.closet?.entra(); const k = llavero.actual.kid; if (!respaldadas.has(k)) { respaldadas.add(k); p.respalda().catch(() => respaldadas.delete(k)); } if (p.yo.nombre) gustos.pon('nombre', p.yo.nombre); antes = null; tDicha = -9; } if ((que === 'muchos-avatares' || que === 'perfil') && antes) { viste(antes); antes = null; } if ((que === 'dentro' || que === 'perfiles') && p.yo) { recuerda(); mundo.ajustes?.refresca(); } if (que === 'corro') marca(); if (que === 'solicitud' && p.solicitudes.size) mundo.control?.vibra(); chat?.cambio(que); },
    alOir(m, grupo) { if (grupo === p.ahora) habla(dentro.get(m.de), m); chat.oye(m, grupo); } });
  /** Borró todo lo suyo (aquí o en otra ventana): se vacía también este navegador y se vuelve a la portada. La sesión de la casa no es de la isla: ésa se queda. */
  async function adios() {
    await Promise.allSettled([llavero.vacia(), misGif.vacia()]); 
    try { for (const k of Object.keys(localStorage)) if (/^isla[-.]/.test(k)) pon(k, null); sessionStorage.setItem('isla-adios', '1'); } catch { /* sin memoria */ } location.replace('/');      // la portada vuelve a barrer: al cerrarse, la isla todavía apunta dónde andabas
  }
  // ── Mis avatares: cada uno con su cuerpo, su nombre y sus pláticas ──
  let antes = null; const viste = ({ avatar, nombre, ropa = '' }) => { deHoy = null; ropaPara(avatar, ropa); mundo.closet?.otro(); pon('isla-yo', avatar); if (nombre) gustos.pon('nombre', nombre); mundo.capas.yo?.viste?.(avatar).catch(err => console.error('[yo]', err)); };
  /** La puerta (la portada) no entra a la plaza: con esto sabe qué avatares hay para ofrecerlos. `de`: de qué cuenta son. */
  const cuenta = () => { try { return JSON.parse(atob(lee('ct_sesion').split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).sub || ''; } catch { return ''; } };
  const recuerda = () => pon('isla-avatares', JSON.stringify({ de: cuenta(), yo: p.yo.id, lista: p.perfiles.map(({ id, nombre, avatar, primero, ropa }) => ({ id, nombre, avatar, primero, ropa })) }));
  const avatares = {
    async usa(id) { const x = p.perfiles.find(y => y.id === id); if (!x || p.yo?.id === id) return; antes = { avatar: miAvatar(), nombre: p.yo?.nombre, ropa: ropaDe(miAvatar()) }; viste(x); await p.usa(id); },
    async estrena(quien) { antes = { avatar: miAvatar(), nombre: p.yo?.nombre, ropa: ropaDe(miAvatar()) }; viste(quien); await p.estrena(quien); },
    async cambia(avatar) { const de = miAvatar(); viste({ avatar, ropa: sexoDe(de) === sexoDe(avatar) ? ropaDe(de) : '' }); await p.cuerpo(avatar); },      // del mismo cuerpo, se queda con lo que traía
  };
  /** Lo que se escogió en la portada antes de entrar: con cuál avatar, o que estrena uno. */
  async function llega() {
    const usa = lee('isla-usa'), nuevo = lee('isla-estrena'); pon('isla-usa', null); pon('isla-estrena', null);
    if (nuevo) { antes = { avatar: miAvatar(), nombre: p.yo?.nombre }; return p.estrena({ nombre: nuevo.slice(0, 20), avatar: miAvatar() }); }
    if (usa) await llavero.elige(usa === 'primero' ? null : usa); return p.entra();
  }
  const pide = id => p.pide(id).then(r => { if (r.estado === 'pedido') chat.dice(`Le preguntamos a ${p.gente.get(id)?.nombre}. Si dice que sí, se abre la plática.`, p.gente.get(id)); }).catch(err => chat.dice(porque(err)));
  const metros = v => Math.hypot(v.pos[0] - jugador.pos.x, v.pos[2] - jugador.pos.z);
  chat = creaChat({ p, mundo, dondeEsta: metros, alPedir: Object.assign(pide, { codigo: () => mundo.ajustes?.abre('codigo') }) });
  gente()?.alCenso?.(() => { for (const s of p.salas.values()) for (const h of s.con) if (esHab(h)) p.nombraHab(h); chat?.pinta(); });

  // ── Los demás ──
  const letreros = document.createElement('div'); letreros.className = 'pl-letreros'; chat.raiz.prepend(letreros);
  function acomoda() {
    for (const [id, x] of dentro) if (!p.aqui.has(id)) { if (x.o) gente()?.despide?.(x.o); x.e.remove(); dentro.delete(id); }
    for (const [id, v] of p.aqui) {
      let x = dentro.get(id);
      if (!x) { const e = document.createElement('div'), b = document.createElement('p'), n = document.createElement('div'); e.className = 'pl-letrero'; b.className = 'pl-burbuja oculto'; n.className = 'pl-nombre'; e.style.visibility = 'hidden'; e.append(b, n); letreros.append(e); dentro.set(id, x = { v, o: null, e, b, n, escrito: '', pos: new THREE.Vector3(v.pos[0], v.pos[1], v.pos[2]), visto: -1, d: 999, boca: 0, muestra: 0, avatar: '' }); }
      x.v = v; const g = p.gente.get(id); if (x.o && g.avatar !== x.avatar) { gente().despide(x.o); x.o = null; }
      if (!x.o) { x.o = gente()?.visita?.(g.avatar, v.ropa) || null; x.avatar = g.avatar; x.ropa = v.ropa; if (x.o) x.o.pos.copy(x.pos); } else if (x.ropa !== v.ropa) gente().viste(x.o, x.ropa = v.ropa);
    }
    marca();
  }
  /** En el celular la ventana tapa media pantalla: el mundo se sube para que la cara de quien te habla quede a la vista. */
  let sube = 0;
  function acomodaVista() { const angosta = chat.abierto && innerWidth <= 640, q = angosta ? innerHeight - chat.panel.offsetTop : 0; piso = angosta ? chat.panel.offsetTop - 6 : 1e9; if (q === sube) return; sube = q; if (q) mundo.camara.setViewOffset(innerWidth, innerHeight, 0, q / 2, innerWidth, innerHeight); else mundo.camara.clearViewOffset(); }
  /** Con quién se platica: voltean a verte (si son pocos, de cuerpo entero). */
  function marca() { const pocos = p.con.length <= 3; for (const [id, x] of dentro) if (x.o) { const mio = p.con.includes(id); x.o.mira = mio; x.o.atento = mio && pocos; } }
  function habla(x, m) {
    if (!x || (m.reaccion && !m.reaccion.e)) return; const txt = m.reaccion?.e || m.texto || (m.audio ? 'Te mandó un audio' : m.fotos?.length === 1 && m.fotos[0].anima ? 'Te mandó un GIF' : m.fotos?.length > 1 ? `Te mandó ${m.fotos.length} fotos` : 'Te mandó una foto'), s = m.audio && gustos.lee('oye', true) ? Math.min(60, m.audio.dura || 2) : Math.min(14, 0.6 + txt.length * 0.062);
    const an = m.animado && animado(m.animado), solo = an || m.reaccion; x.b.textContent = an ? '' : txt; if (an) x.b.append(an); x.b.classList.toggle('grande', !!solo); x.b.classList.remove('oculto'); x.boca = !solo && (m.texto || m.audio) ? s : 0; x.muestra = Math.max(4, s + 2.2);
    if (x.o?.obj && x.o.modo === 'acompana' && !x.o.anda && x.d < 20) haz(x.o, /jaja|jeje/i.test(txt) ? 'rie' : /^\W*(hola|adi[oó]s|buen[oa]s)/i.test(txt) ? 'saluda' : MANOS[turno++ % MANOS.length]);
  }

  // ── Hablarle a quien se tiene enfrente ──
  const toque = { pos: new THREE.Vector3(0, -9999, 0), radio: PIDE_A, texto: () => (api.vecino ? (api.vecino.v.corro ? `Pedir unirte a la plática de ${nombres([...dentro.values()].filter(y => y.v.corro === api.vecino.v.corro).map(y => p.gente.get(y.v.id)))}` : `Platicar con ${p.gente.get(api.vecino.v.id)?.nombre}`) : ''), accion: () => api.vecino && pide(api.vecino.v.id) };
  mundo.interacciones.push(toque);

  const ver = new THREE.Vector3(); let tLento = 0, tAcomoda = 0, piso = 1e9; const cercanos = [];
  const api = {
    p, chat, llavero, avatares, reacomoda() { sube = -1; }, vecino: null, dentro, pide, entra: () => p.entra(), nombre: miNombre,
    desmonta() { p.cuelga(); if (sube) mundo.camara.clearViewOffset(); for (const x of dentro.values()) if (x.o) gente()?.despide?.(x.o); chat.desmonta(); },
    actualiza(dt, t) {
      if (!p.viva) return; if (!mundo.viaje?.ocupado) avisa(t);
      if ((tAcomoda -= dt) < 0) { tAcomoda = 0.7; if (!gente()?.visita) { /* sin cuerpos: quedan los nombres */ } else for (const x of dentro.values()) if (!x.o) { acomoda(); break; } }
      const cam = mundo.camara, yo = jugador.pos; cercanos.length = 0;
      for (const x of dentro.values()) {
        const v = x.v, q = v.pos, o = x.o; if (x.visto !== v.cambio) { x.visto = v.cambio; x.t = 0; } else x.t += dt;
        const s = Math.min(x.t || 0, ADIVINA), px = q[0] + Math.sin(q[3]) * q[4] * s, pz = q[2] + Math.cos(q[3]) * q[4] * s, salto = Math.hypot(px - x.pos.x, pz - x.pos.z) > 9 || Math.abs(q[1] - x.pos.y) > 6, k = salto ? 1 : 1 - Math.exp(-dt * 7);
        x.pos.x += (px - x.pos.x) * k; x.pos.y += (q[1] - x.pos.y) * k; x.pos.z += (pz - x.pos.z) * k; x.d = x.pos.distanceTo(cam.position);
        const m = q[5], quieto = m === SENTADO || m === RECOSTADO;
        if (o) {
          o.modo = m === SENTADO ? 'sentado' : m === RECOSTADO ? 'recostado' : m === NADA || m === BUCEA ? 'nada' : 'acompana'; o.anda = m === CAMINA || o.modo === 'nada'; o.vel = o.modo === 'nada' ? 1.6 : q[4]; o.giro = q[3];
          if (quieto) o.frente.set(Math.sin(q[3]), 0, Math.cos(q[3]));
          if (m === VUELA) o.pos.y = -9999; else o.pos.copy(x.pos);
          if (o.modo === 'acompana' && m !== VUELA) {                    // que dos cuerpos no se encimen (todos llegan al mismo muelle): el suyo se hace a un lado
            const ax = o.pos.x - yo.x, az = o.pos.z - yo.z, d = Math.hypot(ax, az); if (d < AIRE && Math.abs(o.pos.y - yo.y) < 1.5) { const f = d > 0.05 ? (AIRE - d) / d : 0; o.pos.x += d > 0.05 ? ax * f : Math.sin(o.k) * AIRE; o.pos.z += d > 0.05 ? az * f : Math.cos(o.k) * AIRE; }
            for (const y of dentro.values()) { if (y === x) break; const w = y.o; if (!w || w.modo !== 'acompana') continue; const bx = o.pos.x - w.pos.x, bz = o.pos.z - w.pos.z, e = bx * bx + bz * bz; if (e < 0.36) { const l = Math.sqrt(e), f = l > 0.05 ? (0.6 - l) / l : 0; o.pos.x += l > 0.05 ? bx * f : Math.sin(o.k * 2.4) * 0.6; o.pos.z += l > 0.05 ? bz * f : Math.cos(o.k * 2.4) * 0.6; } }
          }
        }
        // Boca, burbuja y nombre
        if (x.boca > 0) { x.boca -= dt; if (o?.obj) gesto(o.obj, x.boca > 0 ? HABLA : CALLA); }
        if (x.muestra > 0 && (x.muestra -= dt) <= 0) x.b.classList.add('oculto');
        const h = m === SENTADO ? 0.98 : m === RECOSTADO ? 0.7 : m === NADA || m === BUCEA ? 0.55 : 1.9; ver.set(o && m !== VUELA ? o.pos.x : x.pos.x, x.pos.y + h, o && m !== VUELA ? o.pos.z : x.pos.z).applyMatrix4(cam.matrixWorldInverse); const si = x.d < NOMBRE_A && m !== VUELA && ver.z < -0.4 && x.puesto !== false;
        if (si) { ver.applyMatrix4(cam.projectionMatrix); x.e.style.transform = `translate(-50%, -100%) translate(${((ver.x * 0.5 + 0.5) * innerWidth).toFixed(1)}px, ${Math.min(piso, Math.max(70, (-ver.y * 0.5 + 0.5) * innerHeight)).toFixed(1)}px)`; } if (si !== x.sale) { x.sale = si; x.e.style.visibility = si ? 'visible' : 'hidden'; }
        cercanos.push(x);
      }
      if ((tLento -= dt) > 0) return; tLento = 0.2; acomodaVista(); cercanos.sort(porCerca); let mejor = null, nm = 1e9; const sr = Math.sin(jugador.rumbo), cr = Math.cos(jugador.rumbo);
      for (let i = 0; i < cercanos.length; i++) {
        const x = cercanos[i], id = x.v.id; x.puesto = i < ROTULOS; const teclea = p.con.includes(id) && Date.now() - (p.escriben.get(id)?.t || 0) < 6000, txt = p.gente.get(id)?.nombre + '|' + p.gente.get(id)?.avatar + (teclea ? 2 : x.v.corro ? 1 : 0) + (p.con.includes(id) ? 'm' : '');
        if (txt !== x.escrito) { x.escrito = txt; x.n.textContent = p.gente.get(id)?.nombre || ''; x.n.prepend(cara(p.gente.get(id))); x.n.classList.toggle('mio', p.con.includes(id)); if (x.v.corro || teclea) { const c = document.createElement('i'); c.className = 'pl-puntos' + (teclea ? ' va' : ''); c.append(document.createElement('i'), document.createElement('i'), document.createElement('i')); x.n.append(c); } }
        const dx = x.pos.x - yo.x, dz = x.pos.z - yo.z, d = Math.hypot(dx, dz); if (d > PIDE_A || Math.abs(x.pos.y - yo.y) > 2.4 || x.v.pos[5] === VUELA || (x.v.corro && x.v.corro === p.corro) || jugador.libre) continue;
        const frente = d < 0.6 ? 1 : (dx * sr - dz * cr) / d; if (frente > 0.3 && d * (1.7 - frente) < nm) { nm = d * (1.7 - frente); mejor = x; }
      }
      api.vecino = mejor; if (mejor) toque.pos.copy(mejor.pos); else toque.pos.set(0, -9999, 0);
    },
  };
  const MANOS = ['explica', 'explica_ambas', 'palmas_arriba']; let turno = 0;
  const HABLA = { habla: true }, CALLA = { habla: false }, porCerca = (a, b) => a.d - b.d;
  llega().catch(err => { console.error('[plaza]', err); p.entra(); }); return api;
}
