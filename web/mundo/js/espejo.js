// RLR · Isla La Encantada — Ricardo López Reyero
// Un espejo plano con reflejo real: vuelve a dibujar el mundo desde la cámara reflejada y lo proyecta en el cristal.
// Sigue el método del Reflector de three.js (MIT; recorte oblicuo de Lengyel), adaptado a este mundo:
// funciona con el búfer de profundidad invertido que usa el renderizador y deja ver la capa del cuerpo del visitante.
import * as THREE from 'three';

const _plano = new THREE.Plane(), _n = new THREE.Vector3(), _pe = new THREE.Vector3(), _pc = new THREE.Vector3(), _rot = new THREE.Matrix4();
const _mira = new THREE.Vector3(), _vista = new THREE.Vector3(), _obj = new THREE.Vector3(), _clip = new THREE.Vector4(), _q = new THREE.Vector4();
let dibujando = false;

export class Espejo extends THREE.Mesh {
  constructor({ ancho = 768, alto = 1024, tinte = 0xe2e8e6, capas = 0 } = {}) {
    const destino = new THREE.WebGLRenderTarget(ancho, alto, { samples: 0, type: THREE.HalfFloatType });
    const matriz = new THREE.Matrix4();
    super(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
      name: 'Espejo',
      uniforms: { tReflejo: { value: destino.texture }, uMatriz: { value: matriz }, uTinte: { value: new THREE.Color(tinte) } },
      vertexShader: /* glsl */`uniform mat4 uMatriz; varying vec4 vUv;
        void main(){ vUv = uMatriz * vec4(position, 1.0); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */`uniform sampler2D tReflejo; uniform vec3 uTinte; varying vec4 vUv;
        void main(){ gl_FragColor = vec4(texture2DProj(tReflejo, vUv).rgb * uTinte, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    }));
    this.destino = destino; this.matriz = matriz; this.capas = capas;
    this.cam = new THREE.PerspectiveCamera();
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
