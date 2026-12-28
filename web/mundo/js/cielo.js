// RLR · Isla La Encantada — Ricardo López Reyero
// Cielo y hora del día. El sol sale por el este a las 6:00 y se mete por el oeste-suroeste a las 20:30,
// justo frente al restaurante (como pide la biblia). De noche: luna, estrellas y luces cálidas encendidas.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

const AMANECE = 6.0, ANOCHECE = 20.5;
const c = (r, g, b) => new THREE.Color(r, g, b);
const mezcla = (a, b, t, o = new THREE.Color()) => o.copy(a).lerp(b, THREE.MathUtils.clamp(t, 0, 1));
const suave = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

export class Ambiente {
  constructor(escena, renderer, calidad) {
    this.escena = escena;
    this.renderer = renderer;
    this.hora = 19.6;                      // la isla abre al atardecer
    this.dirSol = new THREE.Vector3(0, 1, 0);       // hacia el sol (o la luna de noche)
    this.colSol = c(1, 1, 1);
    this.cenit = c(0.2, 0.4, 0.8);
    this.horizonte = c(0.7, 0.8, 0.9);
    this.luzAgua = c(1, 1, 1);
    this.noche = 0;                                 // 0 día … 1 noche cerrada
    this.luces = 0;                                 // 0 apagadas … 1 encendidas (faroles, interiores)
    this.alCambiar = [];

    this.cielo = new Sky();
    this.cielo.scale.setScalar(400000);
    this.cielo.name = 'Cielo';
    escena.add(this.cielo);

    this.sol = new THREE.DirectionalLight(0xffffff, 3);
    this.sol.castShadow = calidad.sombras > 0;
    const s = this.sol.shadow;
    s.mapSize.set(calidad.sombras || 1024, calidad.sombras || 1024);
    const R = calidad.radioSombra;
    Object.assign(s.camera, { left: -R, right: R, top: R, bottom: -R, near: 10, far: 900 });
    s.bias = -0.00025;
    s.normalBias = 0.06;
    this.radioSombra = R;
    escena.add(this.sol, this.sol.target);

    this.hemi = new THREE.HemisphereLight(0xffffff, 0x6b6250, 0.6);
    escena.add(this.hemi);

    // Estrellas
    const n = 2600, pos = new Float32Array(n * 3), tam = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const u = Math.random() * 2 - 1, a = Math.random() * Math.PI * 2, r = Math.sqrt(1 - u * u);
      pos[i * 3] = r * Math.cos(a) * 50000; pos[i * 3 + 1] = Math.abs(u) * 50000 + 400; pos[i * 3 + 2] = r * Math.sin(a) * 50000;
      tam[i] = 0.6 + Math.pow(Math.random(), 6) * 2.4;
    }
    const ge = new THREE.BufferGeometry();
    ge.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    ge.setAttribute('tam', new THREE.BufferAttribute(tam, 1));
    this.matEstrellas = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uA: { value: 0 } },
      vertexShader: `attribute float tam; varying float vT; void main(){ vT = tam; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_PointSize = tam * 2.2; }`,
      fragmentShader: `uniform float uA; varying float vT; void main(){ float d = length(gl_PointCoord - 0.5); gl_FragColor = vec4(vec3(1.0, 0.96, 0.9) * (1.0 - smoothstep(0.1, 0.5, d)) * uA * (0.5 + vT * 0.3), 1.0); }`,
    });
    this.estrellas = new THREE.Points(ge, this.matEstrellas);
    this.estrellas.frustumCulled = false;
    this.estrellas.renderOrder = -1;
    escena.add(this.estrellas);

    escena.fog = new THREE.FogExp2(0xbfd4e6, 0.00011);
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this._escenaCielo = new THREE.Scene();
    this._sucio = true;
    this.fijaHora(this.hora);
  }

  /** Hora local (0–24). */
  fijaHora(h) {
    this.hora = ((h % 24) + 24) % 24;
    const t = (this.hora - AMANECE) / (ANOCHECE - AMANECE);               // 0 amanecer … 1 ocaso
    const dia = t >= 0 && t <= 1;
    let elev, az;
    if (dia) { elev = 64 * Math.sin(Math.PI * t); az = 88 + 164 * t; }
    else {                                                                 // el sol bajo el horizonte
      const tn = this.hora > ANOCHECE ? (this.hora - ANOCHECE) / (24 - ANOCHECE + AMANECE) : (this.hora + 24 - ANOCHECE) / (24 - ANOCHECE + AMANECE);
      elev = -40 * Math.sin(Math.PI * tn); az = 252 + 196 * tn;
    }
    this.elev = elev;
    const dir = (e, a, v) => { const er = THREE.MathUtils.degToRad(e), ar = THREE.MathUtils.degToRad(a); return v.set(Math.sin(ar) * Math.cos(er), Math.sin(er), -Math.cos(ar) * Math.cos(er)); };
    const dSol = dir(elev, az, new THREE.Vector3());
    const noche = suave(1.0, -7.0, elev);
    this.noche = noche;
    this.luces = suave(9.0, -1.0, elev);

    // Cielo físico
    const u = this.cielo.material.uniforms;
    u.sunPosition.value.copy(dSol);
    u.rayleigh.value = THREE.MathUtils.lerp(1.1, 2.6, suave(22, 2, elev));
    u.mieCoefficient.value = THREE.MathUtils.lerp(0.0035, 0.012, suave(25, 0, elev));
    u.mieDirectionalG.value = 0.82;
    if (u.cloudCoverage) { u.cloudCoverage.value = 0.36; u.cloudDensity.value = 0.5; u.cloudElevation.value = 0.55; }

    // Color e intensidad del sol según su altura
    const bajo = suave(0, 26, elev);
    mezcla(c(1.0, 0.42, 0.16), c(1.0, 0.95, 0.88), bajo, this.colSol);
    const fuerzaSol = 3.5 * suave(-1.5, 10, elev);
    // Luna: sale cuando el sol se va
    const dLuna = dir(46, 205, new THREE.Vector3());
    if (noche > 0.6) {
      this.dirSol.copy(dLuna);
      this.sol.color.set(0.55, 0.68, 1.0);
      this.sol.intensity = 0.62 * suave(0.6, 1.0, noche);
    } else {
      this.dirSol.copy(dSol);
      this.sol.color.copy(this.colSol);
      this.sol.intensity = fuerzaSol;
    }
    // Colores del cielo para agua, niebla y luz ambiente
    const dCen = c(0.16, 0.36, 0.78), dHor = c(0.62, 0.77, 0.92);
    const aCen = c(0.20, 0.26, 0.50), aHor = c(1.0, 0.55, 0.30);
    const nCen = c(0.010, 0.018, 0.045), nHor = c(0.030, 0.045, 0.095);
    mezcla(aCen, dCen, bajo, this.cenit); mezcla(aHor, dHor, bajo, this.horizonte);
    this.cenit.lerp(nCen, noche); this.horizonte.lerp(nHor, noche);
    mezcla(c(1.0, 0.72, 0.5), c(1, 1, 1), bajo, this.luzAgua).multiplyScalar(THREE.MathUtils.lerp(1.0, 0.035, noche) * (0.35 + 0.65 * suave(-2, 14, elev) + 0.0));
    if (noche > 0.5) this.luzAgua.set(0.03, 0.045, 0.08);
    this.hemi.color.copy(this.cenit).lerp(this.horizonte, 0.45);
    this.hemi.groundColor.copy(this.horizonte).multiplyScalar(0.35).add(c(0.05, 0.045, 0.035));
    this.hemi.intensity = THREE.MathUtils.lerp(THREE.MathUtils.lerp(0.75, 0.36, bajo), 0.9, noche) * (noche > 0.5 ? 5.0 : 1.0);
    this.escena.fog.color.copy(this.horizonte).lerp(this.cenit, 0.25);
    this.escena.fog.density = THREE.MathUtils.lerp(0.00007, 0.00015, suave(20, 0, elev));
    this.matEstrellas.uniforms.uA.value = suave(0.35, 1.0, noche);
    this.renderer.toneMappingExposure = THREE.MathUtils.lerp(THREE.MathUtils.lerp(0.74, 0.50, bajo), 1.15, noche);
    this._sucio = true;
    for (const f of this.alCambiar) f(this);
  }

  /** Mueve la luz del sol (y su mapa de sombras) con el jugador; rehace el reflejo ambiente si cambió la hora. */
  actualiza(camPos, t) {
    const R = this.radioSombra, tex = (2 * R) / this.sol.shadow.mapSize.x;
    const cx = Math.round(camPos.x / tex) * tex, cz = Math.round(camPos.z / tex) * tex;
    this.sol.target.position.set(cx, camPos.y - 2, cz);
    this.sol.position.copy(this.sol.target.position).addScaledVector(this.dirSol, 420);
    this.cielo.position.copy(camPos);
    this.estrellas.position.set(camPos.x, 0, camPos.z);
    const u = this.cielo.material.uniforms;
    if (u.time) u.time.value = t;
    if (this._sucio) {
      this._sucio = false;
      const padre = this.cielo.parent;
      this._escenaCielo.add(this.cielo);
      const guardado = this.cielo.position.clone();
      this.cielo.position.set(0, 0, 0);
      const rt = this.pmrem.fromScene(this._escenaCielo, 0, 1, 500000);
      this.cielo.position.copy(guardado);
      padre.add(this.cielo);
      if (this._env) this._env.dispose();
      this._env = rt;
      this.escena.environment = rt.texture;
      this.escena.environmentIntensity = THREE.MathUtils.lerp(0.34, 0.6, this.noche);
    }
  }
}
