// RLR · Isla La Encantada — Ricardo López Reyero
// El firmamento real de la isla, traído del proyecto «tierra» (herramientas/estudio/cielo_tierra.py):
//   · las estrellas del catálogo HYG que se ven desde la latitud de la isla, cada una en su lugar, color y brillo, y detrás un polvo de
//     miles más tenues, sorteadas y apretadas hacia la Vía Láctea; · su reflejo en el mar; · la Vía Láctea con sus nubes oscuras;
//   · una estrella fugaz de vez en cuando; · la luna; · el arrebol. Las nubes van aparte, en nubes.js (de noche se despejan).
// Ninguna estrella mide menos que un par de puntos de pantalla: por eso no hierven al girar. Cuántas hay, en nucleo/ajustes.js (estrellas).
// El cielo gira con la hora: a las 22:00 el centro de la Vía Láctea queda al sur, sobre el mar de la playa.
import * as THREE from 'three';
import { imagenDe } from '../nucleo/red.js';
import { sorteo } from '../nucleo/sorteo.js';

/** Textura que se entrega ya y se llena cuando llega su imagen. */
const laminaDe = url => { const t = new THREE.Texture(); imagenDe(url).then(i => { t.image = i; t.needsUpdate = true; }).catch(err => console.error('[firmamento]', url, err)); return t; };

const RADIO = 50000;             // a qué distancia se pinta la bóveda (dentro del plano lejano de la cámara)
const suave = (a, b, x) => { const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

const azarDe = n => { const x = Math.sin(n * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); }, punto = (v, az, h) => { v.x = Math.sin(az) * Math.cos(h); v.y = Math.sin(h); v.z = -Math.cos(az) * Math.cos(h); };

export class Firmamento {
  /** cuantas = CALIDADES[…].estrellas */
  constructor(escena, renderer, cuantas = { polvo: 0, espejo: 400 }) {
    this.renderer = renderer; this.cuantas = cuantas; this.capas = [];
    this.lat = THREE.MathUtils.degToRad(23.44);
    this.res = new THREE.Vector2(1280, 720);
    this.uA = { value: 0 };            // cuánto se ven las estrellas (0 de día … 1 noche cerrada)
    this.uVia = { value: 0 };          // la Vía Láctea y el polvo salen después: con la noche ya cerrada
    this.uT = { value: 0 };
    this.giro = new THREE.Matrix4();   // ecuatorial → mundo (según la hora)
    this.ecuatorial = new THREE.Group();
    this.ecuatorial.matrixAutoUpdate = false;
    this.ecuatorial.name = 'Firmamento';
    escena.add(this.ecuatorial);
    this._viaLactea();
    this._arrebol(escena);
    this._luna(escena);
    this._estrellas(escena);
    fetch('./datos/cielo.json').then(r => r.json()).then(j => { this.lat = THREE.MathUtils.degToRad(j.lat); }).catch(() => {});
  }

  async _estrellas(escena) {
    try {
      const buf = await (await fetch('./datos/estrellas.bin')).arrayBuffer();
      const n = new Uint32Array(buf, 0, 1)[0];
      const dir16 = new Int16Array(buf.slice(4, 4 + n * 6)), col = new Uint8Array(buf, 4 + n * 6, n * 4);
      // Primero las del catálogo, de la más brillante a la más tenue; detrás, el polvo
      const orden = Uint32Array.from({ length: n }, (_, i) => i).sort((a, b) => col[a * 4 + 3] - col[b * 4 + 3]), P = this.cuantas.polvo, dir = new Float32Array((n + P) * 3), tono = new Uint8Array((n + P) * 4);
      orden.forEach((de, i) => { for (let k = 0; k < 3; k++) dir[i * 3 + k] = dir16[de * 3 + k] / 32767; for (let k = 0; k < 4; k++) tono[i * 4 + k] = col[de * 4 + k]; });
      this._polvo(dir, tono, n, P);
      const g = this._cuadritos(dir, tono), usa = { uA: this.uA, uVia: this.uVia, uT: this.uT, uRes: { value: this.res }, tVia: { value: this.texVia }, uGiro: { value: this.giro } };
      const comun = /* glsl */`
          attribute vec3 aDir; attribute vec4 aCol; uniform vec2 uRes; uniform float uA, uVia, uT; uniform sampler2D tVia; uniform mat4 uGiro;
          varying vec3 vCol; varying vec2 vUv; varying float vB;
          // Luz de una estrella según su magnitud. Entre la más brillante y el polvo hay unas mil veces
          float luzDe(float mag){ return 3.0 * pow(10.0, -0.4 * 0.86 * (mag - 2.0)); }`;
      const pinta = /* glsl */`
          varying vec3 vCol; varying vec2 vUv; varying float vB;
          void main(){ float d = dot(vUv, vUv); if (d > 1.0) discard; float l = exp(-d * 5.0) - 0.0067; gl_FragColor = vec4(mix(vCol, vec3(1.0), 0.45 * exp(-d * 9.0)) * vB * l, 1.0);
            #ifdef TONE_MAPPING
              gl_FragColor.rgb = min(gl_FragColor.rgb, vec3(1.0));      // sin revelado (calidad baja) no hay quien recoja lo que pase de blanco
            #endif
            #include <colorspace_fragment>
          }`;
      const estrellas = this._malla(g, usa, /* glsl */`${comun}
          void main(){
            vec3 d = normalize(mat3(uGiro) * aDir); float mag = -1.5 + aCol.a * 13.0, l = luzDe(mag);
            float aire = smoothstep(-0.005, 0.16, d.y), azar = fract(aDir.x * 91.7 + aDir.z * 37.3);          // el aire apaga las de abajo
            if (mag > 7.0) l *= uVia; if (mag > 8.02) { vec2 uv = vec2(0.5 - atan(aDir.y, aDir.x) / 6.2831853, 0.5 + asin(clamp(aDir.z, -1.0, 1.0)) / 3.1415927); l *= mix(1.8, 7.0, smoothstep(0.10, 0.62, dot(textureLod(tVia, uv, 2.0).rgb, vec3(0.3333)))); }      // el polvo sigue las nubes claras y oscuras de la Vía Láctea
            float titila = 1.0 + mix(0.34, 0.07, smoothstep(0.03, 0.55, d.y)) * sin(uT * (2.0 + azar * 5.0) + azar * 157.0) * sin(uT * (0.7 + azar) + azar * 63.0);
            float quiero = (0.9 + 2.2 * pow(l, 0.32)) * uRes.y / 1000.0, px = max(quiero, 2.0);          // nunca menos de dos puntos de radio: lo que le falta de tamaño se le quita de luz
            vB = l * aire * titila * uA * min(quiero * quiero / (px * px) * 1.5, 1.0) * 1.6; vCol = pow(aCol.rgb, vec3(1.35)) / max(max(aCol.r, max(aCol.g, aCol.b)), 0.01); vUv = position.xy;
            vec4 clip = projectionMatrix * viewMatrix * vec4(cameraPosition + d * ${RADIO.toFixed(1)}, 1.0); clip.xy += position.xy * px / uRes * 2.0 * clip.w;
            gl_Position = d.y < -0.02 || vB < 0.0004 ? vec4(2.0, 2.0, 2.0, 1.0) : clip;
          }`, pinta, -3, 'Estrellas');
      // Su reflejo: las más brillantes, vistas en el espejo del agua, alargadas hacia ti y temblando con las olas
      const espejo = this._malla(this._cuadritos(dir, tono, this.cuantas.espejo), usa, /* glsl */`${comun}
          void main(){
            vec3 d = normalize(mat3(uGiro) * aDir); float l = luzDe(-1.5 + aCol.a * 13.0), azar = fract(aDir.x * 91.7 + aDir.z * 37.3), arriba = d.y;
            d.y = -d.y; d.y += 0.020 * sin(uT * (0.8 + azar) + azar * 40.0) * (0.3 + arriba); d.x += 0.010 * sin(uT * (0.6 + azar * 0.7) + azar * 90.0); d = normalize(d);
            float lejos = cameraPosition.y / max(-d.y, 0.001), rasa = 1.0 - min(arriba, 1.0), brillo = (0.05 + 0.55 * rasa * rasa * rasa) * smoothstep(0.01, 0.14, arriba);
            vB = l * brillo * uA * (0.35 + 0.65 * abs(sin(uT * (1.1 + azar * 1.7) + azar * 120.0))) * 0.40 * smoothstep(45.0, 6.0, cameraPosition.y);          // sólo cerca del agua: desde lo alto se vería como lluvia
            vCol = pow(aCol.rgb, vec3(1.35)); vUv = position.xy;
            float px = max((0.9 + 1.5 * pow(l, 0.30)) * uRes.y / 1000.0, 1.8);
            vec4 clip = projectionMatrix * viewMatrix * vec4(cameraPosition + d * lejos, 1.0); clip.xy += position.xy * vec2(px * 1.25, px * (1.6 + 1.3 * rasa)) / uRes * 2.0 * clip.w;
            gl_Position = cameraPosition.y < 0.3 || d.y > -0.004 || lejos > 30000.0 || vB < 0.0015 ? vec4(2.0, 2.0, 2.0, 1.0) : clip;
          }`, pinta, 2.5, 'Estrellas en el mar');
      for (const m of [estrellas, espejo]) { this.capas.push({ g: m.geometry, n: m.geometry.instanceCount }); escena.add(m); }
      this._cuantas();
      this.estrellas = n;
    } catch (err) { console.error('[firmamento] estrellas', err); }
  }

  /** Cuadritos que siempre miran a la cámara, uno por estrella (todas en una sola llamada). */
  _cuadritos(dir, tono, n = dir.length / 3) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('aDir', new THREE.InstancedBufferAttribute(dir.subarray(0, n * 3), 3)); g.setAttribute('aCol', new THREE.InstancedBufferAttribute(tono.subarray(0, n * 4), 4, true)); g.instanceCount = n; return g;
  }

  _malla(g, uniforms, vertexShader, fragmentShader, orden, nombre) {
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.frustumCulled = false; m.renderOrder = orden; m.name = nombre; return m;
  }

  /** El polvo: estrellas que no están en el catálogo, sorteadas siempre igual. Apretadas en la franja de la Vía Láctea y más hacia su centro. */
  _polvo(dir, tono, desde, cuantas) {
    const r = sorteo(2209), polo = [-0.8677, -0.1981, 0.4559], centro = [-0.0549, -0.8734, -0.4839];      // en coordenadas del cielo (J2000)
    for (let i = desde; i < desde + cuantas; i++) {
      let x, y, z, a, hay; do { z = r() * 2 - 1; a = r() * 6.2831853; const q = Math.sqrt(1 - z * z); x = q * Math.cos(a); y = q * Math.sin(a);
        const b = Math.abs(x * polo[0] + y * polo[1] + z * polo[2]), c = x * centro[0] + y * centro[1] + z * centro[2]; hay = 0.16 + 0.84 * Math.exp(-b * 6.5) * (0.62 + 0.38 * c); } while (r() > hay || z < -0.92);
      dir[i * 3] = x; dir[i * 3 + 1] = y; dir[i * 3 + 2] = z; const t = r(), m = 8.15 + 1.75 * Math.sqrt(r()), k = i * 4;
      if (t < 0.42) { tono[k] = 196; tono[k + 1] = 214; tono[k + 2] = 255; } else if (t < 0.76) { tono[k] = 255; tono[k + 1] = 250; tono[k + 2] = 240; } else { tono[k] = 255; tono[k + 1] = 218; tono[k + 2] = 164; }
      tono[k + 3] = Math.round((m + 1.5) / 13 * 255);
    }
  }

  /** De día no se dibujan (queda una, invisible, para que su programa ya esté listo al anochecer). */
  _cuantas() { const si = this.uA.value > 0.003; for (const c of this.capas) c.g.instanceCount = si ? c.n : 1; }

  _viaLactea() {
    const tex = laminaDe('./tex/via_lactea.jpg');
    tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; this.texVia = tex;
    tex.wrapS = THREE.RepeatWrapping;
    const m = new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { tVia: { value: tex }, uA: this.uA, uVia: this.uVia, uFugaz: this.uFugaz = { value: new THREE.Vector4() }, uCola: this.uCola = { value: new THREE.Vector3() } },
      vertexShader: /* glsl */`
        varying vec3 vEq, vD;
        void main(){ vEq = normalize(position); vec4 w = modelMatrix * vec4(position, 1.0); vD = w.xyz - cameraPosition; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: /* glsl */`
        uniform sampler2D tVia; uniform float uA, uVia; uniform vec4 uFugaz; uniform vec3 uCola; varying vec3 vEq, vD;
        void main(){
          vec3 d = normalize(vEq), w = normalize(vD); float alto = w.y;
          vec2 uv = vec2(0.5 - atan(d.y, d.x) / 6.2831853, 0.5 + asin(clamp(d.z, -1.0, 1.0)) / 3.1415927);
          vec3 c = textureLod(tVia, uv, 0.0).rgb; float l = dot(c, vec3(0.3333)), junto = dot(textureLod(tVia, uv, 5.0).rgb, vec3(0.3333));
          c = mix(vec3(l), c, 0.62) * vec3(0.96, 0.98, 1.08); c = pow(c, vec3(1.8)) * 0.30 * clamp(pow((l + 0.03) / (junto + 0.03), 1.5), 0.12, 1.8);      // las nubes oscuras se marcan contra lo que tienen junto
          c = c * uVia * smoothstep(0.0, 0.26, alto) + mix(vec3(0.0062, 0.0122, 0.0300), vec3(0.0012, 0.0029, 0.0098), smoothstep(-0.02, 0.42, alto));   // negro azulado y limpio, sin velo
          if (uFugaz.w > 0.0) { vec3 ab = uCola - uFugaz.xyz, p = w - uFugaz.xyz; float h = clamp(dot(p, ab) / dot(ab, ab), 0.0, 1.0), e = length(p - ab * h) / (length(fwidth(w)) * mix(0.85, 0.45, h)); c += vec3(0.80, 0.92, 1.0) * uFugaz.w * exp(-e * e) * (1.0 - h) * (1.0 - h); }      // la estrella fugaz: una raya que se apaga hacia la cola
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
    this.uA.value = suave(0.30, 1.0, amb.noche); this.uVia.value = suave(0.78, 1.0, amb.noche);
    // Hora sideral local: 17.6 h a las 22:00 (cielo de verano: el corazón de la Vía Láctea al sur)
    const tsl = ((amb.hora - 22) * 1.00274 + 17.6) * Math.PI / 12;
    const cf = Math.cos(this.lat), sf = Math.sin(this.lat);
    const M = new THREE.Matrix4().set(0, 1, 0, 0, cf, 0, sf, 0, sf, 0, -cf, 0, 0, 0, 0, 1);
    this.giro.copy(M).multiply(new THREE.Matrix4().makeRotationZ(-tsl));
    this.uArrebol.uSol.value.copy(amb.dirSol);
    this.uArrebol.uF.value = suave(22, 5, amb.elev) * suave(-9, -1, amb.elev) * (1 - suave(0.5, 0.95, amb.noche));
    this.arrebol.visible = this.uArrebol.uF.value > 0.01;
    this.luna.material.opacity = suave(0.4, 0.9, amb.noche);
    this.luna.visible = amb.noche > 0.4; this._cuantas();
  }

  actualiza(camPos, t) {
    this.uT.value = t;
    this.renderer.getDrawingBufferSize(this.res);
    this.ecuatorial.matrix.copy(this.giro).setPosition(camPos);
    this.ecuatorial.matrixWorldNeedsUpdate = true;
    // Una estrella fugaz más o menos cada minuto: su lugar y su rumbo salen del reloj, sin guardar nada
    const F = this.uFugaz.value, v = Math.floor(t / 53), q = azarDe(v), edad = t - v * 53 - 8 - q * 34, dura = 0.55 + 0.5 * azarDe(v + 0.3); F.w = 0;
    if (this.uA.value > 0.5 && edad > 0 && edad < dura) {
      const az = azarDe(v + 0.7) * 6.2831853, h = 0.45 + 0.65 * azarDe(v + 0.9), va = (azarDe(v + 0.5) - 0.5) * 0.9, x = edad / dura; punto(F, az + va * x, h - 0.26 * x); punto(this.uCola.value, az + va * Math.max(x - 0.75, 0), h - 0.26 * Math.max(x - 0.75, 0)); F.w = 1.6 * Math.sin(Math.PI * Math.min(x * 1.15, 1));
    }
    this.luna.position.copy(camPos).addScaledVector(this.dirLuna, RADIO * 0.98);
  }
}
