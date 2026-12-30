// RLR · Isla La Encantada — Ricardo López Reyero
// Cielo y hora del día. El sol sale por el este a las 6:00 y se mete por el oeste-suroeste a las 20:30,
// justo frente al restaurante (como pide la biblia). De noche: luna, estrellas y luces cálidas encendidas.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { Firmamento } from './firmamento.js';
import { Nubes } from './nubes.js';

const AMANECE = 6.0, ANOCHECE = 20.5;
const PASO = 8, _x = new THREE.Vector3(), _yy = new THREE.Vector3(), _z = new THREE.Vector3();
const c = (r, g, b) => new THREE.Color(r, g, b);
const mezcla = (a, b, t, o = new THREE.Color()) => o.copy(a).lerp(b, THREE.MathUtils.clamp(t, 0, 1));
const ALBEDO_SUELO = new THREE.Color(0.40, 0.34, 0.23);        // mezcla de arena, cantera y pasto
const suave = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

export class Ambiente {
  constructor(escena, renderer, calidad, captura = false) {
    this.escena = escena;
    this.renderer = renderer;
    this.hora = 20.0;                      // la isla abre al atardecer, con el sol a punto de tocar el mar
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
    // Brillo propio del cielo: al atardecer se baja para que el color no se queme a blanco (como expone un fotógrafo)
    const mc = this.cielo.material;
    mc.uniforms.uBrillo = { value: 1 };
    mc.uniforms.uTope = { value: 1e4 };           // tope al disco del sol: sin él, un reflejo saturado deja manchas negras
    mc.uniforms.uGris = { value: 0 };
    mc.uniforms.uAzul = { value: 0 };             // filtro polarizador, como el de un fotógrafo: de día el cielo toma cuerpo y las nubes resaltan (sólo se ve; no cambia la luz)
    mc.fragmentShader = mc.fragmentShader
      .replace('uniform float mieDirectionalG;', 'uniform float mieDirectionalG;\n\t\tuniform float uBrillo;')
      .replace('uniform float uBrillo;', 'uniform float uBrillo;\n\t\tuniform float uTope;\n\t\tuniform float uGris;\n\t\tuniform float uAzul;')
      .replace('gl_FragColor = vec4( texColor, 1.0 );', 'texColor = mix( texColor, vec3( dot( texColor, vec3( 0.2126, 0.7152, 0.0722 ) ) ), uGris );\n\t\ttexColor *= mix( vec3( 1.0 ), mix( vec3( 0.40, 0.56, 0.74 ), vec3( 0.56, 0.74, 0.95 ), smoothstep( 0.0, 0.45, direction.y ) ) + vec3( 0.55, 0.40, 0.22 ) * pow( max( dot( direction, vSunDirection ), 0.0 ), 14.0 ), uAzul );\n\t\tgl_FragColor = vec4( min( texColor * uBrillo, vec3( uTope ) ), 1.0 );');
    mc.needsUpdate = true;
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

    // Estrellas reales, Vía Láctea y luna (traídas del proyecto «tierra»); y las nubes, con volumen
    this.firmamento = new Firmamento(escena, renderer, calidad.estrellas);
    this.nubes = calidad.nubes ? new Nubes(escena, renderer, calidad.nubes, captura) : null;

    escena.fog = new THREE.FogExp2(0xbfd4e6, 0.00011);
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this._escenaCielo = new THREE.Scene();
    // El suelo también alumbra: arena, pasto y mar devuelven luz cálida hacia los muros, los techos y las caras
    this._suelo = new THREE.Mesh(new THREE.SphereGeometry(300000, 32, 12, 0, Math.PI * 2, Math.PI * 0.503, Math.PI * 0.497), new THREE.MeshBasicMaterial({ side: THREE.BackSide, fog: false, toneMapped: false }));
    this._escenaCielo.add(this._suelo);
    this.revelado = { exposicion: 2.3, balance: new THREE.Vector3(1, 1, 1), halo: 0.045, sat: 1.22, punch: 1.18 };
    this._tinta = new THREE.Color();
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
    this.luces = suave(16.0, -2.0, elev);                                 // se van encendiendo desde la tarde

    // Cielo físico
    const u = this.cielo.material.uniforms;
    u.sunPosition.value.copy(dSol);
    u.rayleigh.value = THREE.MathUtils.lerp(1.1, 4.2, suave(24, 1, elev));
    u.mieCoefficient.value = THREE.MathUtils.lerp(0.0035, 0.0022, suave(25, 0, elev));
    u.mieDirectionalG.value = THREE.MathUtils.lerp(0.82, 0.93, suave(25, 0, elev));
    u.uBrillo.value = THREE.MathUtils.lerp(0.34, 1.0, suave(3, 26, elev));
    u.uAzul.value = this._azul = suave(9, 28, elev);
    if (u.cloudCoverage) u.cloudCoverage.value = 0;                        // las nubes las pinta nubes.js

    // Color e intensidad del sol según su altura
    const bajo = suave(0, 26, elev);
    mezcla(c(1.0, 0.42, 0.16), c(1.0, 0.95, 0.88), bajo, this.colSol);
    const fuerzaSol = 5.2 * suave(-1.5, 10, elev);
    // Luna: sale cuando el sol se va
    const dLuna = dir(42, 128, new THREE.Vector3());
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
    const azul = suave(1.8, -2.8, elev);                                   // la hora azul: metido el sol, la luz la pone el cielo
    this.cenit.lerp(c(0.085, 0.135, 0.34), azul); this.horizonte.lerp(c(0.40, 0.31, 0.44), azul);
    this.cenit.lerp(nCen, noche); this.horizonte.lerp(nHor, noche);
    mezcla(c(1.0, 0.72, 0.5), c(1, 1, 1), bajo, this.luzAgua).multiplyScalar(THREE.MathUtils.lerp(1.0, 0.035, noche) * (0.35 + 0.65 * suave(-2, 14, elev) + 0.0));
    if (noche > 0.5) this.luzAgua.set(0.03, 0.045, 0.08);
    this.hemi.color.copy(this.cenit).lerp(this.horizonte, 0.45 - 0.25 * azul);
    this.hemi.groundColor.copy(this.horizonte).multiplyScalar(0.22).add(c(0.20, 0.165, 0.11).multiplyScalar((1 - noche) * (1 - 0.8 * azul))).add(c(0.02, 0.018, 0.014));
    this.hemi.intensity = THREE.MathUtils.lerp(THREE.MathUtils.lerp(1.5, 0.36, bajo), 0.9, noche) * (noche > 0.5 ? 5.0 : 1.0);
    this.escena.fog.color.copy(this.horizonte).lerp(this.cenit, 0.25).multiplyScalar(1 - 0.52 * noche);      // de noche el mar lejano se funde con un cielo oscuro
    this.escena.fog.density = THREE.MathUtils.lerp(0.00007, 0.00015, suave(20, 0, elev));
    this.renderer.toneMappingExposure = THREE.MathUtils.lerp(THREE.MathUtils.lerp(0.84, 0.50, bajo), 1.15, noche);
    // Revelado: de día balance cálido de película; al ocaso se respeta el dorado; de noche, sombras frías y luces con más halo
    const v = this.revelado;
    v.exposicion = THREE.MathUtils.lerp(THREE.MathUtils.lerp(1.8, 3.1, bajo), 1.6, noche);
    v.balance.set(THREE.MathUtils.lerp(1.0, 1.05, bajo), 1, THREE.MathUtils.lerp(1.0, 0.93, bajo)).lerp(new THREE.Vector3(1, 1, 1), noche);
    v.halo = THREE.MathUtils.lerp(0.045, 0.075, noche); const d = bajo * (1 - noche);
    v.sat = 1.24 - 0.12 * d; v.punch = 1.25 + 0.24 * d; v.vivo = 1.04 + 0.26 * d; v.abre = THREE.MathUtils.lerp(THREE.MathUtils.lerp(1.7, 3.2, bajo), 1.35, noche);
    this.firmamento.fija(this); this.nubes?.fija(this);
    this._sucio = true;
    for (const f of this.alCambiar) f(this);
  }

  /** El mapa de sombras sigue al visitante a saltos de PASO metros medidos en el propio mapa y en un número entero de puntos:
   *  así la orilla de las sombras no tiembla al caminar y lo fijo sólo se redibuja en cada salto (luz/sombras.js). */
  _centraSombra(p) {
    const s = this.sol.shadow, c = s.camera, R = this.radioSombra, z = _z.copy(this.dirSol).normalize(), nueva = !this._c || !this._c.dir.equals(this.dirSol);
    if (nueva) {                                              // con el sol bajo el suelo se ve casi de canto: el mapa se encuadra más angosto y las sombras largas salen más nítidas
      const V = Math.min(R, R * Math.abs(z.y) + 42); Object.assign(c, { left: -R, right: R, top: V, bottom: -V }); c.updateProjectionMatrix(); this._tex = [2 * R / s.mapSize.x, 2 * V / s.mapSize.y];
    }
    const [tx, ty] = this._tex, sx = Math.round(PASO / tx) * tx, sy = Math.round(PASO / 2 / ty) * ty;
    const x = _x.set(0, 1, 0).cross(z).normalize(), y = _yy.crossVectors(z, x), px = p.dot(x), py = p.dot(y), pz = p.dot(z), k = this._c;
    if (!nueva && Math.abs(px - k.x) < sx * 0.75 && Math.abs(py - k.y) < sy * 0.75 && Math.abs(pz - k.z) < 60) return;   // con holgura: parado en la raya no va y viene
    this._c = { x: Math.round(px / sx) * sx, y: Math.round(py / sy) * sy, z: Math.round(pz / 40) * 40, dir: this.dirSol.clone() };
    this.sol.target.position.set(0, 0, 0).addScaledVector(x, this._c.x).addScaledVector(y, this._c.y).addScaledVector(z, this._c.z);
    this.sol.position.copy(this.sol.target.position).addScaledVector(this.dirSol, 420);
  }

  /** Mueve la luz del sol (y su mapa de sombras) con el jugador; rehace el reflejo ambiente si cambió la hora. */
  actualiza(camPos, t) {
    this._centraSombra(camPos);
    this.cielo.position.copy(camPos);
    this.firmamento.actualiza(camPos, t); this.nubes?.actualiza(camPos, t);
    const u = this.cielo.material.uniforms;
    if (u.time) u.time.value = t;
    if (this._sucio) {
      this._sucio = false;
      const padre = this.cielo.parent;
      this._escenaCielo.add(this.cielo);
      const guardado = this.cielo.position.clone();
      this.cielo.position.set(0, 0, 0);
      const ei = THREE.MathUtils.lerp(0.34, 0.6, this.noche);
      const sube = Math.max(0, this.dirSol.y) * this.sol.intensity * 0.7;             // cuánto sol pega en el piso, con algo de sombra repartida
      this._suelo.material.color.copy(this.sol.color).multiplyScalar(sube).add(this._tinta.copy(this.horizonte).multiplyScalar(0.9)).multiply(ALBEDO_SUELO).multiplyScalar(1 / Math.PI / ei);
      u.uTope.value = 14; u.uGris.value = 0.38; u.uAzul.value = 0;
      const rt = this.pmrem.fromScene(this._escenaCielo, 0, 1, 500000);
      u.uTope.value = 1e4; u.uGris.value = 0; u.uAzul.value = this._azul;
      this.cielo.position.copy(guardado);
      padre.add(this.cielo);
      if (this._env) this._env.dispose();
      this._env = rt;
      this.escena.environment = rt.texture;
      this.escena.environmentIntensity = ei;
    }
  }
}
