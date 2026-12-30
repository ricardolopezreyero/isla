// RLR · Isla La Encantada — Ricardo López Reyero
// El firmamento real de la isla, traído del proyecto «tierra» (herramientas/estudio/cielo_tierra.py):
//   · las estrellas del catálogo HYG que se ven desde la latitud de la isla, cada una en su lugar, color y brillo;
//   · el resplandor de la Vía Láctea; · la luna; · el arrebol. Las nubes van aparte, en nubes.js.
// El cielo gira con la hora: a las 22:00 el centro de la Vía Láctea queda al sur, sobre el mar de la playa.
import * as THREE from 'three';
import { imagenDe } from '../nucleo/red.js';

/** Textura que se entrega ya y se llena cuando llega su imagen. */
const laminaDe = url => { const t = new THREE.Texture(); imagenDe(url).then(i => { t.image = i; t.needsUpdate = true; }).catch(err => console.error('[firmamento]', url, err)); return t; };

const RADIO = 50000;             // a qué distancia se pinta la bóveda (dentro del plano lejano de la cámara)
const suave = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

export class Firmamento {
  constructor(escena, renderer) {
    this.renderer = renderer;
    this.lat = THREE.MathUtils.degToRad(23.44);
    this.res = new THREE.Vector2(1280, 720);
    this.uA = { value: 0 };            // cuánto se ven las estrellas (0 de día … 1 noche cerrada)
    this.uT = { value: 0 };
    this.giro = new THREE.Matrix4();   // ecuatorial → mundo (según la hora)
    this.ecuatorial = new THREE.Group();
    this.ecuatorial.matrixAutoUpdate = false;
    this.ecuatorial.name = 'Firmamento';
    escena.add(this.ecuatorial);
    this._viaLactea();
    this._arrebol(escena);
    this._luna(escena);
    this._estrellas();
    fetch('./datos/cielo.json').then(r => r.json()).then(j => { this.lat = THREE.MathUtils.degToRad(j.lat); }).catch(() => {});
  }

  async _estrellas() {
    try {
      const buf = await (await fetch('./datos/estrellas.bin')).arrayBuffer();
      const n = new Uint32Array(buf, 0, 1)[0];
      const dir16 = new Int16Array(buf.slice(4, 4 + n * 6)), col = new Uint8Array(buf, 4 + n * 6, n * 4);
      const dir = new Float32Array(n * 3);
      for (let i = 0; i < n * 3; i++) dir[i] = dir16[i] / 32767;
      // Cuadritos instanciados (uno por estrella) que siempre miran a la cámara
      const g = new THREE.InstancedBufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
      g.setIndex([0, 1, 2, 0, 2, 3]);
      g.setAttribute('aDir', new THREE.InstancedBufferAttribute(dir, 3));
      g.setAttribute('aCol', new THREE.InstancedBufferAttribute(col, 4, true));
      g.instanceCount = n;
      const m = new THREE.ShaderMaterial({
        transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
        uniforms: { uA: this.uA, uT: this.uT, uRes: { value: this.res } },
        vertexShader: /* glsl */`
          attribute vec3 aDir; attribute vec4 aCol;
          uniform vec2 uRes; uniform float uA, uT;
          varying vec3 vCol; varying vec2 vUv; varying float vB;
          void main(){
            vec3 d = normalize(mat3(modelMatrix) * aDir);
            vec4 clip = projectionMatrix * viewMatrix * vec4(cameraPosition + d * ${RADIO.toFixed(1)}, 1.0);
            float mag = -1.5 + aCol.a * 13.0;
            float flujo = pow(10.0, -0.4 * (mag - 2.0));                    // 1 en magnitud 2
            float px = clamp(1.25 + 1.5 * pow(flujo, 0.36), 1.25, 7.5) * uRes.y / 900.0;
            float horizonte = smoothstep(-0.01, 0.2, d.y);                   // el aire apaga las de abajo
            float titila = 0.86 + 0.14 * sin(uT * (1.5 + fract(aDir.x * 91.7) * 5.0) + aDir.y * 157.0) * (1.0 - 0.6 * horizonte + 0.6 * (1.0 - d.y));
            vB = clamp(pow(flujo, 0.5), 0.045, 2.2) * horizonte * titila * uA;
            vCol = mix(vec3(1.0), aCol.rgb, 0.75); vUv = position.xy;
            clip.xy += position.xy * px / uRes * 2.0 * clip.w;
            gl_Position = clip;
          }`,
        fragmentShader: /* glsl */`
          varying vec3 vCol; varying vec2 vUv; varying float vB;
          void main(){ float d = dot(vUv, vUv); gl_FragColor = vec4(vCol * vB * exp(-d * 4.5) * 1.9, 1.0);
          gl_FragColor.rgb = pow(max(gl_FragColor.rgb, 0.0), vec3(1.7)) * 0.9;
          #include <colorspace_fragment>
        }`,
      });
      const estrellas = new THREE.Mesh(g, m);
      estrellas.frustumCulled = false;
      estrellas.renderOrder = -3;
      this.ecuatorial.add(estrellas);
      this.estrellas = n;
    } catch (err) { console.error('[firmamento] estrellas', err); }
  }

  _viaLactea() {
    const tex = laminaDe('./tex/via_lactea.jpg');
    tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
    tex.wrapS = THREE.RepeatWrapping;
    const m = new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { tVia: { value: tex }, uA: this.uA },
      vertexShader: /* glsl */`
        varying vec3 vEq; varying float vAlto;
        void main(){ vEq = normalize(position); vec4 w = modelMatrix * vec4(position, 1.0); vAlto = normalize(w.xyz - cameraPosition).y; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: /* glsl */`
        uniform sampler2D tVia; uniform float uA; varying vec3 vEq; varying float vAlto;
        void main(){
          vec3 d = normalize(vEq);
          vec2 uv = vec2(0.5 - atan(d.y, d.x) / 6.2831853, 0.5 + asin(clamp(d.z, -1.0, 1.0)) / 3.1415927);
          vec3 c = texture2D(tVia, uv).rgb;
          c = mix(vec3(dot(c, vec3(0.3333))), c, 0.7) * vec3(0.92, 0.97, 1.1); c = pow(c, vec3(1.9)) * 0.30;   // a simple vista: una bruma, no una foto de larga exposición
          c = c * smoothstep(0.0, 0.3, vAlto) + mix(vec3(0.020, 0.034, 0.062), vec3(0.0042, 0.0082, 0.021), smoothstep(-0.02, 0.55, vAlto));   // resplandor del aire: la noche es azul, no negra
          gl_FragColor = vec4(c * uA, 1.0);
          #include <colorspace_fragment>
        }`,
    });
    const esfera = new THREE.Mesh(new THREE.SphereGeometry(RADIO * 1.04, 48, 24), m);
    esfera.frustumCulled = false;
    esfera.renderOrder = -4;
    this.ecuatorial.add(esfera);
  }

  /** El arrebol: la franja naranja y rosa que enciende el horizonte cuando el sol está bajo. */
  _arrebol(escena) {
    this.uArrebol = { uSol: { value: new THREE.Vector3(0, 1, 0) }, uF: { value: 0 } };
    const m = new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false, uniforms: this.uArrebol,
      vertexShader: /* glsl */`varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix * viewMatrix * vec4(cameraPosition + position, 1.0); }`,
      fragmentShader: /* glsl */`
        uniform vec3 uSol; uniform float uF; varying vec3 vD;
        void main(){
          vec3 d = normalize(vD);
          float h = max(d.y, 0.0);
          float lado = 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), normalize(uSol.xz + 1e-5));      // 1 hacia el sol
          float cerca = max(dot(d, uSol), 0.0);
          vec3 brasa = mix(vec3(1.0, 0.50, 0.42), vec3(1.0, 0.42, 0.10), lado * lado);
          vec3 alto = mix(vec3(0.62, 0.38, 0.62), vec3(1.0, 0.56, 0.40), lado);
          float aBrasa = exp(-h * mix(9.0, 4.2, lado)) * mix(0.55, 0.95, lado);
          float aAlto = exp(-h * 1.9) * 0.42;
          vec3 col = (brasa * aBrasa * 1.25 + alto * aAlto * 0.62) / max(aBrasa + aAlto, 1e-3);
          float a = clamp(aBrasa + aAlto, 0.0, 0.92) * uF * (1.0 - 0.85 * pow(cerca, 60.0)) * step(-0.02, d.y);
          col += vec3(1.0, 0.60, 0.22) * pow(cerca, 12.0) * 1.6;                                 // resplandor alrededor del sol
          gl_FragColor = vec4(col, a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    this.arrebol = new THREE.Mesh(new THREE.SphereGeometry(RADIO * 1.1, 48, 24), m);
    this.arrebol.frustumCulled = false;
    this.arrebol.renderOrder = -6;
    escena.add(this.arrebol);
  }

  _luna(escena) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 256;
    const g = cv.getContext('2d');
    const halo = g.createRadialGradient(128, 128, 40, 128, 128, 128);
    halo.addColorStop(0, 'rgba(190,205,255,0.55)'); halo.addColorStop(0.45, 'rgba(120,150,230,0.12)'); halo.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = halo; g.fillRect(0, 0, 256, 256);
    g.save(); g.beginPath(); g.arc(128, 128, 46, 0, 7); g.clip();
    const cara = g.createRadialGradient(112, 110, 6, 128, 128, 50);
    cara.addColorStop(0, '#fffdf2'); cara.addColorStop(1, '#d9dbe0');
    g.fillStyle = cara; g.fillRect(0, 0, 256, 256);
    let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(120,126,140,${0.10 + r() * 0.16})`; g.beginPath(); g.ellipse(92 + r() * 72, 92 + r() * 72, 5 + r() * 15, 4 + r() * 11, r() * 3, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(8,10,20,0.9)'; g.beginPath(); g.arc(168, 118, 46, 0, 7); g.fill();      // luna creciente gibosa
    g.restore();
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    this.luna = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false }));
    this.luna.scale.setScalar(RADIO * 0.13);
    this.luna.renderOrder = -2;
    this.dirLuna = new THREE.Vector3(Math.sin(128 * Math.PI / 180) * Math.cos(42 * Math.PI / 180), Math.sin(42 * Math.PI / 180), -Math.cos(128 * Math.PI / 180) * Math.cos(42 * Math.PI / 180));
    escena.add(this.luna);
  }

  /** Al cambiar la hora: gira el cielo y ajusta la luz de estrellas y luna. */
  fija(amb) {
    this.uA.value = suave(0.25, 0.95, amb.noche);
    // Hora sideral local: 17.6 h a las 22:00 (cielo de verano: el corazón de la Vía Láctea al sur)
    const tsl = ((amb.hora - 22) * 1.00274 + 17.6) * Math.PI / 12;
    const cf = Math.cos(this.lat), sf = Math.sin(this.lat);
    const M = new THREE.Matrix4().set(0, 1, 0, 0, cf, 0, sf, 0, sf, 0, -cf, 0, 0, 0, 0, 1);
    this.giro.copy(M).multiply(new THREE.Matrix4().makeRotationZ(-tsl));
    this.uArrebol.uSol.value.copy(amb.dirSol);
    this.uArrebol.uF.value = suave(22, 5, amb.elev) * suave(-9, -1, amb.elev) * (1 - suave(0.5, 0.95, amb.noche));
    this.arrebol.visible = this.uArrebol.uF.value > 0.01;
    this.luna.material.opacity = suave(0.4, 0.9, amb.noche);
    this.luna.visible = amb.noche > 0.4;
  }

  actualiza(camPos, t) {
    this.uT.value = t;
    this.renderer.getDrawingBufferSize(this.res);
    this.ecuatorial.matrix.copy(this.giro).setPosition(camPos);
    this.ecuatorial.matrixWorldNeedsUpdate = true;
    this.luna.position.copy(camPos).addScaledVector(this.dirLuna, RADIO * 0.98);
  }
}
