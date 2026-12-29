// RLR · Isla La Encantada — Ricardo López Reyero
// Soplos: lo que se levanta, cae o burbujea un ratito —vapor del café, humo de una vela, chispas, gotas, burbujas, notas—. Todo sale de UNA
// malla de puntos con lugar para 512; el movimiento lo calcula la gráfica a partir de cuándo nació cada uno, así que aquí sólo se escribe
// al nacer. Sin nadie en el aire no se dibuja nada.
//   const s = new Soplos(grupo);  s.sopla('vapor', x, y, z, vx, vy, vz, vida, talla, espera);  s.actualiza(dt)
import * as THREE from 'three';

const CUPO = 512, CLASE = { vapor: 0, humo: 1, gota: 2, burbuja: 3, chispa: 4, nota: 5 };

export class Soplos {
  constructor(escena) {
    const g = this.geo = new THREE.BufferGeometry(), nueva = n => new THREE.BufferAttribute(new Float32Array(CUPO * n), n).setUsage(THREE.DynamicDrawUsage);
    this.p = nueva(3); this.v = nueva(3); this.d = nueva(4);                          // d = nace, vida, talla, clase
    g.setAttribute('position', this.p); g.setAttribute('vel', this.v); g.setAttribute('dato', this.d);
    this.t = 1; this.i = 0; this.hasta = 0;
    this.mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uAlto: { value: 500 }, uLuz: { value: 1 } },
      vertexShader: `uniform float uT, uAlto; attribute vec3 vel; attribute vec4 dato; varying float vE, vU, vS;
        void main() {
          float t = uT - dato.x, u = t / max( dato.y, 0.001 ); vE = dato.w; vU = u; vS = fract( dato.x * 7.31 + position.x * 3.7 );
          if ( u < 0.0 || u > 1.0 ) { gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 ); gl_PointSize = 0.0; return; }
          vec3 p = position + vel * t; float s = dato.z;
          if ( vE < 1.5 ) { p.x += sin( t * 1.6 - dato.x * 2.4 ) * 0.022 * t; p.z += cos( t * 1.3 - dato.x * 1.9 ) * 0.022 * t; s *= 0.5 + 2.2 * u; }      // vapor y humo se abren y serpentean; vecinos juntos, que es lo que hace una hebra
          else if ( vE < 2.5 || vE > 3.5 && vE < 4.5 ) p.y -= 4.9 * t * t * ( vE > 3.0 ? 0.35 : 1.0 );                                                                // gotas y chispas caen
          else if ( vE < 3.5 ) { p.y = min( p.y, position.y + 0.03 + 0.012 * sin( t * 9.0 + vS * 6.0 ) ); s *= smoothstep( 0.0, 0.25, u ); }                                // la burbuja sube y se queda en la superficie
          else { p.x += sin( t * 3.0 + vS * 6.3 ) * 0.05; }
          vec4 mv = viewMatrix * vec4( p, 1.0 ); gl_Position = projectionMatrix * mv; gl_PointSize = min( 420.0, s * uAlto * projectionMatrix[ 1 ][ 1 ] / max( 0.05, - mv.z ) );
        }`,
      fragmentShader: `uniform float uLuz; varying float vE, vU, vS;
        void main() {
          vec2 q = gl_PointCoord * 2.0 - 1.0; float r = length( q ), a; vec3 c;
          if ( vE < 1.5 ) { a = exp( - 4.5 * r * r ) * smoothstep( 1.0, 0.7, r ) * smoothstep( 0.0, 0.12, vU ) * ( 1.0 - vU ) * ( vE < 0.5 ? 0.20 : 0.16 ); c = vE < 0.5 ? vec3( 0.95 ) : vec3( 0.62, 0.63, 0.66 ); c *= uLuz; }
          else if ( vE < 2.5 ) { a = smoothstep( 1.0, 0.4, length( q * vec2( 2.3, 1.0 ) ) ) * 0.75; c = mix( vec3( 0.70, 0.84, 0.90 ), vec3( 1.0 ), smoothstep( 0.5, 0.0, length( q - vec2( -0.15, -0.35 ) ) ) ) * uLuz; }
          else if ( vE < 3.5 ) { a = ( smoothstep( 1.0, 0.86, r ) * smoothstep( 0.45, 0.95, r ) * 0.75 + smoothstep( 0.30, 0.05, length( q - vec2( -0.35, -0.38 ) ) ) * 0.9 + 0.06 * step( r, 0.95 ) ) * smoothstep( 1.0, 0.8, vU ); c = vec3( 0.92, 0.98, 1.0 ) * uLuz; }
          else if ( vE < 4.5 ) { a = smoothstep( 1.0, 0.0, r ) * ( 1.0 - vU ); c = mix( vec3( 3.2, 1.5, 0.45 ), vec3( 1.6, 0.25, 0.03 ), vU ); }
          else {                                                                                            // una corchea dorada, dibujada con tres formas
            float cab = smoothstep( 0.30, 0.22, length( ( q - vec2( -0.22, 0.52 ) ) * vec2( 0.85, 1.25 ) ) ), palo = step( abs( q.x - 0.06 ), 0.055 ) * step( -0.72, q.y ) * step( q.y, 0.52 );
            float asta = smoothstep( 0.10, 0.05, abs( q.y + 0.60 - ( q.x - 0.06 ) * 1.1 ) ) * step( 0.06, q.x ) * step( q.x, 0.48 );
            a = max( cab, max( palo, asta ) ) * smoothstep( 0.0, 0.15, vU ) * ( 1.0 - vU ) * 1.1; c = vec3( 0.92, 0.70, 0.36 ) * max( uLuz, 0.75 );
          }
          if ( a < 0.004 ) discard;
          gl_FragColor = vec4( c, min( a, 1.0 ) );
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    this.malla = new THREE.Points(g, this.mat); this.malla.name = 'soplos'; this.malla.frustumCulled = false; this.malla.visible = false; this.malla.renderOrder = 4; escena.add(this.malla);
  }
  sopla(clase, x, y, z, vx, vy, vz, vida, talla, espera = 0) {
    const i = this.i; this.i = (i + 1) % CUPO; const nace = this.t + espera;
    this.p.setXYZ(i, x, y, z); this.v.setXYZ(i, vx, vy, vz); this.d.setXYZW(i, nace, vida, talla, CLASE[clase]);
    this.p.needsUpdate = this.v.needsUpdate = this.d.needsUpdate = true; this.hasta = Math.max(this.hasta, nace + vida);
  }
  get vivos() { return this.t < this.hasta; }
  actualiza(dt, alto, luz) {
    this.t += dt; const hay = this.t < this.hasta; if (this.malla.visible !== hay) this.malla.visible = hay;
    if (!hay) { if (this.t > 600) { this.t = 1; this.hasta = 0; this.d.array.fill(0); this.d.needsUpdate = true; } return; }      // el reloj vuelve a cero en un descanso: así no pierde precisión
    const u = this.mat.uniforms; u.uT.value = this.t; u.uAlto.value = alto * 0.5; u.uLuz.value = luz;
  }
}
