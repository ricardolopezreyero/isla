// RLR · Isla La Encantada — Ricardo López Reyero
// Las mariposas: 150 especies, unas veinte por sección (secciones.js), y sólo unas cuantas a la vez, cerca de quien camina.
// Casi todas están posadas en una flor de verdad (habitat.js), abriendo y cerrando las alas; y de repente vuelan con sentido:
//   cruza una frente a ti · dos se persiguen en espiral · una te acompaña unos metros · un grupo se levanta del charco al acercarte.
// Especies y dibujo: data/mariposas.json → herramientas/fauna/mariposas.py. Cómo vuela cada una (campo `v`): VUELOS, aquí abajo.
// Todas van en UNA llamada: alas con volumen (delantera y trasera, comba y torsión), cuerpo, antenas y patas. En la gráfica sólo viven
// las láminas de dos secciones: donde estás y hacia donde vas.
import * as THREE from 'three';
import { tabla, lamina } from '../nucleo/carga.js';
import { sorteo } from '../nucleo/sorteo.js';

const TAU = Math.PI * 2, lim = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, suave = (a, b, x) => { const t = lim((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
/** vel m/s · hz aleteos por segundo · amp cuánto abren · planea parte del tiempo con las alas quietas · bote cuánto sube y baja · zig qué tan quebrado va · alto metros sobre el suelo */
const VUELOS = {
  morfo: { vel: 2.3, hz: 4.2, amp: 1.05, planea: 0.30, bote: 0.55, zig: 0.9, alto: 1.9 }, buho: { vel: 1.8, hz: 4.6, amp: 1.0, planea: 0.18, bote: 0.45, zig: 0.8, alto: 1.1 }, vidrio: { vel: 0.9, hz: 7.5, amp: 0.7, planea: 0.25, bote: 0.16, zig: 0.5, alto: 0.8 },
  planea: { vel: 1.5, hz: 6.0, amp: 0.75, planea: 0.55, bote: 0.18, zig: 0.45, alto: 1.5 }, veloz: { vel: 3.0, hz: 10, amp: 0.95, planea: 0.12, bote: 0.30, zig: 1.1, alto: 1.7 }, sombra: { vel: 1.1, hz: 8.5, amp: 0.9, planea: 0.05, bote: 0.32, zig: 1.4, alto: 0.6 },
  trueno: { vel: 2.6, hz: 9, amp: 0.85, planea: 0.35, bote: 0.25, zig: 1.3, alto: 2.2 }, brinca: { vel: 1.5, hz: 9.5, amp: 1.05, planea: 0.0, bote: 0.45, zig: 1.5, alto: 1.1 }, sube: { vel: 1.6, hz: 8, amp: 0.95, planea: 0.15, bote: 0.35, zig: 0.9, alto: 2.4 },
  revuelo: { vel: 1.4, hz: 11, amp: 1.0, planea: 0.05, bote: 0.35, zig: 1.6, alto: 0.9 }, salta: { vel: 3.6, hz: 17, amp: 0.9, planea: 0.0, bote: 0.15, zig: 2.0, alto: 0.8 },
};
const CHARCO = new Set(['planea', 'veloz', 'brinca', 'trueno']);               // a éstas les gusta juntarse a beber en la tierra mojada

/** La malla: cada ala es una rejilla sobre su dibujo; el cuerpo, un torno; antenas y patas, tiras. aP: parte, lado, a, b · aF: forma del cuerpo */
function malla(fina) {
  const P = [], F = [], I = [], v = (parte, lado, a, b, x = 0, y = 0, z = 0) => { P.push(parte, lado, a, b); F.push(x, y, z); return P.length / 4 - 1; }, cuad = (a, b, c, d) => I.push(a, b, c, a, c, d);
  for (const [parte, na, nb] of fina ? [[2, 7, 6], [1, 9, 7]] : [[2, 4, 3], [1, 5, 4]]) for (const lado of [1, -1]) {         // primero las traseras: las delanteras van encima
    const f = []; for (let i = 0; i <= na; i++) { f.push([]); for (let j = 0; j <= nb; j++) f[i].push(v(parte, lado, i / na, j / nb)); }
    for (let i = 0; i < na; i++) for (let j = 0; j < nb; j++) lado > 0 ? cuad(f[i][j], f[i][j + 1], f[i + 1][j + 1], f[i + 1][j]) : cuad(f[i][j], f[i + 1][j], f[i + 1][j + 1], f[i][j + 1]);
  }
  // Cuerpo: [z, y, radio] — abdomen, tórax, cabeza (en largos de ala)
  const A = [[-0.50, -0.030, 0.004], [-0.46, -0.028, 0.020], [-0.36, -0.018, 0.032], [-0.24, -0.006, 0.036], [-0.13, 0.002, 0.030], [-0.09, 0.004, 0.028], [-0.02, 0.008, 0.052], [0.06, 0.008, 0.056], [0.12, 0.004, 0.042], [0.145, 0.002, 0.026], [0.17, 0.002, 0.040], [0.205, 0.0, 0.038], [0.23, -0.004, 0.016], [0.236, -0.004, 0.001]], L = fina ? 9 : 5, f = [];
  for (const [z, y, r] of A) { const l = []; for (let k = 0; k <= L; k++) { const an = k / L * TAU; l.push(v(0, 0, Math.sin(an), Math.cos(an), Math.sin(an) * r, y + Math.cos(an) * r, z)); } f.push(l); }
  for (let i = 0; i < f.length - 1; i++) for (let k = 0; k < L; k++) cuad(f[i][k], f[i][k + 1], f[i + 1][k + 1], f[i + 1][k]);
  const tubo = (parte, lado, pts) => { let a = null; for (const [x, y, z, r] of pts) { const l = [0, 1, 2].map(k => { const an = k / 3 * TAU; return v(parte, lado, Math.sin(an), Math.cos(an), x + Math.sin(an) * r, y + Math.cos(an) * r, z); }); if (a) for (let k = 0; k < 3; k++) cuad(a[k], a[(k + 1) % 3], l[(k + 1) % 3], l[k]); a = l; } };
  for (const s of [1, -1]) {
    tubo(3, s, [[s * 0.014, 0.024, 0.205, 0.0045], [s * 0.075, 0.085, 0.36, 0.0036], [s * 0.165, 0.110, 0.52, 0.0036], [s * 0.190, 0.108, 0.555, 0.0105], [s * 0.212, 0.100, 0.590, 0.0085], [s * 0.222, 0.094, 0.605, 0.001]]);
    if (fina) { for (const [z, d] of [[0.10, 0.11], [0.03, 0.02], [-0.03, -0.10]]) tubo(4, s, [[s * 0.03, -0.03, z, 0.007], [s * 0.115, -0.045, z + d * 0.5, 0.005], [s * 0.135, -0.150, z + d, 0.0035]]); const l = []; for (let i = 0; i <= 3; i++) { l.push([]); for (let k = 0; k <= 5; k++) { const a = i / 3 * Math.PI / 2, b = k / 5 * TAU; l[i].push(v(5, s, Math.sin(a), Math.cos(b), s * (0.029 + Math.cos(a) * 0.017), 0.006 + Math.sin(a) * Math.cos(b) * 0.022, 0.196 + Math.sin(a) * Math.sin(b) * 0.022)); } } for (let i = 0; i < 3; i++) for (let k = 0; k < 5; k++) cuad(l[i][k], l[i][k + 1], l[i + 1][k + 1], l[i + 1][k]); }
  }
  if (fina) tubo(6, 0, [[0, -0.02, 0.215, 0.005], [0, -0.05, 0.265, 0.004], [0, -0.10, 0.262, 0.0035], [0, -0.165, 0.235, 0.002]]);        // la trompa, bebiendo
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(F, 3)); g.setAttribute('aP', new THREE.Float32BufferAttribute(P, 4)); g.setIndex(I); return g;
}

function material(U) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.62, metalness: 0, side: THREE.DoubleSide, transparent: true, alphaTest: 0.05, envMapIntensity: 0.9, forceSinglePass: true }); m.name = 'mariposas'; m.defines = { ...m.defines, USE_UV: '' };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 aP, iP, iQ, iA, iB; uniform highp sampler2D tFicha; varying vec4 vAla; varying vec3 vTinte; varying vec4 vIris; varying float vLam, vidrioM;
      vec3 rota( vec4 q, vec3 v ) { return v + 2.0 * cross( q.xyz, cross( q.xyz, v ) + q.w * v ); }`)
      .replace('#include <beginnormal_vertex>', `
      int fichaM = int( iA.z + 0.5 ); vec4 cajaM = texelFetch( tFicha, ivec2( aP.x < 1.5 ? 0 : 1, fichaM ), 0 ), cuerpoM = texelFetch( tFicha, ivec2( 3, fichaM ), 0 ), claroM = texelFetch( tFicha, ivec2( 4, fichaM ), 0 ); vIris = texelFetch( tFicha, ivec2( 2, fichaM ), 0 ); vLam = step( 19.5, iA.z );
      vec3 pM = position, objectNormal; vidrioM = cuerpoM.a; vAla = vec4( 0.0 ); vTinte = cuerpoM.rgb;
      if ( aP.x > 0.5 && aP.x < 2.5 ) {
        bool del = aP.x < 1.5; vec2 q = mix( cajaM.xy, cajaM.zw, ( aP.zw * 256.0 - 5.0 ) / 246.0 );                  // en largos de ala: x hacia fuera, y hacia la cabeza
        float barre = del ? iA.w : iA.w * -0.35, cb = cos( barre ), sb = sin( barre ); q = vec2( q.x * cb - q.y * sb, q.x * sb + q.y * cb );      // al descansar, la delantera se guarda detrás de la trasera
        float base = del ? iA.x : iA.y, flex = iB.x * q.x * ( 0.30 + 0.5 * max( 0.0, -q.y ) ), an = base + flex;
        float comba = 0.05 * q.x * ( 1.0 - q.x ) * 4.0 * ( 0.6 + 0.4 * q.y ) - 0.05 * max( 0.0, -q.y ) * q.x + ( del ? 0.006 : -0.004 ); float cA = cos( an ), sA = sin( an );
        pM = vec3( aP.y * ( 0.018 + q.x * cA - comba * sA ), 0.022 + q.x * sA + comba * cA, q.y * 0.98 + 0.035 );
        vec2 d = vec2( 0.2 * ( 1.0 - 2.0 * q.x ) , 0.10 * q.x ); objectNormal = normalize( vec3( aP.y * ( - sA - d.x * cA ), cA - d.x * sA, - d.y ) );
        float fila = mod( iA.z, 20.0 ); vec2 celda = vec2( mod( fila, 5.0 ), floor( fila / 5.0 + 0.001 ) );
        vAla = vec4( ( celda.x + ( ( del ? 0.0 : 1.0 ) + aP.z ) * 0.5 ) / 5.0, ( celda.y + ( 1.0 - aP.w ) * 0.5 ) / 4.0, 1.0, q.x );
      } else {
        objectNormal = normalize( vec3( aP.z, aP.w, 0.0 ) ); float gordo = aP.x < 0.5 ? claroM.a : 1.0; pM.xy *= gordo;
        if ( aP.x < 0.5 ) { float ani = sin( ( position.z + 0.5 ) * 78.0 ); float lista = smoothstep( 0.1, 0.8, ani ) * step( position.z, -0.10 ), vientre = smoothstep( 0.1, -0.7, aP.w ); vTinte = mix( cuerpoM.rgb, claroM.rgb, max( lista * 0.65, vientre * 0.75 ) ); vAla.y = position.z; }
        else if ( aP.x < 3.5 ) { vTinte = mix( cuerpoM.rgb * 0.5, claroM.rgb, smoothstep( 0.575, 0.60, position.z ) * 0.8 ); pM.y += iB.y * ( position.z - 0.2 ) * 0.25; }
        else if ( aP.x < 4.5 ) { vTinte = cuerpoM.rgb * 0.45; pM.y = mix( -0.035, pM.y, iB.z ); pM.x *= mix( 0.5, 1.0, iB.z ); }
        else if ( aP.x < 5.5 ) { vTinte = vec3( 0.035, 0.022, 0.018 ); objectNormal = normalize( vec3( aP.y, aP.w * aP.z, 0.3 ) ); vAla.w = 2.0; }
        else { vTinte = vec3( 0.05, 0.035, 0.025 ); pM = mix( vec3( 0.0, -0.01, 0.2 ), pM, iB.w ); }
      }
      objectNormal = rota( iQ, objectNormal );`)
      .replace('#include <begin_vertex>', 'vec3 transformed = iP.xyz + rota( iQ, pM ) * iP.w;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D tAlasA, tAlasB; varying vec4 vAla; varying vec3 vTinte; varying vec4 vIris; varying float vLam, vidrioM; float torna = 0.0, relM = 0.0, bajoM = 0.0; vec3 tinM = vec3( 0.0 );`)
      .replace('#include <map_fragment>', `
      if ( vAla.z > 0.5 ) {
        bajoM = gl_FrontFacing ? 0.0 : 1.0; vec2 uvM = vAla.xy + vec2( 0.0, bajoM * 0.125 ), dxM = dFdx( vAla.xy ), dyM = dFdy( vAla.xy );
        float granoM = max( length( dxM ), length( dyM ) ) * float( textureSize( tAlasA, 0 ).x ), kM = min( 1.0, 10.0 / max( granoM, 1e-4 ) ); dxM *= kM; dyM *= kM;
        vec4 t = vLam < 0.5 ? textureGrad( tAlasA, uvM, dxM, dyM ) : textureGrad( tAlasB, uvM, dxM, dyM );
        float luz = dot( t.rgb, vec3( 0.3, 0.6, 0.1 ) ); relM = luz;
        float cerca = 1.0 - smoothstep( 0.25, 0.9, granoM ); if ( cerca > 0.0 ) { vec2 e = uvM * float( textureSize( tAlasA, 0 ).x ) * vec2( 1.6, 2.4 ); e.x += 0.5 * mod( floor( e.y ), 2.0 ); vec2 ce = floor( e ), fe = fract( e ); float az = fract( sin( dot( ce, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ); t.rgb *= 1.0 + cerca * ( ( az - 0.5 ) * 0.16 - 0.14 * smoothstep( 0.6, 1.0, fe.y ) ); }      // de muy cerca, hileras de escamas
        vec3 ti = vIris.rgb; float pi = max( max( ti.r, ti.g ), ti.b ) + 1e-4, pt = max( max( t.r, t.g ), t.b ) + 1e-4; torna = vIris.a * ( 1.0 - bajoM * 0.85 ) * smoothstep( 0.55, 0.12, distance( t.rgb / pt, ti / pi ) ) * smoothstep( 0.03, 0.25, pt ); tinM = ti;
        float orillaM = clamp( ( t.a - 0.5 ) / max( fwidth( t.a ), 0.02 ) + 0.5, 0.0, 1.0 ); diffuseColor = vec4( t.rgb, vidrioM > 0.5 ? t.a : orillaM ); if ( diffuseColor.a < ( vidrioM > 0.5 ? 0.09 : 0.35 ) ) discard;      // orilla limpia: sin halo
      } else { diffuseColor.rgb = vTinte; if ( vAla.w < 1.0 ) diffuseColor.rgb *= 0.86 + 0.28 * fract( sin( dot( floor( vec2( vAla.y * 420.0, vViewPosition.x * 900.0 ) ), vec2( 12.98, 78.2 ) ) ) * 43758.5 ); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vAla.z > 0.5 ? mix( diffuseColor.a < 0.6 ? 0.18 : 0.66, 0.30, torna ) : vAla.w > 1.5 ? 0.12 : 0.9;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if ( vAla.z > 0.5 ) {                                                  // las venas hacen relieve; el tornasol se enciende de frente y se va al violeta de lado
        vec3 sx = dFdx( - vViewPosition ), sy = dFdy( - vViewPosition ), r1 = cross( sy, normal ), r2 = cross( normal, sx ); float det = dot( sx, r1 );
        normal = normalize( abs( det ) * normal - sign( det ) * ( dFdx( relM ) * r1 + dFdy( relM ) * r2 ) * 0.0011 * ( 1.0 - 0.85 * smoothstep( 0.25, 0.7, relM ) ) );
        vec3 hacia = normalize( vViewPosition ); float nv = abs( dot( normal, hacia ) ), nh = 0.0;
        #if NUM_DIR_LIGHTS > 0
        nh = pow( max( dot( normal, normalize( hacia + directionalLights[ 0 ].direction ) ), 0.0 ), 6.0 );
        #endif
        vec3 lado = mix( tinM.brg * vec3( 0.9, 0.55, 1.2 ), tinM, smoothstep( 0.15, 0.65, nv ) ); diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * ( 0.45 + 0.75 * nv ) + lado * ( 0.10 + 0.95 * nh + 0.22 * nv ), torna );
      }`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      if ( vAla.z > 0.5 && vidrioM < 0.5 ) { reflectedLight.indirectSpecular *= mix( 0.22, 0.8, torna ); reflectedLight.directSpecular *= mix( 0.12, 1.0, torna ); }      // el ala es terciopelo, no plástico
      #if NUM_DIR_LIGHTS > 0
      if ( vAla.z > 0.5 ) reflectedLight.directDiffuse += directionalLights[ 0 ].color * max( 0.0, - dot( normal, directionalLights[ 0 ].direction ) ) * diffuseColor.rgb * diffuseColor.rgb * 0.24;      // a contraluz, el ala se enciende como vitral
      #endif`);
  };
  m.customProgramCacheKey = () => 'mariposas'; return m;
}

export async function mariposas(mundo, H, S) {
  const D = await tabla('./datos/mariposas.json'), cal = mundo.calidad.nombre, MAX = { alta: 44, media: 30, baja: 16 }[cal] ?? 30, { suelo } = H, R = sorteo(3310), ojo = mundo.camara.position;
  const ficha = new Float32Array(5 * 40 * 4), tFicha = new THREE.DataTexture(ficha, 5, 40, THREE.RGBAFormat, THREE.FloatType); tFicha.needsUpdate = true;
  const nada = new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1); nada.needsUpdate = true;
  const U = { tFicha: { value: tFicha }, tAlasA: { value: nada }, tAlasB: { value: nada } }, geo = malla(cal !== 'baja'), at = {}; for (const [k, v] of [['iP', 0], ['iQ', 1], ['iA', 2], ['iB', 3]]) { at[k] = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); at[k].setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k, at[k]); }
  geo.instanceCount = 0; const obj = new THREE.Mesh(geo, material(U)); Object.assign(obj, { name: 'mariposas', frustumCulled: false, castShadow: false, receiveShadow: cal !== 'baja', renderOrder: 2 }); obj.raycast = () => {};

  // ── Láminas: la de aquí y la de hacia donde vas ──
  const c = new THREE.Color(), hex = (h, o, a) => { c.set(h[0] === '#' ? h : '#' + h); ficha[o] = c.r; ficha[o + 1] = c.g; ficha[o + 2] = c.b; ficha[o + 3] = a; };
  const lam = [{ zona: null, tex: null, lista: [] }, { zona: null, tex: null, lista: [] }], URL_ = z => `./tex/fauna/mariposas_${z}${cal === 'alta' ? '' : '_baja'}.webp`; let bajando = null;
  async function trae(zona, k) {
    bajando = zona; try {
      const t = await lamina(URL_(zona)), L = lam[k], vieja = L.tex;
      L.zona = zona; L.tex = t; L.lista = D.secciones[zona]; U[k ? 'tAlasB' : 'tAlasA'].value = t; vieja?.suelta();
      L.lista.forEach(e => { const o = (k * 20 + e.k) * 20, [a, b] = e.u.split('/'), [ih, is] = (e.iris || '#000000:0').split(':'); ficha.set(e.D, o); ficha.set(e.T, o + 4); hex(ih, o + 8, +is); hex(a, o + 12, e.w ? 1 : 0); hex(b, o + 16, { salta: 1.75, brinca: 0.85, planea: 0.85, vidrio: 0.7, buho: 1.15, veloz: 1.2 }[e.v] ?? 1); }); tFicha.needsUpdate = true; for (const m of vivas) if (m.lam === k && m.estado !== 'nueva') nace(m, true);        // las de la sección que se deja se mudan con la nueva
      const otra = lam[1 - k], w = S.pesos(ojo.x, ojo.z), mia = w[S.nombres.indexOf(zona)], suya = otra.zona ? w[S.nombres.indexOf(otra.zona)] : 0;
      if (otra.zona && (mia > 0.5 || suya < 0.03)) for (const m of vivas) if (m.lam === 1 - k && m.estado !== 'nueva' && R() * (mia + suya) >= suya) nace(m, true);        // al saltar por el mapa, de donde se venía sólo quedan las que tocan aquí; caminando, la vecina ya venía bajada y nadie se muda
    } catch (err) { console.error('[mariposas]', zona, err); } bajando = null;
  }
  const deCual = zona => (lam[0].zona === zona ? 0 : lam[1].zona === zona ? 1 : -1);
  function revisaLaminas() {
    if (bajando) return null; const aqui = S.en(ojo.x, ojo.z), otra = S.vecina(ojo.x, ojo.z);
    if (deCual(aqui) < 0) { const k = !lam[0].zona ? 0 : !lam[1].zona ? 1 : lam[0].zona === otra ? 1 : lam[1].zona === otra ? 0 : S.pesos(ojo.x, ojo.z)[S.nombres.indexOf(lam[0].zona)] < S.pesos(ojo.x, ojo.z)[S.nombres.indexOf(lam[1].zona)] ? 0 : 1; return trae(aqui, k); }
    if (otra && deCual(otra) < 0) return trae(otra, 1 - deCual(aqui)); return null;
  }

  // ── Cada mariposa ──
  const vivas = [], ocupadas = new Set(), cerca = [], hojas = [], P = new THREE.Vector3(), N = new THREE.Vector3(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), M4 = new THREE.Matrix4(), X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), V = new THREE.Vector3(), frente = new THREE.Vector3(); let reloj = 0;
  for (let i = 0; i < MAX; i++) vivas.push({ i, estado: 'nueva', e: null, lam: 0, ancla: null, p: new THREE.Vector3(0, -999, 0), v: new THREE.Vector3(), a: new THREE.Vector3(), b: new THREE.Vector3(), q: new THREE.Quaternion(), t: 0, u: 0, fase: R() * TAU, azar: R(), yaw: R() * TAU, giro: 0, ang: 0.4, abre: 0, listo: 0, par: null, mision: '', esc: 0 });
  const listaSuelo = { tipo: 'suelo', planta: 0, cual: 0 };
  /** Busca dónde posarse alrededor de (x, z): flor si hay, si no hoja, si no el suelo. Devuelve el ancla o null. */
  function busca(x, z, rmin, rmax, m) {
    let mejor = null, mp = -1;
    for (let k = 0; k < 14; k++) {
      const flor = cerca.length && (k < 10 || !hojas.length), l = flor ? cerca : hojas; if (!l.length) break;
      const i = l[Math.floor(R() * l.length)], tipo = flor ? 'flores' : 'hojas', j = Math.floor(R() * H.cuantos(tipo, i)), clave = tipo[0] + i + ':' + j; if (ocupadas.has(clave)) continue; H.punto(tipo, i, j, reloj, P, N);
      const d = Math.hypot(P.x - x, P.z - z), alto = P.y - suelo(P.x, P.z); if (d < rmin || d > rmax || alto > 3.4 || alto < 0.05) continue;
      const adelante = ((P.x - ojo.x) * frente.x + (P.z - ojo.z) * frente.z) / (Math.hypot(P.x - ojo.x, P.z - ojo.z) + 0.1), pts = R() * 0.7 + (flor ? 0.8 : 0) + (N.y > 0 ? 0.2 : 0) + (alto > 0.5 && alto < 2 ? 0.4 : 0) + adelante * 0.55 - Math.abs(d - (rmin + rmax) * 0.35) / rmax * 0.6; if (pts > mp) { mp = pts; mejor = { tipo, planta: i, cual: j, clave }; }
    }
    if (mejor || H.enj && (cerca.length + hojas.length)) return mejor;
    for (let k = 0; k < 6; k++) { const a = R() * TAU, d = lerp(rmin, rmax, R()), qx = x + Math.sin(a) * d, qz = z + Math.cos(a) * d, h = suelo(qx, qz); if (h > 0.6 && H.roca(qx, qz) < 0.5) return { tipo: 'suelo', planta: 0, cual: 0, clave: 's' + Math.round(qx * 4) + ',' + Math.round(qz * 4), x: qx, y: h + 0.012, z: qz }; }
    return null;
  }
  const lugar = (a, p, n) => { if (a.tipo === 'suelo') { p.set(a.x, a.y, a.z); n.set(0, 1, 0); } else H.punto(a.tipo, a.planta, a.cual, reloj, p, n); return p; };
  const suelta = m => { if (m.ancla) { ocupadas.delete(m.ancla.clave); m.ancla = null; } }, toma = (m, a) => { suelta(m); m.ancla = a; ocupadas.add(a.clave); };
  const especie = (m, x, z, filtro) => { let k = deCual(S.sortea(x, z, R())); if (k < 0) k = deCual(S.en(x, z)); if (k < 0) k = lam[0].tex ? 0 : 1; const L = lam[k]; if (!L.tex) return false; let mejor = null, mn = 1e9; for (let i = 0; i < 5; i++) { const e = L.lista[Math.floor(R() * L.lista.length)]; if (filtro && !filtro(e)) continue; let n = R(); for (const o of vivas) if (o !== m && o.e === e) n += 2; if (n < mn) { mn = n; mejor = e; } } if (!mejor) return false; m.lam = k; m.e = mejor; m.vu = VUELOS[mejor.v] || VUELOS.revuelo; m.tam = (0.034 + 1.28 * mejor.mm / 1000) / 2 * (0.92 + R() * 0.16); return true; };      // que no se repitan a la vista
  /** Se muda cerca del caminante sin que se note: lejos de sus ojos o a sus espaldas. */
  let duermen = false;                                                // de noche: las nuevas aparecen ya posadas, nadie llega volando ni se espanta
  function nace(m, lejos) {
    if (duermen) lejos = false;
    suelta(m); m.estado = 'nueva'; m.par = null; m.mision = ''; if (!cerca.length && !hojas.length && H.enj && !(suelo(ojo.x, ojo.z) > 0.6)) return; const a = busca(ojo.x, ojo.z, 1.6, R() < 0.7 ? 9 : 20, m) || busca(ojo.x, ojo.z, 1.6, 24, m); if (!a) { if (duermen || m.i > MAX * 0.35 || !especie(m, ojo.x, ojo.z)) return; detras(m); porDelante(m, 2.4 + R() * 5); return; }      // en la arena o la piedra pelona no hay dónde posarse: pasan unas cuantas
    lugar(a, P, N); if (!especie(m, P.x, P.z)) return; if (!lejos) { toma(m, a); posa(m); m.t = 1 + R() * 14; m.abre = R() * 9; return; }
    detras(m); if (R() < 0.35) porDelante(m, 2.4 + R() * 3); else vuela(m, a);      // llega volando desde atrás de ti
  }
  const detras = m => { const an = Math.atan2(-frente.x, -frente.z) + (R() - 0.5) * 2.4, d = 5 + R() * 6; m.p.set(ojo.x + Math.sin(an) * d, 0, ojo.z + Math.cos(an) * d); m.p.y = Math.max(suelo(m.p.x, m.p.z), 0) + 1 + R() * 1.6; m.yaw = an + Math.PI; m.v.set(-Math.sin(an) * m.vu.vel, 0, -Math.cos(an) * m.vu.vel); };
  function posa(m) { m.estado = 'posada'; m.t = 4 + R() * R() * 22; m.u = 0; m.abre = R() * 4; m.yaw = R() * TAU; m.mision = ''; m.par = null; }
  /** A volar: `fin` a dónde va (un ancla) y con qué intención. */
  function vuela(m, ancla, mision = '') { const d = m.estado === 'posada'; if (ancla) toma(m, ancla); else suelta(m); m.estado = 'vuela'; m.mision = mision; m.t = 0; if (d) { m.v.set((R() - 0.5) * 0.8, 1.1, (R() - 0.5) * 0.8); } }
  const ancla = (m, r0, r1) => ((m.p.distanceToSquared(ojo) > 64 || R() < 0.3) && busca(ojo.x, ojo.z, 1.6, 9, m)) || busca(m.p.x, m.p.z, r0, r1, m);      // la que anda lejos se acerca a donde estás

  // ── De repente, algo pasa ──
  const agua = new THREE.Mesh(new THREE.CircleGeometry(1, 40).rotateX(-Math.PI / 2), charquito()); Object.assign(agua, { name: 'charco', visible: false, receiveShadow: true, renderOrder: 1 }); { const p = agua.geometry.attributes.position; for (let i = 1; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)), r = 0.78 + 0.13 * Math.sin(a * 2 + 1) + 0.08 * Math.sin(a * 3 + 2) + 0.04 * Math.sin(a * 7); p.setXYZ(i, p.getX(i) * r, 0, p.getZ(i) * r * 0.72); } }
  let proximo = 3, charco = null; const cola = [], CARGOS = { cruza: 0, persigue: 0, acompana: 0, charco: 0 };
  const libre = (dmin, dmax, f) => { let mejor = null, mp = -1; for (const m of vivas) { if (m.estado !== 'posada' || m.mision) continue; const d = m.p.distanceTo(ojo); if (d < dmin || d > dmax || (f && !f(m))) continue; const p = R() + ((m.p.x - ojo.x) * frente.x + (m.p.z - ojo.z) * frente.z) / (d + 0.1); if (p > mp) { mp = p; mejor = m; } } return mejor; };
  /** Pasa volando por delante de ti, a `lejos` metros, y sigue su camino. */
  function porDelante(m, lejos) { const s = ((m.p.x - ojo.x) * -frente.z + (m.p.z - ojo.z) * frente.x) > 0 ? -1 : 1; vuela(m, null, 'cruza'); m.a.set(ojo.x + frente.x * lejos, 0, ojo.z + frente.z * lejos); m.a.y = Math.max(ojo.y - 0.25 + R() * 0.6, suelo(m.a.x, m.a.z) + 0.7); const c = 3 + R() * 4; m.b.set(m.a.x - frente.z * s * c, m.a.y + (R() - 0.3) * 0.8, m.a.z + frente.x * s * c); m.u = 0; }
  function cruza() { const m = libre(2.5, 14, null); if (!m) return false; porDelante(m, 2.4); CARGOS.cruza++; return true; }
  function persigue() {
    const a = libre(2.2, 12); if (!a) return false; let b = null, d = 1e9; for (const m of vivas) if (m !== a && m.estado === 'posada' && !m.mision) { const q = m.p.distanceToSquared(a.p); if (q < d) { d = q; b = m; } } if (!b || d > 100) return false;
    vuela(a, null, 'espiral'); vuela(b, null, 'espiral'); a.par = b; b.par = a; a.u = 0; b.u = Math.PI; a.a.copy(a.p).lerp(b.p, 0.5); a.a.y = Math.max(a.p.y, b.p.y) + 0.25; b.a.copy(a.a); a.t = b.t = 0; CARGOS.persigue++; return true;
  }
  function acompana() { const m = libre(1.5, 9, q => q.e.v !== 'salta' && q.e.v !== 'vidrio'); if (!m) return false; vuela(m, null, 'acompana'); m.u = R() < 0.5 ? 1 : -1; CARGOS.acompana++; return true; }
  /** Un charco: tierra mojada con varias bebiendo; al acercarte se levantan todas y, si te alejas, vuelven. */
  function ponCharco() {
    for (let k = 0; k < 10; k++) {
      const a = Math.atan2(frente.x, frente.z) + (R() - 0.5) * 1.5, d = 5 + R() * 8, x = ojo.x + Math.sin(a) * d, z = ojo.z + Math.cos(a) * d, h = suelo(x, z); if (h < 0.45 || H.roca(x, z) > 0.4 || Math.max(Math.abs(suelo(x + 0.8, z) - h), Math.abs(suelo(x - 0.8, z) - h), Math.abs(suelo(x, z + 0.8) - h), Math.abs(suelo(x, z - 0.8) - h)) > 0.07) continue;
      const g = [], tope = MAX > 20 ? 9 : 5; for (const m of vivas) { if (m.estado === 'nueva' || m.mision || g.length >= tope) continue; const atras = (m.p.x - ojo.x) * frente.x + (m.p.z - ojo.z) * frente.z < 0; if (CHARCO.has(m.e.v) || (atras && especie(m, x, z, e => CHARCO.has(e.v)))) g.push(m); } if (g.length < 4) return false;
      for (const m of g) { const b = R() * TAU, r = 0.12 + 0.50 * Math.sqrt(R()), px = x + Math.sin(b) * r, pz = z + Math.cos(b) * r * 0.75; vuela(m, { tipo: 'suelo', planta: 0, cual: 0, clave: 'c' + m.i, x: px, y: suelo(px, pz) + 0.016, z: pz }, 'baja'); }
      agua.position.set(x, h + 0.012, z); agua.rotation.y = R() * TAU; agua.updateMatrixWorld(); charco = { x, y: h, z, g, arriba: 0, t: 0 }; CARGOS.charco++; return true;                                    // bajan a beber de una en una
    } return false;
  }
  function atiendeCharco(dt) {
    const d = Math.hypot(ojo.x - charco.x, ojo.z - charco.z); charco.t += dt; agua.material.opacity = Math.min(1, charco.t * 0.4, Math.max(0, (90 - charco.t) * 0.3)); agua.visible = true; if (d > 34 || charco.t > 90) { agua.visible = false; for (const m of charco.g) if (m.mision === 'charco' || m.mision === 'remolino') { m.mision = ''; if (m.estado === 'posada') m.t = R() * 6; else { const a = ancla(m, 1, 14); if (a) vuela(m, a); else nace(m, true); } } charco = null; return; }
    if (!charco.arriba && d < 3.2) { charco.arriba = 1; charco.espera = 0; charco.g.forEach((m, k) => { if (m.mision !== 'charco') return; const a = m.ancla; vuela(m, null, 'remolino'); m.vuelve = a; m.u = R() * TAU; m.t = -k * 0.05; m.v.set((m.p.x - ojo.x) * 0.5, 1.4 + R(), (m.p.z - ojo.z) * 0.5); }); }
    else if (charco.arriba) { charco.espera = d > 5.5 ? charco.espera + dt : 0; if (charco.espera > 5) { charco.arriba = 0; for (const m of charco.g) if (m.mision === 'remolino') { vuela(m, m.vuelve, 'baja'); } } }
  }

  const mueve = (m, dt, dx, dy, dz, k) => { m.v.x += (dx - m.v.x) * Math.min(1, dt * k); m.v.y += (dy - m.v.y) * Math.min(1, dt * k); m.v.z += (dz - m.v.z) * Math.min(1, dt * k); m.p.addScaledVector(m.v, dt); };
  function paso(m, dt, noche, rapido) {
    const vu = m.vu; m.fase += dt * TAU * vu.hz * (0.9 + 0.2 * m.azar); if (m.fase > 1e4) m.fase -= TAU * 1000;
    if (m.estado === 'posada') {
      lugar(m.ancla, m.p, N); m.t -= dt * (noche > 0.4 ? 0 : 1); m.abre += dt; const d = m.p.distanceTo(ojo), espanta = !duermen && m.mision !== 'charco' && ((d < 0.9 && rapido > 1.6) || (d < 0.24 && rapido > 0.25));       // puedes acercar la cara: sólo se va si llegas de prisa
      const cerrada = m.e.p === 'cerrada', abierta = m.e.p === 'abierta', ciclo = m.abre * (cerrada ? 0.30 : 0.55) + m.azar * 20, late = 0.5 + 0.5 * Math.sin(ciclo * 2.1), rato = 0.5 + 0.5 * Math.sin(ciclo * 0.37 + 1.3); let q = abierta ? lerp(0.06, 0.62, late * late * rato) : cerrada ? lerp(1.42, 0.35, suave(0.80, 0.97, rato) * (0.6 + 0.4 * late)) : lerp(0.10, 1.40, suave(0.12, 0.88, late * 0.55 + rato * 0.45)); if (noche > 0.4) q = abierta ? 0.08 : 1.45; q += 0.02 * Math.sin(reloj * 9 + m.azar * 50) * (rato > 0.7 ? 1 : 0);
      m.ang += (q - m.ang) * Math.min(1, dt * 4); m.listo += (1 - m.listo) * Math.min(1, dt * 4); m.flex = 0; m.barre += ((m.ang > 1 ? -0.42 : 0.02) - (m.barre || 0)) * Math.min(1, dt * 3); m.angH = m.ang * 0.99 + 0.01;
      // de pie sobre la flor: el lomo sigue a la flor, pero nunca de cabeza
      Y.copy(N).multiplyScalar(0.55).addScaledVector(ARRIBA, 0.75).normalize(); Z.set(Math.sin(m.yaw + 0.05 * Math.sin(reloj * 0.7 + m.azar * 9)), 0.12, Math.cos(m.yaw)); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y); m.q.slerp(Q.setFromRotationMatrix(M4.makeBasis(X, Y, Z)), Math.min(1, dt * 6 + (m.nueva ? 1 : 0))); m.nueva = false; m.p.addScaledVector(Y, 0.150 * m.tam);
      if ((m.t <= 0 || espanta) && m.mision !== 'charco') { if (!espanta && d < 18 && R() < (d > 8 ? 0.5 : 0.3)) { porDelante(m, 2.2 + R() * 2.8); return; } const a = ancla(m, espanta ? 2.5 : 0.8, espanta ? 12 : 8); if (a) vuela(m, a); else m.t = 6; } return;
    }
    // En el aire
    m.t += dt; const s = m.azar * 40, tt = reloj, zx = Math.sin(tt * 2.3 + s) * 0.6 + Math.sin(tt * 5.1 + s * 1.7) * 0.4, zz = Math.cos(tt * 2.0 + s * 1.3) * 0.6 + Math.sin(tt * 4.6 + s * 2.1) * 0.4, zy = Math.sin(tt * 3.1 + s * 0.7) * 0.6 + Math.sin(tt * 6.7 + s) * 0.4; let vel = vu.vel, dx, dy, dz, zig = vu.zig * 0.55, llega = 1e9;
    if (m.mision === 'espiral') {
      const f = m.par; m.u += dt * 7.5; const r = 0.16 + 0.05 * Math.sin(m.t * 2), alto = m.t * 0.75, cx = m.a.x + Math.sin(m.t * 0.7 + 1) * 0.6 * m.t * 0.35, cz = m.a.z + Math.cos(m.t * 0.6) * 0.5 * m.t * 0.35; V.set(cx + Math.cos(m.u) * r, m.a.y + alto + 0.05 * Math.sin(m.u * 2), cz + Math.sin(m.u) * r);
      dx = (V.x - m.p.x) * 5; dy = (V.y - m.p.y) * 5; dz = (V.z - m.p.z) * 5; const q = Math.hypot(dx, dy, dz), tope = 3.2; if (q > tope) { dx *= tope / q; dy *= tope / q; dz *= tope / q; } zig = 0.15; mueve(m, dt, dx + zx * zig, dy, dz + zz * zig, 9);
      if (m.t > 3.6 + m.azar * 1.5 || !f || f.mision !== 'espiral') { m.par = null; const a = ancla(m, 1.5, 12); if (a) vuela(m, a); else nace(m, true); }
    } else {
      if (m.mision === 'cruza') { const g = m.u ? m.b : m.a; V.copy(g); if (!m.u && Math.hypot(g.x - m.p.x, g.z - m.p.z) < 0.7) m.u = 1; else if (m.u && Math.hypot(g.x - m.p.x, g.z - m.p.z) < 1) { m.mision = ''; const a = ancla(m, 1, 12); if (a) vuela(m, a); else nace(m, true); } vel = Math.max(1.5, vel * 0.8); if (m.t > 14) nace(m, true); }
      else if (m.mision === 'acompana') { V.set(ojo.x + frente.x * 1.75 - frente.z * m.u * 0.75, ojo.y - 0.12 + 0.18 * zy, ojo.z + frente.z * 1.75 + frente.x * m.u * 0.75); vel = Math.min(4.5, rapido + 0.5 + 1.2 * V.distanceTo(m.p)); if (m.t > 8 + m.azar * 6) { const a = ancla(m, 1.5, 12); if (a) vuela(m, a); else nace(m, true); } }
      else if (m.mision === 'remolino') { if (!charco) m.mision = ''; else { m.u += dt * (1.1 + m.azar * 0.8); const r = 0.7 + m.azar * 1.6; V.set(charco.x + Math.cos(m.u) * r, charco.y + 1.5 + m.azar * 1.6 + 0.3 * zy, charco.z + Math.sin(m.u) * r); vel = 1.8; } }
      else if (m.ancla) { lugar(m.ancla, V, N); llega = V.distanceTo(m.p); const alza = suelo(m.p.x, m.p.z) + vu.alto; V.y = lerp(V.y + 0.05, Math.max(alza, V.y + 0.3), suave(0.6, 3.2, llega)); if (m.t > 16) { nace(m, true); return; } }
      else { nace(m, true); return; }
      const ex = V.x - m.p.x, ey = V.y - m.p.y, ez = V.z - m.p.z, dd = Math.hypot(ex, ey, ez) || 1; if (llega < 1.2) { vel = Math.max(0.35, vel * llega / 1.2); zig *= llega / 1.2; }
      dx = ex / dd * vel + zx * zig * vel * 0.7; dy = ey / dd * vel + zy * vu.bote * Math.min(1, llega); dz = ez / dd * vel + zz * zig * vel * 0.7; const ox = m.p.x - ojo.x, oy = m.p.y - ojo.y, oz = m.p.z - ojo.z, od = Math.hypot(ox, oy, oz); if (od < 0.6) { dx += ox / od * 2.5; dz += oz / od * 2.5; dy += 0.8; }      // no te estorba en la cara
      mueve(m, dt, dx, dy, dz, 3.2); const h = suelo(m.p.x, m.p.z) + 0.15; if (llega > 0.5 && m.p.y < h) m.p.y = h;
      if (llega < 0.075 || (llega < 0.35 && m.t > 9)) { const y = m.yaw; const q = m.mision; posa(m); m.yaw = y; m.p.copy(V); if (q === 'baja') { m.mision = 'charco'; m.t = 1e9; } return; }
    }
    // Aleteo: batida honda, con ratos de planeo; el cuerpo sube cuando el ala baja
    const pl = vu.planea > 0 ? suave(1 - 2 * vu.planea - 0.18, 1 - 2 * vu.planea + 0.18, Math.sin(tt * (0.9 + m.azar * 0.7) + s) * 0.7 + Math.sin(tt * 2.3 + s) * 0.3) * (llega < 0.7 ? 0 : 1) : 0, b = Math.sin(m.fase), q = lerp(0.42 + vu.amp * b, 0.24 + 0.04 * Math.sin(tt * 3), pl); m.ang += (q - m.ang) * Math.min(1, dt * 40); m.angH += (lerp(0.36 + vu.amp * 0.9 * Math.sin(m.fase - 0.35), 0.18, pl) - m.angH) * Math.min(1, dt * 40); m.flex = lerp(-0.42 * Math.cos(m.fase), 0.06, pl); m.barre = lerp(0.10, 0.02, pl); m.listo += (0 - m.listo) * Math.min(1, dt * 5);
    m.sube = -b * 0.16 * m.tam * (1 - pl); if (Math.hypot(m.v.x, m.v.z) > 0.12) { const y = Math.atan2(m.v.x, m.v.z), g = ((y - m.yaw + Math.PI) % TAU + TAU) % TAU - Math.PI, a = g * Math.min(1, dt * 7); m.yaw += a; m.giro += (a / Math.max(dt, 1e-3) - m.giro) * Math.min(1, dt * 6); }
    m.q.setFromEuler(EU.set(-0.22 - lim(m.v.y * 0.22, -0.45, 0.5) - 0.08 * b, m.yaw, -lim(m.giro * 0.12, -0.6, 0.6), 'YXZ'));
  }
  function escribe() {
    let n = 0; const a = at.iP.array, q = at.iQ.array, w = at.iA.array, b = at.iB.array;
    for (const m of vivas) { if (m.estado === 'nueva' || !lam[m.lam].tex) continue; const o = n++ * 4; a[o] = m.p.x; a[o + 1] = m.p.y + (m.estado === 'vuela' ? m.sube || 0 : 0); a[o + 2] = m.p.z; a[o + 3] = m.tam * (1 + 0.95 * suave(2.5, 13, m.p.distanceTo(ojo)));      // de cerca, su tamaño; de lejos crecen un poco, para que se alcancen a ver
      q[o] = m.q.x; q[o + 1] = m.q.y; q[o + 2] = m.q.z; q[o + 3] = m.q.w; w[o] = m.ang; w[o + 1] = m.angH ?? m.ang; w[o + 2] = m.lam * 20 + m.e.k; w[o + 3] = m.barre || 0; b[o] = m.flex || 0; b[o + 1] = Math.sin(reloj * 1.7 + m.azar * 30); b[o + 2] = m.listo; b[o + 3] = m.ancla && m.ancla.tipo !== 'hojas' ? suave(0.9, 1, m.listo) : 0; }
    geo.instanceCount = n; obj.visible = n > 0; for (const k in at) at[k].needsUpdate = true; return n;
  }

  let espera = 0, n = 0, ant = new THREE.Vector3(1e9, 0, 0), fijas = null; const paseo = new THREE.Vector3(1e9, 0, 0);
  return {
    obj, agua, nombres: Object.values(D.secciones).flat().map(e => e.n), porSeccion: Object.fromEntries(Object.entries(D.secciones).map(([k, l]) => [k, l.length])), datos: D, vivas, CARGOS, lam,
    async lista() { mundo.camara.getWorldDirection(frente); H.plantas('flores', ojo.x, ojo.z, 28, cerca); await revisaLaminas(); await revisaLaminas(); },
    get n() { return n; }, desmonta() { for (const l of lam) l.tex?.suelta(); tFicha.dispose(); nada.dispose(); },
    /** Sólo para mirarlas (pruebas y retratos): deja quietas las que se pidan, [{ id, p: [x, y, z], yaw, ang }]; con null vuelven a lo suyo. */
    async exhibe(l) { if (!l) { fijas = null; for (const m of vivas) nace(m, false); return; } const z = Object.keys(D.secciones).find(k => D.secciones[k].some(e => e.id === l[0].id)); if (deCual(z) < 0) { while (bajando) await new Promise(f => setTimeout(f, 50)); await trae(z, 0); } fijas = l; for (const m of vivas) { suelta(m); m.estado = 'nueva'; } l.forEach((x, i) => { const m = vivas[i], k = deCual(z); m.e = lam[k].lista.find(e => e.id === x.id); m.lam = k; m.vu = VUELOS[m.e.v]; m.tam = (0.034 + 1.28 * m.e.mm / 1000) / 2; m.estado = 'posada'; m.p.fromArray(x.p); m.q.setFromEuler(EU.set(x.cabeceo ?? 0, x.yaw ?? 0, x.alabeo ?? 0, 'YXZ')); m.ang = m.angH = x.ang ?? 0.2; m.barre = m.ang > 1 ? -0.42 : 0; m.flex = 0; m.listo = 1; m.ancla = null; }); },
    /** Que pase algo ya: cruza, persigue, acompana, charco (pruebas). */
    pasa(k) { return { cruza, persigue, acompana, charco: ponCharco }[k](); },
    actualiza(dt, t, noche) {
      reloj = t; duermen = noche > 0.4; mundo.camara.getWorldDirection(frente); frente.y = 0; frente.normalize(); if (fijas) { n = escribe(); return; } const rapido = Math.min(12, ant.distanceTo(ojo) / Math.max(dt, 1e-3)); const salto = ant.distanceToSquared(ojo) > 900; if (salto) espera = 0; ant.copy(ojo);
      if ((espera -= dt) <= 0 || paseo.distanceToSquared(ojo) > 30) {
        espera = 0.6; if (paseo.distanceToSquared(ojo) > 9) { paseo.copy(ojo); H.plantas('flores', ojo.x, ojo.z, 28, cerca); H.plantas('hojas', ojo.x, ojo.z, 18, hojas); } revisaLaminas();
        const alto = ojo.y - Math.max(0, suelo(ojo.x, ojo.z)); let mudan = 0; const pesan = S.pesos(ojo.x, ojo.z), ajena0 = lam[0].zona && pesan[S.nombres.indexOf(lam[0].zona)] < 0.03, ajena1 = lam[1].zona && pesan[S.nombres.indexOf(lam[1].zona)] < 0.03;
        for (const m of vivas) { if (alto > 40) { suelta(m); m.estado = 'nueva'; continue; } const d = m.p.distanceTo(ojo), atras = (m.p.x - ojo.x) * frente.x + (m.p.z - ojo.z) * frente.z < 0; if (m.estado === 'nueva') { if (mudan++ < 16) nace(m, m.vista); m.vista = true; } else if (d > 26 || (d > 12 && atras && R() < 0.4) || ((m.lam ? ajena1 : ajena0) && !bajando && (salto || atras || d > 9) && m.mision !== 'charco')) nace(m, !salto || R() < 0.3); }
      }
      if (noche < 0.35 && (proximo -= dt) <= 0) { proximo = 3 + R() * 4; const u = R(); if (!charco && u < 0.28) ponCharco() || cruza(); else if (u < 0.52) cruza() || persigue(); else if (u < 0.78) persigue() || cruza(); else if (rapido > 0.5) acompana() || cruza(); else persigue(); }
      if (charco) atiendeCharco(dt); const d = Math.min(dt, 0.05); for (const m of vivas) if (m.estado !== 'nueva') paso(m, d, noche, rapido); n = escribe();
    },
    cuenta: () => { let v = 0; const e = new Set(); for (const m of vivas) if (m.estado !== 'nueva') { e.add(m.e.id); if (m.estado === 'vuela') v++; } return { vivas: n, volando: v, especies: e.size, secciones: lam.map(l => l.zona) }; },
  };
}
/** Un charquito de lluvia: tierra oscura en la orilla y, en medio, agua que refleja el cielo. */
function charquito() {
  const m = new THREE.MeshStandardMaterial({ color: 0x3a3024, roughness: 0.9, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }); m.name = 'charco'; m.defines = { ...m.defines, USE_UV: '' };
  m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vCh;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vCh = uv * 2.0 - 1.0;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vCh;').replace('#include <map_fragment>', 'float rCh = length( vCh ) + 0.05 * sin( vCh.x * 19.0 ) * sin( vCh.y * 23.0 ), hondo = 1.0 - smoothstep( 0.52, 0.66, rCh ); diffuseColor.rgb *= mix( 1.0, 0.45, hondo ); diffuseColor.a *= ( 1.0 - smoothstep( 0.62, 1.0, rCh ) ) * mix( 0.62, 0.86, hondo );').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( 0.75, 0.05, hondo );'); }; m.customProgramCacheKey = () => 'charco'; return m;
}
const ARRIBA = new THREE.Vector3(0, 1, 0), EU = new THREE.Euler();
