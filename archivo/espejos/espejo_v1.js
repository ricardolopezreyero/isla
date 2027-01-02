// RLR · Isla La Encantada — Ricardo López Reyero
// Un espejo plano con reflejo real: vuelve a dibujar el mundo desde la cámara reflejada y lo proyecta en el cristal.
// Sigue el método del Reflector de three.js (MIT; recorte oblicuo de Lengyel), adaptado a este mundo:
// funciona con el búfer de profundidad invertido que usa el renderizador y deja ver la capa del cuerpo del visitante.
// Sólo se dibuja el pedazo del mundo que cabe en el cristal, y a la nitidez de la pantalla: se ve fino aunque el espejo
// esté lejos, y lo que no sale en él ni se manda a dibujar. `tope` = lado más grande del reflejo (px).
import * as THREE from 'three';

const _plano = new THREE.Plane(), _n = new THREE.Vector3(), _pe = new THREE.Vector3(), _pc = new THREE.Vector3(), _rot = new THREE.Matrix4();
const _mira = new THREE.Vector3(), _vista = new THREE.Vector3(), _obj = new THREE.Vector3(), _clip = new THREE.Vector4(), _q = new THREE.Vector4(), _tam = new THREE.Vector2();
const ESQUINAS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
let dibujando = false;

export class Espejo extends THREE.Mesh {
  constructor({ tope = 1280, muestras = 0, tinte = 0xe2e8e6, capas = 0 } = {}) {
    const destino = new THREE.WebGLRenderTarget(64, 64, { samples: muestras, type: THREE.HalfFloatType });
    const matriz = new THREE.Matrix4();
    super(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
      name: 'Espejo',
      uniforms: { tReflejo: { value: destino.texture }, uMatriz: { value: matriz }, uTinte: { value: new THREE.Color(tinte) }, uParte: { value: new THREE.Vector4(1, 1, 1, 1) } },
      vertexShader: /* glsl */`uniform mat4 uMatriz; varying vec4 vUv;
        void main(){ vUv = uMatriz * vec4(position, 1.0); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */`uniform sampler2D tReflejo; uniform vec3 uTinte; uniform vec4 uParte; varying vec4 vUv;
        void main(){ gl_FragColor = vec4(texture2D(tReflejo, min(vUv.xy / vUv.w * uParte.xy, uParte.zw)).rgb * uTinte, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    }));
    this.destino = destino; this.matriz = matriz; this.capas = capas; this.tope = tope;
    this.cam = new THREE.PerspectiveCamera();
  }

  /** Recorta la cámara reflejada al rectángulo que ocupa el cristal y ajusta a él los pixeles del reflejo. Dice si se alcanza a ver. */
  _recorta(renderer) {
    const c = this.cam, e = c.projectionMatrix.elements; let x0 = 1, x1 = -1, y0 = 1, y1 = -1;
    for (const [x, y] of ESQUINAS) {
      _q.set(x, y, 0, 1).applyMatrix4(this.matrixWorld).applyMatrix4(c.matrixWorldInverse).applyMatrix4(c.projectionMatrix);
      if (_q.w < 0.02) { x0 = y0 = -1; x1 = y1 = 1; break; }        // una esquina quedó atrás de los ojos: la pantalla entera
      x0 = Math.min(x0, _q.x / _q.w); x1 = Math.max(x1, _q.x / _q.w); y0 = Math.min(y0, _q.y / _q.w); y1 = Math.max(y1, _q.y / _q.w);
    }
    x0 = Math.max(-1, x0 - 0.004); y0 = Math.max(-1, y0 - 0.004); x1 = Math.min(1, x1 + 0.004); y1 = Math.min(1, y1 + 0.004);
    if (x1 - x0 < 0.004 || y1 - y0 < 0.004) return false;
    const sx = 2 / (x1 - x0), sy = 2 / (y1 - y0), tx = -(x1 + x0) / (x1 - x0), ty = -(y1 + y0) / (y1 - y0);
    for (let i = 0; i < 16; i += 4) { e[i] = e[i] * sx + e[i + 3] * tx; e[i + 1] = e[i + 1] * sy + e[i + 3] * ty; }
    renderer.getDrawingBufferSize(_tam); const d = this.destino, W = Math.min(this.tope, _tam.x), H = Math.min(this.tope, _tam.y);
    if (d.width !== W || d.height !== H) d.setSize(W, H);
    const k = Math.min(1, W / (_tam.x / sx), H / (_tam.y / sy)), w = Math.max(8, Math.min(W, Math.round(_tam.x / sx * k))), h = Math.max(8, Math.min(H, Math.round(_tam.y / sy * k)));
    d.viewport.set(0, 0, w, h); d.scissor.set(0, 0, w, h); d.scissorTest = true;
    this.material.uniforms.uParte.value.set(w / W, h / H, (w - 0.5) / W, (h - 0.5) / H); return true;
  }

  onBeforeRender(renderer, escena, camara) {
    if (dibujando) return;                                           // un espejo no se dibuja dentro de otro
    const c = this.cam;
    _pe.setFromMatrixPosition(this.matrixWorld); _pc.setFromMatrixPosition(camara.matrixWorld);
    _rot.extractRotation(this.matrixWorld);
    _n.set(0, 0, 1).applyMatrix4(_rot);
    _vista.subVectors(_pe, _pc);
    if (_vista.dot(_n) > 0) return;                                  // se ve por detrás
    _vista.reflect(_n).negate().add(_pe);
    _rot.extractRotation(camara.matrixWorld);
    _mira.set(0, 0, -1).applyMatrix4(_rot).add(_pc);
    _obj.subVectors(_pe, _mira).reflect(_n).negate().add(_pe);
    c.position.copy(_vista);
    c.up.set(0, 1, 0).applyMatrix4(_rot).reflect(_n);
    c.lookAt(_obj);
    c.near = camara.near; c.far = camara.far; c.fov = camara.fov; c.aspect = camara.aspect;
    c._reversedDepth = camara.reversedDepth === true;               // que el renderizador no la recalcule
    c.layers.mask = camara.layers.mask | this.capas;
    c.updateMatrixWorld();
    c.projectionMatrix.copy(camara.projectionMatrix);
    if (!this._recorta(renderer)) return;
    this.matriz.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse).multiply(this.matrixWorld);

    // Recorte oblicuo: el plano cercano de la cámara reflejada se vuelve el plano del espejo
    const e = c.projectionMatrix.elements, n = c.near, f = c.far;
    e[10] = -(f + n) / (f - n); e[14] = -2 * f * n / (f - n);       // proyección normal (sin invertir) para hacer la cuenta
    _plano.setFromNormalAndCoplanarPoint(_n, _pe).applyMatrix4(c.matrixWorldInverse);
    _clip.set(_plano.normal.x, _plano.normal.y, _plano.normal.z, _plano.constant);
    _q.set((Math.sign(_clip.x) + e[8]) / e[0], (Math.sign(_clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]);
    _clip.multiplyScalar(2 / _clip.dot(_q));
    e[2] = _clip.x; e[6] = _clip.y; e[10] = _clip.z + 1 - 0.003; e[14] = _clip.w;
    if (c._reversedDepth) { e[2] = (e[3] - e[2]) / 2; e[6] = (e[7] - e[6]) / 2; e[10] = (e[11] - e[10]) / 2; e[14] = (e[15] - e[14]) / 2; }
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert();

    dibujando = true; this.visible = false;
    const antes = renderer.getRenderTarget(), sombras = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false;
    renderer.setRenderTarget(this.destino);
    renderer.state.buffers.depth.setMask(true);
    if (renderer.autoClear === false) renderer.clear();
    renderer.render(escena, c);
    renderer.shadowMap.autoUpdate = sombras;
    renderer.setRenderTarget(antes);
    this.visible = true; dibujando = false;
  }

  dispose() { this.destino.dispose(); this.material.dispose(); this.geometry.dispose(); }
}
