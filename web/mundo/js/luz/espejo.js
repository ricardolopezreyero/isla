// RLR · Isla La Encantada — Ricardo López Reyero
// Un cristal con reflejo real: vuelve a dibujar el mundo desde la cámara reflejada y lo proyecta en la luna.
// Sigue el método del Reflector de three.js (MIT; recorte oblicuo de Lengyel), adaptado a este mundo: entiende la profundidad invertida que usa
// el renderizador y deja ver la capa del cuerpo del visitante.
//   · Sólo se dibuja el pedazo del mundo que cabe en la luna, y a la nitidez de la pantalla: se ve fino aunque esté lejos, y lo que no sale en él no se dibuja.
//   · Se dibuja ANTES que el mundo (lo manda luz/capa_espejos.js), nunca a media imagen: en un celular interrumpir la imagen cuesta casi otra.
//   · La imagen guarda su propia matriz: si a este cuadro no le toca renovarse, sigue pegada a la luna en su lugar.
//   · `directo`: en calidad baja el mundo va a la pantalla sin revelado; el reflejo se hace con el mismo revelado, y así usa los mismos programas
//     de la gráfica que el mundo (si no, el primer espejo que uno viera congelaría la imagen mientras se preparan otros cien).
// La luna puede ser recta (0), de arco (1) u ovalada (2), y lleva su canto biselado. `tope` = lado más grande del reflejo (px).
import * as THREE from 'three';

const _plano = new THREE.Plane(), _n = new THREE.Vector3(), _pe = new THREE.Vector3(), _pc = new THREE.Vector3(), _rot = new THREE.Matrix4();
const _mira = new THREE.Vector3(), _vista = new THREE.Vector3(), _obj = new THREE.Vector3(), _clip = new THREE.Vector4(), _q = new THREE.Vector4(), _tam = new THREE.Vector2();
const ESQUINAS = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]], LUNA = new THREE.PlaneGeometry(1, 1);
export const FORMA = { recto: 0, arco: 1, redondo: 2 };

export class Espejo extends THREE.Mesh {
  constructor({ tope = 1280, muestras = 0, tinte = 0xe2e8e6, capas = 0, directo = false } = {}) {
    const destino = new THREE.WebGLRenderTarget(64, 64, { samples: muestras, type: directo ? THREE.UnsignedByteType : THREE.HalfFloatType });
    if (directo) { destino.isXRRenderTarget = true; destino.texture.colorSpace = THREE.SRGBColorSpace; destino.texture.internalFormat = 'RGBA8'; }      // así three le da el mismo revelado que a la pantalla (RGBA8 a fuerzas: si la imagen y su suavizado no son del mismo tipo, la gráfica no los junta y el espejo sale negro)
    const matriz = new THREE.Matrix4();
    super(LUNA, new THREE.ShaderMaterial({
      name: 'Espejo', defines: directo ? { DIRECTO: 1 } : {},
      uniforms: { tReflejo: { value: destino.texture }, uMatriz: { value: matriz }, uTinte: { value: new THREE.Color(tinte) }, uParte: { value: new THREE.Vector4(1, 1, 1, 1) }, uLuna: { value: new THREE.Vector3(1, 1, 0) }, uVida: { value: 1 } },
      vertexShader: /* glsl */`uniform mat4 uMatriz; uniform vec3 uLuna; varying vec4 vUv; varying vec2 vLuna;
        void main(){ vUv = uMatriz * vec4(position, 1.0); vLuna = position.xy * uLuna.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: /* glsl */`uniform sampler2D tReflejo; uniform vec3 uTinte, uLuna; uniform vec4 uParte; uniform float uVida; varying vec4 vUv; varying vec2 vLuna;
        float orilla(vec2 p){                                     // metros hasta el canto (negativo adentro)
          vec2 h = uLuna.xy * 0.5;
          if (uLuna.z > 1.5) return (length(p / h) - 1.0) * min(h.x, h.y);
          if (uLuna.z > 0.5 && p.y > h.y - h.x) return length(vec2(p.x, p.y - h.y + h.x)) - h.x;
          return max(abs(p.x) - h.x, abs(p.y) - h.y); }
        void main(){
          float d = orilla(vLuna); if (d > 0.0) discard;
          if (uVida < 1.0 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) > uVida) discard;      // aparece suave, sin brincos
          float e = 0.004, b = smoothstep(-0.019, -0.016, d); vec2 g = vec2(orilla(vLuna + vec2(e, 0.0)) - d, orilla(vLuna + vec2(0.0, e)) - d) / e;
          vec2 uv = vUv.xy / vUv.w + g * b * 0.007;                // el bisel dobla la imagen un pelito
          vec3 c = texture2D(tReflejo, clamp(uv * uParte.xy, vec2(0.0), uParte.zw)).rgb;
          #ifdef DIRECTO
            c *= pow(uTinte, vec3(0.4545));                        // esta imagen ya viene revelada: el tinte también
          #else
            c *= uTinte;
          #endif
          c *= 1.0 + b * (0.10 + 0.14 * max(0.0, g.y)) - 0.25 * smoothstep(0.0022, 0.0, abs(d + 0.0175));
          gl_FragColor = vec4(c, 1.0);
          #ifndef DIRECTO
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          #endif
        }`,
    }));
    this.destino = destino; this.matriz = matriz; this.capas = capas; this.tope = tope; this.de = null; this.fresco = false;
    this.cam = new THREE.PerspectiveCamera(); this.matrixAutoUpdate = false;
  }

  /** Lo pone en el lugar de un espejo del mundo. */
  ponEn(e) {
    this.de = e; this.fresco = false;
    // 12 mm al frente de la luna del modelo: los lugares vienen redondeados al centímetro y con menos, en algún muro en diagonal, quedaba atrás de ella
    this.position.copy(e.pos).addScaledVector(e.frente, 0.012); this.rotation.set(0, Math.atan2(e.frente.x, e.frente.z), 0); this.scale.set(e.ancho, e.alto, 1);
    this.material.uniforms.uLuna.value.set(e.ancho, e.alto, e.forma || 0); this.updateMatrix(); this.updateMatrixWorld(true);
  }

  /** Recorta la cámara reflejada al rectángulo que ocupa la luna y ajusta a él los pixeles del reflejo. Dice si se alcanza a ver. */
  _recorta(renderer, escala) {
    const c = this.cam, e = c.projectionMatrix.elements; let x0 = 1, x1 = -1, y0 = 1, y1 = -1;
    for (const [x, y] of ESQUINAS) {
      _q.set(x, y, 0, 1).applyMatrix4(this.matrixWorld).applyMatrix4(c.matrixWorldInverse).applyMatrix4(c.projectionMatrix);
      if (_q.w < 0.02) { x0 = y0 = -1; x1 = y1 = 1; break; }        // una esquina quedó atrás de los ojos: la pantalla entera
      x0 = Math.min(x0, _q.x / _q.w); x1 = Math.max(x1, _q.x / _q.w); y0 = Math.min(y0, _q.y / _q.w); y1 = Math.max(y1, _q.y / _q.w);
    }
    x0 = Math.max(-1, x0 - 0.02); y0 = Math.max(-1, y0 - 0.02); x1 = Math.min(1, x1 + 0.02); y1 = Math.min(1, y1 + 0.02);      // un poco más, para el bisel y para el cuadro que no le toque
    if (x1 - x0 < 0.004 || y1 - y0 < 0.004) return false;
    const sx = 2 / (x1 - x0), sy = 2 / (y1 - y0), tx = -(x1 + x0) / (x1 - x0), ty = -(y1 + y0) / (y1 - y0);
    for (let i = 0; i < 16; i += 4) { e[i] = e[i] * sx + e[i + 3] * tx; e[i + 1] = e[i + 1] * sy + e[i + 3] * ty; }
    renderer.getDrawingBufferSize(_tam); const d = this.destino, tx0 = Math.min(this.tope, _tam.x), ty0 = Math.min(this.tope, _tam.y), pide = (falta, hay, max) => Math.min(max, Math.max(hay > max ? 0 : hay, Math.ceil(falta / 256) * 256));
    const W = pide(_tam.x / sx * escala, d.width, tx0), H = pide(_tam.y / sy * escala, d.height, ty0);      // la imagen crece cuando hace falta, no se reserva de más
    if (d.width !== W || d.height !== H) d.setSize(W, H);
    const k = Math.min(escala, W / (_tam.x / sx), H / (_tam.y / sy)), w = Math.max(8, Math.min(W, Math.round(_tam.x / sx * k))), h = Math.max(8, Math.min(H, Math.round(_tam.y / sy * k)));
    d.viewport.set(0, 0, w, h); d.scissor.set(0, 0, w, h); d.scissorTest = true;
    this.material.uniforms.uParte.value.set(w / W, h / H, (w - 0.5) / W, (h - 0.5) / H); return true;
  }

  /** Dibuja lo que se ve en él desde `camara`. Quien llama ya decidió que toca (luz/vigia_espejos.js). */
  dibuja(renderer, escena, camara, escala = 1) {
    const c = this.cam;
    _pe.setFromMatrixPosition(this.matrixWorld); _pc.setFromMatrixPosition(camara.matrixWorld);
    _rot.extractRotation(this.matrixWorld);
    _n.set(0, 0, 1).applyMatrix4(_rot);
    _vista.subVectors(_pe, _pc);
    if (_vista.dot(_n) > 0) return false;                            // se ve por detrás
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
    if (!this._recorta(renderer, escala)) return false;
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

    const era = this.visible, antes = renderer.getRenderTarget(), sombras = renderer.shadowMap.autoUpdate;
    this.visible = false; renderer.shadowMap.autoUpdate = false;     // usa las sombras que ya hay
    renderer.setRenderTarget(this.destino);
    renderer.state.buffers.depth.setMask(true);
    if (renderer.autoClear === false) renderer.clear();
    renderer.render(escena, c);
    renderer.shadowMap.autoUpdate = sombras; renderer.setRenderTarget(antes);
    this.visible = era; this.fresco = true; return true;
  }

  dispose() { this.destino.dispose(); this.material.dispose(); }
}
