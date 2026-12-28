// RLR · Isla La Encantada — Ricardo López Reyero
// Capa de caminos: las calles y andadores del plano como cintas de adoquín tendidas sobre el terreno,
// con faroles, bancas y el charco de luz cálida de cada farol por la noche.
import * as THREE from 'three';
import { D, altura } from './datos.js';
import { material } from './materiales.js';
import { siembra, matrizDe } from './modelos.js';

const PASO = 2.5;       // metros entre cortes de la cinta
const CORTES = [-1, -0.5, 0, 0.5, 1];

export async function monta(mundo) {
  const grupo = new THREE.Group();
  grupo.name = 'caminos';
  const faroles = [], bancas = [], rutas = [];
  const pos = [], uv = [], idx = [], posP = [], idxP = [];

  let capa = 0;
  for (const c of D.caminos) {
    capa += 0.006;                                     // cada calle un pelo más alta que la anterior: sin parpadeo en los cruces
    const curva = new THREE.CatmullRomCurve3(c.pts.map(([e, n]) => new THREE.Vector3(e, 0, -n)), false, 'centripetal');
    const largo = curva.getLength(), n = Math.max(2, Math.round(largo / PASO));
    const pts = curva.getSpacedPoints(n);
    rutas.push({ nombre: c.nombre, ancho: c.ancho, largo, pts: pts.map(p => [p.x, -p.z]), puente: c.puente || 0 });
    const base = pos.length / 3, baseP = posP.length / 3;
    for (let i = 0; i <= n; i++) {
      const p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(n, i + 1)];
      const tx = b.x - a.x, tz = b.z - a.z, l = Math.hypot(tx, tz) || 1, nx = -tz / l, nz = tx / l;
      const hc = altura(p.x, -p.z);
      for (const k of CORTES) {
        const x = p.x + nx * k * c.ancho / 2, z = p.z + nz * k * c.ancho / 2;
        // Las orillas siguen el terreno; el centro no se hunde: la calle queda casi a nivel de lado a lado
        let y = Math.max(altura(x, -z), hc - 0.25) + 0.06 + capa;
        if (c.puente) y = Math.max(y, c.puente);
        pos.push(x, y, z); uv.push(k * c.ancho / 2, i * PASO);
      }
      if (c.puente) {                                // costados de la calzada elevada
        for (const k of [-1, 1]) {
          const x = p.x + nx * k * c.ancho / 2, z = p.z + nz * k * c.ancho / 2;
          posP.push(x, Math.max(altura(x, -z) + 0.07, c.puente), z, x, Math.min(altura(x, -z), 0) - 3, z);
        }
      }
      if (i < n) {
        const q = base + i * 5;
        for (let k = 0; k < 4; k++) idx.push(q + k, q + k + 1, q + k + 5, q + k + 1, q + k + 6, q + k + 5);
        if (c.puente) { const r = baseP + i * 4; idxP.push(r, r + 4, r + 1, r + 1, r + 4, r + 5, r + 2, r + 3, r + 6, r + 3, r + 7, r + 6); }
      }
      // Mobiliario urbano
      if (c.luz && i % Math.round(26 / PASO) === 3) {
        const lado = (i / Math.round(26 / PASO) | 0) % 2 ? 1 : -1, d = c.ancho / 2 + 0.55;
        const x = p.x + nx * lado * d, z = p.z + nz * lado * d;
        const y = c.puente ? Math.max(altura(x, -z), c.puente) : altura(x, -z);
        if (y > 0.8) faroles.push({ x, y, z });
      }
      if (!c.puente && c.luz && i % Math.round(78 / PASO) === 16) {
        const d = c.ancho / 2 + 0.9, x = p.x + nx * d, z = p.z + nz * d;
        const y = altura(x, -z);
        if (y > 1.2) bancas.push(matrizDe(x, -z, y, THREE.MathUtils.radToDeg(Math.atan2(-nx, nz))));
      }
    }
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mat = material('adoquin').clone();
  Object.assign(mat, { polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  mat.map = material('adoquin').map;
  const cinta = new THREE.Mesh(geo, mat);
  cinta.receiveShadow = true;
  grupo.add(cinta);

  if (posP.length) {
    const gp = new THREE.BufferGeometry();
    gp.setAttribute('position', new THREE.Float32BufferAttribute(posP, 3));
    gp.setIndex(idxP);
    gp.computeVertexNormals();
    const costado = new THREE.Mesh(gp, new THREE.MeshStandardMaterial({ color: 0x8d867a, roughness: 0.95, side: THREE.DoubleSide }));
    costado.receiveShadow = true;
    grupo.add(costado);
  }
  // Las calzadas elevadas sí son suelo (el terreno bajo ellas es mar)
  for (const r of rutas) if (r.puente) { mundo.colisiones.agrega(geo); break; }

  // Charcos de luz bajo los faroles
  const halo = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uF: { value: 0 } },
      polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6,
      vertexShader: 'varying vec2 vU; void main(){ vU = uv - 0.5; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform float uF; varying vec2 vU; void main(){ float d = length(vU) * 2.0; float a = pow(max(0.0, 1.0 - d), 2.2); gl_FragColor = vec4(vec3(1.0, 0.62, 0.30) * a * uF, 1.0); }',
    }), faroles.length);
  const m = new THREE.Matrix4();
  faroles.forEach((f, i) => halo.setMatrixAt(i, m.makeScale(13, 1, 13).setPosition(f.x, f.y + 0.16, f.z)));
  halo.frustumCulled = false;
  halo.renderOrder = 3;
  grupo.add(halo);
  mundo.escena.add(grupo);

  // Resplandor de cada linterna (puntos aditivos que siempre miran a la cámara)
  const gp = new THREE.BufferGeometry();
  gp.setAttribute('position', new THREE.Float32BufferAttribute(faroles.flatMap(f => [f.x, f.y + 3.37, f.z]), 3));
  const brillo = new THREE.Points(gp, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uF: { value: 0 }, uAlto: { value: 720 } },
    vertexShader: 'uniform float uAlto; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uAlto * 2.6 / -mv.z, 2.0, 220.0); }',
    fragmentShader: 'uniform float uF; void main(){ float d = length(gl_PointCoord - 0.5) * 2.0; float a = pow(max(0.0, 1.0 - d), 3.0); gl_FragColor = vec4(vec3(1.0, 0.66, 0.32) * a * uF, 1.0); }',
  }));
  brillo.frustumCulled = false;
  brillo.renderOrder = 4;
  grupo.add(brillo);

  const sF = await siembra(mundo, 'farol', faroles.map(f => matrizDe(f.x, -f.z, f.y, 0)), { choca: false, sombra: false });
  const sB = await siembra(mundo, 'banca', bancas, { choca: false });

  return {
    rutas, faroles,
    actualiza() {
      const k = mundo.amb.luces;
      halo.material.uniforms.uF.value = k * 0.55; halo.visible = brillo.visible = k > 0.02;
      brillo.material.uniforms.uF.value = k * 0.9; brillo.material.uniforms.uAlto.value = mundo.renderer.domElement.height;
    },
  };
}
