// RLR · Isla La Encantada — Ricardo López Reyero
// La llegada: sólo hay una, la primera vez. Del blanco sale el cielo; se viene volando desde mar adentro, con el volcán enfrente, mientras cae
// la tarde y se encienden los yates; se baja en el Muelle de Bienvenida entre polvo de oro y ahí se empieza a caminar.
// Con cualquier tecla, clic o toque se llega de una vez. Quien pidió menos movimiento en su equipo aparece ya en el muelle.
//   const l = llegada(mundo)   → { actualiza(dt), termina: promesa }      lo mueve main.js, después del caminante y antes de dibujar
//   ?llegada=1 la repite siempre · ?llegada=0 la quita
import * as THREE from 'three';

const _RLR = 'Ricardo López Reyero', LARGO = 10.5, TELON = 1.0, suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// El vuelo, visto desde quien llega (metros: derecha, atrás, arriba) y hacia dónde se mira (grados sobre su rumbo final)
const RUTA = [[-70, 430, 168], [-52, 250, 104], [-16, 96, 46], [-3, 27, 18], [0, 6, 7.4], [0, 0.9, 3.4], [0, 0, 0]],      // pasa por encima de la pérgola y baja frente a ella
  MIRA = [[4, -11], [3, -8], [0, -5], [0, -5], [0, -4], [0, -2], [0, 0]];
// El de quien llega por «Agárrate»: pegado al agua, derecho a la isla, y al final un brinco por encima de la pérgola
const BAJO = [[-150, 760, 30], [-96, 470, 9], [-44, 250, 7], [-20, 120, 22], [-4, 42, 22], [0, 12, 11], [0, 1.2, 3.6], [0, 0, 0]], MIRA_BAJO = [[9, -3], [7, -1], [4, 1], [1, -1], [0, -6], [0, -6], [0, -2], [0, 0]];
const DE = 18.4;                                                                  // empieza con sol y termina a la hora de la isla

export function tocaLlegada(q, comienzo) {
  if (q.has('llegada')) return q.get('llegada') !== '0';
  return comienzo.de === 'llegada' && !navigator.webdriver && !q.has('captura') && !q.has('hora');
}

export function llegada(mundo) {
  const { jugador, camara, amb } = mundo, quieto = matchMedia('(prefers-reduced-motion: reduce)').matches, hora = amb.hora, r = jugador.rumbo, G = Math.PI / 180;
  const fin = camara.position.clone(), der = new THREE.Vector3(Math.cos(r), 0, Math.sin(r)), atras = new THREE.Vector3(-Math.sin(r), 0, Math.cos(r));
  const que = mundo.recibe?.que, bajo = que?.vuelo === 'bajo', DURA = bajo ? 8.5 : LARGO;                       // de qué video viene (nucleo/recibe.js)
  const curva = new THREE.CatmullRomCurve3((bajo ? BAJO : RUTA).map(([x, y, z]) => fin.clone().addScaledVector(der, x).addScaledVector(atras, y).add(new THREE.Vector3(0, z, 0))), false, 'centripetal'), P = new THREE.Vector3();
  const giro = new THREE.CatmullRomCurve3((bajo ? MIRA_BAJO : MIRA).map(([a, b]) => new THREE.Vector3(a, b, 0))), Q = new THREE.Vector3(), piso = jugador.pos.clone();
  const letrero = document.createElement('div'); letrero.className = 'bienvenida'; letrero.innerHTML = '<p>Te damos la bienvenida a</p><h1>La Encantada</h1><i>Toca para llegar de una vez</i>'; if (que?.llega) { letrero.children[0].textContent = 'Isla La Encantada'; letrero.children[1].textContent = que.llega; letrero.classList.add('dicho-video'); } document.body.append(letrero); document.body.classList.add('llegando');
  let t = quieto ? DURA : 0, prisa = 1, proximo = 0, oro = 0, acaba, viva = true; const termina = new Promise(s => { acaba = s; });
  const apura = e => { if (t > TELON * 0.6) { prisa = 5; e.type === 'keydown' && e.code === 'Space' && e.preventDefault(); } }, avisos = ['keydown', 'pointerdown', 'touchstart'];
  for (const a of avisos) addEventListener(a, apura, { passive: a !== 'keydown' });
  const cambia = !quieto && !mundo.q.has('hora') && mundo.calidad.nombre !== 'baja' && hora > DE; if (cambia) amb.fijaHora(DE);
  const cierra = () => {
    viva = false; for (const a of avisos) removeEventListener(a, apura); if (cambia) amb.fijaHora(hora);
    jugador.pos.copy(piso); jugador.rumbo = r; jugador.incl = 0; jugador.vel.set(0, 0); jugador.velY = 0; jugador.teclas.clear(); jugador.palanca.set(0, 0); jugador._camara();
    letrero.classList.add('va'); setTimeout(() => letrero.remove(), 1200); document.body.classList.remove('llegando'); acaba();
  };
  return {
    termina, get viva() { return viva; },
    actualiza(dt) {
      if (!viva) return; t += Math.min(dt, 0.05) * prisa;                         // un cuadro lento no se brinca un pedazo del vuelo: lo alarga
      const u = suave(TELON * 0.5, DURA, t) ** 0.92; if (t >= DURA) return cierra();
      jugador.pos.copy(piso); jugador.rumbo = r; jugador.incl = 0; jugador.vel.set(0, 0); jugador.velY = 0;                    // el cuerpo ya espera en el muelle
      curva.getPoint(u, P); giro.getPoint(u, Q); camara.position.copy(P); camara.rotation.set(Q.y * G, -(r + Q.x * G), 0, 'YXZ');
      if (cambia && (proximo -= dt) <= 0) { proximo = 0.1; amb.fijaHora(DE + (hora - DE) * suave(0.1, 0.92, u)); }
      if (!oro && u > 0.86) { oro = 1; mundo.chispas(piso, 1); }
      letrero.classList.toggle('ve', t > TELON + 0.6 && u < 0.62);
    },
  };
}
