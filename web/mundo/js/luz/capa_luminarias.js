// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de luminarias: junta TODAS las lámparas de afuera —las que entrega cada capa en su lista `luminarias` y las anclas `luminaria` que
// declaran los edificios— y las dibuja en cuatro llamadas: metal, fuente, charcos de lejos y brillo de los fuegos. La luz que cae sobre piso,
// plantas y gente la hace el material (luminarias.js, `copaDe`); aquí sólo se escribe, al caminar, qué lámpara alumbra cada cuadrito.
//   Una lámpara: { tipo, x, y, z, giro, piso, fuerza, dibuja, zona }   ·  y = su base (o la boca, si cuelga) · giro = rotación Y; el frente es −Z
//     piso = altura del suelo que alumbra (si no se dice: el terreno, o su propia base si va parada) · dibuja: false si el cuerpo ya existe
//     zona = su circuito: «camino:<nombre>:<tramo>», «playa:club», «casa:casa3», «rincon:4»; en un edificio, «<pieza>:<zona>», igual que `lugar` en capa_luces.js.
//     `zonas` las da todas; `pon(zona, 0…1)` prende o apaga un circuito entero y `pon(zona, null)` lo devuelve a su cuarto o a la hora.
// `lista` es el registro completo: lo recorre herramientas/pruebas/luces.cjs, que falla si alguna no tiene tapa o mira hacia arriba.
import * as THREE from 'three';
import { altura } from '../nucleo/datos.js';
import { anclasMundo } from '../nucleo/anclas.js';
import { material } from '../materiales/materiales.js';
import { Lotes } from '../nucleo/lotes.js';
import { TIPOS, NOMBRES, COPAS, CONO, forma, claveDe } from './luminarias.js';

const PARADA = new Set(['poste', 'baculo', 'bolardo', 'senal', 'capelo', 'farolillo', 'fogata']);          // las que se apoyan en el suelo: su base es el piso
const R = Math.PI / 180;

export async function monta(mundo) {
  const baja = mundo.calidad.nombre === 'baja', { amb } = mundo;
  const N = baja ? 96 : 128, LADO = baja ? 96 : 144, CELDA = LADO / N, VE = { alta: 170, media: 120, baja: 75 }[mundo.calidad.nombre] ?? 120, CUPO = { alta: 320, media: 200, baja: 90 }[mundo.calidad.nombre] ?? 200;

  // ── El registro ──
  const lista = [], formas = NOMBRES.map(forma), cualForma = []; let nf = 0; formas.forEach((f, i) => { cualForma[i] = f ? nf++ : -1; });
  const suma = (l, de) => {
    const k = NOMBRES.indexOf(l.tipo), T = TIPOS[l.tipo]; if (!T) return console.error('[luminarias] no existe el tipo', l.tipo, 'en', de);
    const a = l.giro || 0, x = l.x - Math.sin(a) * T.sale, z = l.z - Math.cos(a) * T.sale, y = l.y + T.boca;                 // la boca, en el mundo
    const piso = l.piso ?? (PARADA.has(l.tipo) ? l.y : altura(x, -z)), alto = Math.min(19, Math.max(0.05, y - piso)), abre = T.abre * R;
    lista.push({ de, tipo: l.tipo, k, x, y, z, piso, alto, giro: a, muro: l.tipo === 'aplique' || l.tipo === 'escalon', fuerza: l.fuerza ?? 1, nivel: 1, zona: l.zona || de, pide: null, i: lista.length, f: -1, radio: Math.min(11, alto * Math.tan(abre)),
      dibuja: l.dibuja !== false && cualForma[k] >= 0, m: new THREE.Matrix4().makeRotationY(a).setPosition(l.x, l.y, l.z), pos: new THREE.Vector3(x, y, z), d: 0, ficha: null });
  };
  const anclas = await anclasMundo('luminaria'), gradas = anclas.filter(a => a.tipo === 'escalon'), F = mundo.capas.caminos?.faroles || [];
  for (let i = F.length - 1; i >= 0; i--) if (gradas.some(a => (a.pos.x - F[i].x) ** 2 + (a.pos.z - F[i].z) ** 2 < 16)) F.splice(i, 1);      // al pie de una escalinata no se planta un farol: ya trae la suya
  for (const [de, c] of Object.entries(mundo.capas)) if (Array.isArray(c?.luminarias)) for (const l of c.luminarias) suma(l, de);
  for (const a of anclas) suma({ tipo: a.tipo, x: a.pos.x, y: a.pos.y, z: a.pos.z, giro: -a.rumbo * R, piso: a.alto != null ? a.pos.y - a.alto : PARADA.has(a.tipo) ? undefined : a.pos.y - 2.2, fuerza: a.fuerza, dibuja: a.dibuja, zona: a.lugar }, a.modelo);
  mundo.capas.luces?.cede?.(lista);                          // donde hay luminaria, la luz viva sobra
  let n = lista.length; const LIBRES = 24, tope = n + LIBRES;                                   // LIBRES: lugares para las que llegan ya empezado el mundo (fogata de la fiesta)

  // ── Metal y fuente: sólo las cercanas ocupan lugar en el lote ──
  const lotes = Lotes.de(mundo), hay = formas.filter(Boolean), metal = lotes.ranuras(material('luminaria'), hay.map(f => f.metal), CUPO), luz = lotes.ranuras(material('luz_copa'), hay.map(f => f.luz), CUPO, { recibe: false });

  // ── Charcos de lejos: el mismo cono, pintado sobre el suelo donde el material ya no lo calcula. Aclara el color que ya tiene el piso. ──
  const aA = new THREE.InstancedBufferAttribute(new Float32Array(tope * 4), 4), aB = new THREE.InstancedBufferAttribute(new Float32Array(tope * 3), 3), gC = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
  gC.setAttribute('aA', aA); gC.setAttribute('aB', aB);
  const uCh = { uCopas: COPAS.uCopas, uCopaC: COPAS.uCopaC, uK: { value: 0 } };
  const charcos = new THREE.InstancedMesh(gC, new THREE.ShaderMaterial({
    name: 'charcos', uniforms: uCh, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: baja ? THREE.OneFactor : THREE.DstColorFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    vertexShader: 'attribute vec4 aA; attribute vec3 aB; varying vec4 vA; varying vec3 vB; varying vec2 vU; varying vec3 vP; void main(){ vA = aA; vB = aB; vU = position.xz; vec4 p = modelMatrix * instanceMatrix * vec4( position, 1.0 ); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: `uniform float uCopas[ 4 ], uCopaC[ 7 ], uK; varying vec4 vA; varying vec3 vB; varying vec2 vU; varying vec3 vP;
      ${CONO}
      void main() { vec2 o = ( vP.xz - vec2( uCopas[ 0 ], uCopas[ 1 ] ) ) * uCopas[ 2 ]; float lejos = smoothstep( 0.40, 0.49, max( abs( o.x ), abs( o.y ) ) ), r = length( vU ); if ( lejos <= 0.0 || r > 1.0 ) discard;
        float alto = vB.x, d2 = alto * alto + r * r * vB.y * vB.y, e = conoDe( vA, alto, alto, d2 ) * vB.z * ( 0.86 * alto * inversesqrt( d2 ) + 0.14 ) * lejos * uK;
        gl_FragColor = vec4( ( vA.w > 0.5 ? vec3( uCopaC[ 3 ], uCopaC[ 4 ], uCopaC[ 5 ] ) * uCopaC[ 6 ] : vec3( uCopaC[ 0 ], uCopaC[ 1 ], uCopaC[ 2 ] ) ) * e ${baja ? '' : '* vec3( 1.45, 0.92, 0.50 )'}, 0.0 ); }`,
  }), tope); charcos.count = n;
  const acuesta = (() => { const m = new THREE.Matrix4(), ex = new THREE.Vector3(), ey = new THREE.Vector3(), ez = new THREE.Vector3();
    return (l, i) => {
      const r = l.radio, enSuelo = Math.abs(l.piso - altura(l.x, -l.z)) < 0.6, g = 1.2;                                          // sobre el terreno, el charco se acuesta con la ladera
      ey.set(enSuelo ? (altura(l.x - g, -l.z) - altura(l.x + g, -l.z)) / (2 * g) : 0, 1, enSuelo ? (altura(l.x, -l.z + g) - altura(l.x, -l.z - g)) / (2 * g) : 0).normalize();
      ex.set(1, 0, 0).addScaledVector(ey, -ey.x).normalize(); ez.crossVectors(ex, ey);
      charcos.setMatrixAt(i, m.makeBasis(ex.multiplyScalar(r), ey, ez.multiplyScalar(r)).setPosition(l.x, l.piso + 0.16, l.z));
      aA.setXYZW(i, ...COPAS.uCopaP.value.slice(l.k * 4, l.k * 4 + 4)); aB.setXYZ(i, l.alto, r, l.fuerza);
    }; })(); lista.forEach(acuesta);
  Object.assign(charcos, { frustumCulled: false, renderOrder: 3, name: 'charcos_de_luz' }); charcos.visible = false; mundo.escena.add(charcos);

  // ── Los fuegos sí se ven: un brillo corto alrededor de la flama ──
  const fuegos = lista.filter(l => TIPOS[l.tipo].fuego && l.tipo !== 'capelo' && l.tipo !== 'farolillo'), gF = new THREE.BufferGeometry(); let brillo = null;
  if (fuegos.length) {
    gF.setAttribute('position', new THREE.Float32BufferAttribute(fuegos.flatMap(l => l.tipo === 'fogata' ? [l.x, l.piso + 0.45, l.z] : [l.x, l.y, l.z]), 3)); gF.setAttribute('tam', new THREE.Float32BufferAttribute(fuegos.map(l => l.tipo === 'fogata' ? 2.0 : 0.55), 1));
    brillo = new THREE.Points(gF, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uK: uCh.uK, uCopaC: COPAS.uCopaC, uAlto: { value: 800 } },
      vertexShader: 'attribute float tam; uniform float uAlto; void main(){ vec4 p = modelViewMatrix * vec4( position, 1.0 ); gl_Position = projectionMatrix * p; gl_PointSize = min( 220.0, tam * uAlto / max( 0.5, -p.z ) ); }',
      fragmentShader: 'uniform float uK, uCopaC[ 7 ]; void main(){ float a = max( 0.0, 1.0 - 2.0 * length( gl_PointCoord - 0.5 ) ); gl_FragColor = vec4( vec3( 1.0, 0.42, 0.14 ) * a * a * a * 0.16 * uK * uCopaC[ 6 ], 1.0 ); }' }));
    gF.attributes.tam.original = gF.attributes.tam.array.slice(); Object.assign(brillo, { frustumCulled: false, renderOrder: 4, name: 'brillo_de_fuegos' }); mundo.escena.add(brillo);
  }

  // ── El plano: qué dos lámparas alumbran más cada cuadrito ──
  const T = COPAS.tCopas.value, datos = new Float32Array(N * N * 2 * 4), nota = new Float32Array(N * N * 2), centro = new THREE.Vector3(1e9, 0, 1e9); let sucio = true;
  T.dispose(); T.image = { data: datos, width: N, height: N * 2 }; T.minFilter = T.magFilter = THREE.NearestFilter; T.generateMipmaps = false; COPAS.uCopas.value[2] = 1 / LADO;
  const cerca = [], porCerca = (a, b) => a.d - b.d;
  function escribe(ojo) {
    centro.copy(ojo); sucio = false; const cx = Math.round(ojo.x / CELDA) * CELDA, cz = Math.round(ojo.z / CELDA) * CELDA, x0 = cx - LADO / 2, z0 = cz - LADO / 2, otra = N * N, suelo = altura(ojo.x, -ojo.z);
    COPAS.uCopas.value[0] = cx; COPAS.uCopas.value[1] = cz; nota.fill(0); for (let i = 3; i < datos.length; i += 4) datos[i] = -1; cerca.length = 0;
    for (let q = 0; q < n; q++) {
      const l = lista[q], dx = l.x - cx, dz = l.z - cz; l.d = dx * dx + dz * dz; if (l.dibuja && l.d < VE * VE) cerca.push(l);
      if (Math.abs(dx) > LADO / 2 + l.radio || Math.abs(dz) > LADO / 2 + l.radio || l.fuerza * l.nivel < 0.05) continue;
      const c = claveDe(l.k, l.muro ? l.giro : null, l.fuerza * l.nivel, l.alto), r = l.radio * 1.25 + CELDA, r2 = r * r, a2 = l.alto * l.alto, p = TIPOS[l.tipo].piso * l.fuerza * l.nivel * (Math.abs(l.piso - Math.min(ojo.y, Math.max(suelo, ojo.y - 4))) < 7 ? 1 : 0.02);
      const i0 = Math.max(0, Math.floor((l.x - r - x0) / CELDA)), i1 = Math.min(N - 1, Math.floor((l.x + r - x0) / CELDA)), j0 = Math.max(0, Math.floor((l.z - r - z0) / CELDA)), j1 = Math.min(N - 1, Math.floor((l.z + r - z0) / CELDA)), fx = -Math.sin(l.giro), fz = -Math.cos(l.giro);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const ax = x0 + (i + 0.5) * CELDA - l.x, az = z0 + (j + 0.5) * CELDA - l.z, h2 = ax * ax + az * az; if (h2 > r2 || (l.muro && ax * fx + az * fz < -0.3 - CELDA)) continue;
        const v = p * a2 / (a2 + h2) * (1 - h2 / r2) + 1e-4; let k = j * N + i; if (v <= nota[k + otra]) continue;
        if (v > nota[k]) { nota[k + otra] = nota[k]; datos.copyWithin((k + otra) * 4, k * 4, k * 4 + 4); } else k += otra;      // la que era primera pasa a segunda
        nota[k] = v; k *= 4; datos[k] = l.x; datos[k + 1] = l.z; datos[k + 2] = l.piso; datos[k + 3] = c;
      }
    }
    T.needsUpdate = true; cerca.sort(porCerca); const van = Math.min(CUPO, cerca.length);
    let q = 0; for (let i = 0; i < van; i++) { const l = cerca[i]; metal.pon(i, cualForma[l.k], l.m); if (l.nivel > 0.05) luz.pon(q++, cualForma[l.k], l.m); } metal.hasta(van); luz.hasta(q);      // la apagada se queda, sin su fuente
  }
  const _alto = new THREE.Vector2(), atadas = [], deCuarto = lista.filter(l => /^\d+:/.test(l.zona)), zonas = new Map(); let espera = 0;
  const enZona = l => { const z = zonas.get(l.zona); if (z) z.push(l); else zonas.set(l.zona, [l]); }; lista.forEach(enZona); fuegos.forEach((l, i) => { l.f = i; });
  const mueve = (l, v) => { if (v === l.nivel) return; l.nivel = v; aB.setZ(l.i, l.fuerza * v); aB.needsUpdate = true; if (l.f >= 0) { const a = gF.attributes.tam; a.setX(l.f, a.original[l.f] * v); a.needsUpdate = true; } sucio = true; };
  return {
    lista, zonas, get n() { return n; },
    /** Prende o apaga un circuito entero. nivel: 0 apagado … 1 pleno; null = que mande su cuarto o la hora. */
    pon(zona, nivel) { const z = zonas.get(zona); if (z) for (const l of z) { l.pide = nivel; mueve(l, nivel ?? 1); } return !!z; },
    /** Una luminaria que llega tarde (la pone una capa de la segunda tanda). */
    agrega(l) { if (n >= tope) return console.warn('[luminarias] ya no caben más'); suma(l, 'tarde'); acuesta(lista[n], n); enZona(lista[n]); charcos.count = ++n; charcos.instanceMatrix.needsUpdate = aA.needsUpdate = aB.needsUpdate = true; sucio = true; },
    /** Ata una luminaria a la ficha de un mando (capa_luces.js `fija`): sigue su `fijo`, y con null vuelve a la hora. */
    ata(pos, ficha) { let hay = false; for (const l of lista) if (TIPOS[l.tipo].fuego && l.pos.distanceToSquared(pos) < 1.5) { if (!l.ficha) atadas.push(l); l.ficha = ficha; hay = true; } return hay; },
    desmonta() { COPAS.uCopas.value[3] = 0; },
    actualiza(dt, t = 0) {
      const k = amb.luces, ojo = mundo.camara.position; COPAS.uCopas.value[3] = k > 0.02 ? k : 0; COPAS.uCopaC.value[6] = 0.90 + 0.10 * Math.sin(t * 8.3) * Math.sin(t * 5.1 + 1.3);
      if ((espera -= dt) <= 0 && mundo.capas.luces) { espera = 0.4; for (let i = 0; i < deCuarto.length; i++) { const l = deCuarto[i]; if (l.d < 3600 && !l.ficha && l.pide == null) mueve(l, mundo.capas.luces.escena?.(l.zona)?.nivel ?? 1); } }
      for (const l of atadas) { const v = l.ficha.fijo ?? 1; if (Math.abs(v - l.nivel) > 0.04 || (v === 0 && l.nivel !== 0)) mueve(l, v); }
      uCh.uK.value = k * (baja ? 0.08 : 1.8); charcos.visible = k > 0.02; if (brillo) { brillo.visible = k > 0.02; if (brillo.visible) brillo.material.uniforms.uAlto.value = mundo.renderer.getDrawingBufferSize(_alto).y; }
      if (sucio || Math.abs(ojo.x - centro.x) > 10 || Math.abs(ojo.z - centro.z) > 10 || Math.abs(ojo.y - centro.y) > 2.5) escribe(ojo);
    },
  };
}
