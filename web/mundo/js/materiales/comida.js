// RLR · Isla La Encantada — Ricardo López Reyero
// De qué está hecha la comida: UN material para todo lo que va en un plato (y para el plato). El color, el relieve y la aspereza salen del atlas
// de herramientas/platillos/atlas.py; el tinte y la sombra propia vienen en los vértices, y el cuarto canal dice qué tan jugoso está ese punto.
// Lo que hace que se antoje:
//   · jugo: donde lo hay, la superficie brilla y el relieve se llena, como cuando escurre;
//   · luz que se mete: queso, fruta, pescado y pan no se ven opacos; la orilla y la sombra se encienden con su propio color (tabla LUZ, por celda);
//   · balance de blancos: a la sombra el cielo pinta todo de azul; aquí se le quita más de la mitad, y el lado oscuro se rellena, como con el cartón blanco de quien retrata comida;
//   · nada de reflejo en las grietas: ahí manda la sombra propia, y por eso no parece plástico.
// Es barato: una lectura de más por punto y nada que ordenar ni que transparentar.
import * as THREE from 'three';
import { textura } from '../nucleo/carga.js';
import { CUADROS, LUZ, METAL } from './comida_tabla.js';

export function platillo() {
  const base = new URL('../../tex/comida/', import.meta.url).href, op = { volteada: false, repite: false };
  const d = new Uint8Array(CUADROS * CUADROS * 4); for (let i = 0; i < LUZ.length; i++) { d[i * 4] = LUZ[i] * 255; d[i * 4 + 1] = METAL[i] * 255; d[i * 4 + 3] = 255; }
  const celdas = new THREE.DataTexture(d, CUADROS, CUADROS); celdas.needsUpdate = true;          // sin filtro: cada cuadro es de una sola materia
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, map: textura(base + 'comida.webp', op), normalMap: textura(base + 'comida_n.webp', { ...op, color: false }), roughness: 1, metalness: 1, envMapIntensity: 0.85 });
  m.onBeforeCompile = sh => {
    sh.uniforms.uCeldas = { value: celdas };
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D uCeldas;')
      .replace('#include <color_fragment>', `float jugo = vColor.a, lejosC = smoothstep( 1.5, 7.0, length( vViewPosition ) ); diffuseColor.rgb *= vColor.rgb;
        vec4 datoC = texture2D( normalMap, vNormalMapUv ); vec2 celdaC = texture2D( uCeldas, vNormalMapUv ).rg;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( mix( datoC.b, 0.13, jugo * 0.85 ), 0.55, lejosC * 0.6 );')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = celdaC.g;')
      .replace('#include <normal_fragment_maps>', `{ vec3 nC = vec3( ( datoC.xy * 2.0 - 1.0 ) * mix( 1.0, 0.45, jugo ) * ( 1.0 - lejosC ), 1.0 ); nC.z = sqrt( max( 0.05, 1.0 - dot( nC.xy, nC.xy ) ) ); normal = normalize( tbn * nC ); }`)
      .replace('#include <opaque_fragment>', `{ float aC = max( vColor.r, max( vColor.g, vColor.b ) ), cC = pow( 1.0 - clamp( dot( normal, normalize( vViewPosition ) ), 0.0, 1.0 ), 2.0 );
        outgoingLight -= ( reflectedLight.indirectSpecular ) * max( 1.0 - smoothstep( 0.02, 0.45, aC ), 0.6 * jugo ) * ( 1.0 - celdaC.g );
        vec3 luzC = ( reflectedLight.directDiffuse + reflectedLight.indirectDiffuse ) / max( diffuseColor.rgb, vec3( 0.03 ) ); float lC = min( dot( luzC, vec3( 0.333 ) ), 4.0 );
        outgoingLight += diffuseColor.rgb * mix( vec3( 1.0 ), diffuseColor.rgb / max( 0.05, max( diffuseColor.r, max( diffuseColor.g, diffuseColor.b ) ) ), 0.7 ) * lC * celdaC.r * ( 0.16 + 0.55 * cC );
        vec3 cieloC = reflectedLight.indirectDiffuse / max( diffuseColor.rgb, vec3( 0.02 ) ); float cielC = dot( cieloC, vec3( 0.3, 0.55, 0.15 ) ); outgoingLight += ( vec3( 1.05, 1.0, 0.92 ) * cielC * ( 1.0 + 1.6 * ( 1.0 - smoothstep( 0.0, 0.55, cielC ) ) ) - cieloC ) * diffuseColor.rgb * 0.6;
        outgoingLight += ( vec3( dot( reflectedLight.indirectSpecular, vec3( 0.3, 0.55, 0.15 ) ) ) - reflectedLight.indirectSpecular ) * 0.5 * ( 1.0 - celdaC.g ); }
        #include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => 'platillo4';
  return m;
}
