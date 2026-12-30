// RLR · Isla La Encantada — Ricardo López Reyero
// Los gestos de la gente: qué hace cada mano, la cabeza, el torso y los pies. Se escriben como se dirían en voz alta: «la mano
// derecha va a la boca», «las dos a la cintura», «señala para allá», y el brazo se dobla solo para llegar (pose.js: alcanza).
//   · Un gesto = un renglón de GESTOS. Para agregar uno no se toca nada más; se revisa con:  node herramientas/pruebas/gestos.cjs <carpeta> <nombre>
//   · Cada persona lleva dos a la vez: la POSTURA (lo que está haciendo: leer, traer una copa, brazos cruzados) y el GESTO
//     (lo que pasa encima y se acaba: asentir, reír, saludar). Se mezclan suave y sirven de pie, sentado o caminando.
//   · La medida es del centro de la mano. Medidas en metros y vistas desde la persona: [hacia afuera, hacia arriba, hacia el frente]. Lo que diga `d` es la mano derecha,
//     `i` la izquierda y `ambas`, las dos en espejo.
import * as THREE from 'three';
import { alcanza, giraHueso, orienta } from './pose.js';
import { gesto as cara } from './molde_gente.js';

/*
  dura    cuánto dura (s); sin `dura` se queda hasta que se le pida otra cosa (postura)
  d, i, ambas   { en, a, codo, dedos, palma, onda, pasos }
     en      de dónde se mide: libre (hombro) · boca · barba · oreja · ojos · coronilla · pecho · ombligo · cadera · muslo · mesa
             y, si hay otra persona: su_mano · su_hombro · su_espalda · su_cintura · entre (a medio camino de los dos) · hacia (señalar o.g.punto)
     codo    hacia dónde se dobla · dedos / palma  hacia dónde apuntan · onda [eje, cuánto, veces por segundo, desfase]…
     pasos   [[segundo, en, x, y, z]…]: la mano va pasando por esos puntos
  cabeza [gira, inclina, ladea] y tronco [gira, inclina, ladea], en radianes; con cabezaOnda / troncoOnda [eje, cuánto, hz, desfase]…
  baja    cuánto dobla las rodillas · corre [lado, frente] mueve la cadera · piesD / piesI [afuera, arriba, frente] dónde pisa · mece igual que onda
  objeto  { que, mano } o { que, en, a, giro }: lo que trae (utileria.js)
  cara    { sonrisa, cejas, boca, habla }
*/
const AR = [0, 1, 0], FR = [0, 0, 1], AB = [0, -1, 0], DEN = [-1, 0, 0], AF = [1, 0, 0];
export const GESTOS = {
  // ── Al hablar: las manos acompañan lo que se dice ──
  explica:       { dura: 2.6, tipo: 'habla', d: { en: 'libre', a: [0.02, -0.27, 0.36], dedos: [-0.2, 0.35, 1], palma: [-0.5, 1, 0], onda: [[1, 0.05, 1.1], [0, 0.05, 0.7]] }, cabeza: [0, 0.02, 0.05] },
  explica_ambas: { dura: 3.0, tipo: 'habla', ambas: { en: 'libre', a: [0.02, -0.28, 0.34], dedos: [0.15, 0.3, 1], palma: [-0.6, 1, 0], onda: [[1, 0.05, 1.0], [0, 0.06, 0.55]] }, cabezaOnda: [[1, 0.04, 1.0]] },
  palmas_arriba: { dura: 2.2, tipo: 'habla', ambas: { en: 'libre', a: [0.12, -0.26, 0.30], dedos: [0.5, 0.2, 1], palma: AR }, cabeza: [0, -0.05, 0.10], cara: { cejas: 0.6 } },
  no_se:         { dura: 1.9, tipo: 'habla', ambas: { en: 'libre', a: [0.20, -0.16, 0.22], dedos: [1, 0.15, 0.5], palma: AR }, cabeza: [0, 0, 0.18], cara: { cejas: 0.8 } },
  mano_pecho:    { dura: 2.2, tipo: 'habla', d: { en: 'pecho', a: [-0.02, 0.02, 0.05], codo: [1, -0.6, 0.1], dedos: [-1, 0.25, 0.1], palma: [0, 0, -1] }, cabeza: [0, 0.10, -0.05], cara: { sonrisa: 0.5 } },
  senala_alla:   { dura: 2.4, tipo: 'habla', d: { en: 'hacia', a: [0, 0, 0.60], dedos: 'hacia', palma: [-0.7, -0.7, 0] }, cabeza: [-0.45, 0, 0], cara: { cejas: 0.3 } },
  senala_atras:  { dura: 1.8, tipo: 'habla', d: { en: 'libre', a: [0.14, 0.04, 0.10], codo: [0.3, -1, 0.3], dedos: [0.3, 0.8, -0.6], palma: [-1, 0, 0.2], onda: [[2, 0.03, 2]] } },
  tu:            { dura: 1.4, tipo: 'habla', d: { en: 'libre', a: [-0.04, -0.14, 0.44], dedos: [-0.05, 0.05, 1], palma: [-0.4, 0.8, 0] }, cabeza: [0, 0.08, 0], cara: { sonrisa: 0.4 } },
  enumera:       { dura: 3.0, tipo: 'habla', i: { en: 'pecho', a: [0.06, -0.16, 0.25], dedos: [-0.5, 0.4, 0.8], palma: AR }, d: { en: 'pecho', a: [-0.02, -0.12, 0.28], dedos: [-0.9, 0, 0.3], palma: AB, onda: [[1, 0.035, 1.4]] }, cabeza: [0, 0.14, 0] },
  asi_de_grande: { dura: 2.4, tipo: 'habla', ambas: { pasos: [[0, 'pecho', 0.06, -0.10, 0.30], [0.7, 'pecho', 0.34, 0.02, 0.32]], dedos: FR, palma: DEN }, cara: { cejas: 0.7, sonrisa: 0.5 } },
  poquito:       { dura: 1.8, tipo: 'habla', d: { en: 'ojos', a: [0.12, -0.06, 0.24], dedos: [-0.3, 0.8, 0.4], palma: [-0.4, 0, 1] }, cabeza: [0, 0, 0.12], cara: { cejas: 0.5 } },
  recalca:       { dura: 2.0, tipo: 'habla', d: { en: 'libre', a: [-0.03, -0.26, 0.36], dedos: FR, palma: DEN, onda: [[1, 0.09, 1.8]] }, cabezaOnda: [[1, 0.05, 1.8]] },
  da_vueltas:    { dura: 2.4, tipo: 'habla', d: { en: 'libre', a: [0.0, -0.20, 0.34], dedos: [-0.8, 0.2, 0.6], palma: [0, 0, -1], onda: [[1, 0.07, 1.2], [2, 0.07, 1.2, 1.57]] } },
  mas_o_menos:   { dura: 1.9, tipo: 'habla', d: { en: 'libre', a: [0.04, -0.20, 0.38], dedos: FR, palma: AB, gira: [0.5, 1.7] }, cabezaOnda: [[2, 0.09, 1.0]] },
  te_cuento:     { dura: 2.6, tipo: 'habla', d: { en: 'boca', a: [0.09, 0.0, 0.07], codo: [1, -0.7, 0], dedos: [-0.2, 1, 0.3], palma: DEN }, tronco: [0, 0.13, 0.05], cabeza: [0.12, 0.02, 0] },     // casi en secreto
  para_nada:     { dura: 1.7, tipo: 'habla', ambas: { en: 'libre', a: [0.05, -0.22, 0.36], dedos: [0, 0.4, 1], palma: AB, onda: [[0, 0.12, 1.3]] }, cabezaOnda: [[0, 0.16, 1.5]] },

  // ── Al escuchar ──
  asiente:       { dura: 1.5, tipo: 'oye', cabezaOnda: [[1, 0.13, 1.5]], cara: { sonrisa: 0.35 } },
  asiente_poco:  { dura: 1.1, tipo: 'oye', cabezaOnda: [[1, 0.08, 1.1]] },
  niega:         { dura: 1.5, tipo: 'oye', cabezaOnda: [[0, 0.24, 1.3]] },
  ladea:         { dura: 2.6, tipo: 'oye', cabeza: [0, 0.03, 0.17], cara: { cejas: 0.35 } },
  rie:           { dura: 2.0, tipo: 'oye', tronco: [0, -0.04, 0], troncoOnda: [[1, 0.025, 4.2]], cabeza: [0, -0.10, 0.06], cabezaOnda: [[1, 0.035, 4.2]], cara: { sonrisa: 1, boca: 0.45 } },
  carcajada:     { dura: 2.8, tipo: 'oye', d: { en: 'ombligo', a: [-0.02, 0.06, 0.03], dedos: DEN, palma: [0, 0, -1] }, tronco: [0, 0.16, 0], troncoOnda: [[1, 0.05, 4.0]], cabeza: [0, -0.24, 0], cara: { sonrisa: 1, boca: 0.8 } },
  sorpresa:      { dura: 2.0, tipo: 'oye', d: { en: 'boca', a: [0.02, -0.02, 0.045], codo: [1, -0.6, 0.2], dedos: [-0.6, 0.8, 0], palma: [0, 0, -1] }, tronco: [0, -0.06, 0], cara: { cejas: 1, boca: 0.4 } },
  piensa:        { dura: 3.4, tipo: 'oye', d: { en: 'barba', a: [0.02, -0.05, 0.05], codo: [0.3, -1, 0.3], dedos: [-0.5, 0.8, 0.1], palma: [0, 0.1, -1] }, i: { en: 'pecho', a: [-0.06, -0.12, 0.08], codo: [1, -0.4, 0.1], dedos: DEN, palma: [0, 0, -1] }, cabeza: [0.15, 0.04, 0.08], cara: { cejas: 0.3 } },
  se_enternece:  { dura: 2.6, tipo: 'oye', ambas: { en: 'pecho', a: [0.01, 0.03, 0.05], codo: [1, -0.7, 0.1], dedos: [-0.7, 0.7, 0], palma: [0, 0, -1] }, cabeza: [0, 0.02, 0.20], cara: { sonrisa: 0.9, cejas: 0.6 } },
  no_me_digas:   { dura: 1.9, tipo: 'oye', d: { en: 'libre', a: [0.02, -0.20, 0.30], dedos: [-0.1, 0.9, 0.5], palma: FR, onda: [[1, 0.05, 1.6]] }, cabeza: [0.10, -0.04, 0.05], cara: { cejas: 0.9, sonrisa: 0.7 } },
  aplaude:       { dura: 2.6, tipo: 'oye', ambas: { en: 'pecho', a: [0.035, -0.02, 0.24], dedos: [-0.1, 0.7, 0.7], palma: DEN, onda: [[0, 0.055, 3.4]] }, cara: { sonrisa: 0.9 } },

  // ── Saludos y cariños ──
  saluda:        { dura: 2.2, d: { en: 'libre', a: [0.17, 0.16, 0.20], codo: [0.6, -1, 0], dedos: AR, palma: FR, onda: [[0, 0.075, 2.1]] }, cabeza: [0, 0, 0.07], cara: { sonrisa: 0.9, cejas: 0.4 } },
  saluda_lejos:  { dura: 3.0, d: { en: 'libre', a: [0.14, 0.42, 0.10], codo: [1, 0, 0], dedos: AR, palma: FR, onda: [[0, 0.14, 1.7]] }, tronco: [0, -0.03, -0.04], cara: { sonrisa: 1 } },
  pulgar_arriba: { dura: 1.7, d: { en: 'libre', a: [0.05, -0.10, 0.36], dedos: [-0.6, 0, 0.8], palma: [-0.8, 0, -0.6] }, cabeza: [0, 0.05, 0.06], cara: { sonrisa: 0.8 } },
  reverencia:    { dura: 2.0, d: { en: 'pecho', a: [0.0, -0.02, 0.06], codo: [1, -0.6, 0], dedos: [-1, 0.2, 0], palma: [0, 0, -1] }, i: { en: 'cadera', a: [-0.10, 0.06, -0.16], codo: [1, 0, -0.6], dedos: [-1, -0.4, 0], palma: [0, 0, -1] }, tronco: [0, 0.30, 0], cabeza: [0, 0.16, 0], cara: { sonrisa: 0.5 } },
  namaste:       { dura: 2.4, ambas: { en: 'pecho', a: [0.022, -0.02, 0.13], codo: [1, -0.4, 0], dedos: [-0.05, 1, 0.12], palma: DEN }, tronco: [0, 0.14, 0], cabeza: [0, 0.14, 0], cara: { sonrisa: 0.4 } },
  manda_beso:    { dura: 2.2, d: { pasos: [[0, 'boca', 0.02, -0.03, 0.07], [0.8, 'boca', 0.02, -0.03, 0.06], [1.5, 'boca', 0.12, -0.02, 0.34]], codo: [0.8, -1, 0], dedos: [-0.2, 0.9, 0.4], palma: [0, 0.4, -1] }, cara: { sonrisa: 0.7, boca: 0.2 } },
  pase_usted:    { dura: 2.6, d: { en: 'libre', a: [0.38, -0.22, 0.26], dedos: [0.9, 0.05, 0.5], palma: [0.2, 1, 0.2] }, i: { en: 'ombligo', a: [-0.02, 0.0, 0.06], dedos: DEN, palma: [0, 0, -1] }, tronco: [-0.10, 0.10, 0], cabeza: [-0.25, 0.05, 0], cara: { sonrisa: 0.7 } },
  da_la_mano:    { dura: 2.2, d: { en: 'entre', a: [0, 0.17, 0], codo: [0.5, -1, -0.2], dedos: 'su', palma: DEN, onda: [[1, 0.035, 2.4]] }, tronco: [0, 0.08, 0], cara: { sonrisa: 0.9 } },
  choca_mano:    { dura: 1.6, d: { pasos: [[0, 'libre', 0.12, 0.10, 0.12], [0.55, 'entre', 0, 0.66, 0], [0.95, 'libre', 0.12, 0.14, 0.16]], codo: [1, -0.5, 0], dedos: AR, palma: FR }, cara: { sonrisa: 1, cejas: 0.5 } },
  abraza:        { dura: 3.0, d: { en: 'su_espalda', a: [-0.03, -0.10, 0.05], codo: [1, -0.3, 0.2], palma: [0, 0, -1], dedos: [-1, 0.3, 0] }, i: { en: 'su_espalda', a: [0.02, 0.20, 0.05], codo: [1, 0.2, 0.2], palma: [0, 0, -1], dedos: [-1, 0.5, 0] }, tronco: [0, 0.14, 0], cabeza: [0.30, 0.10, -0.12], cara: { sonrisa: 0.9 } },
  brazo_hombro:  { lado: 'suyo', d: { en: 'su_hombro', a: [0, 0.05, -0.05], codo: [0.8, 0.2, -1], dedos: [0.8, -0.5, 0.3], palma: [0, -0.7, 0.7] }, cabeza: [0, 0, -0.10], cara: { sonrisa: 0.6 } },
  de_la_mano:    { lado: 'suyo', d: { en: 'entre', a: [0, -0.10, 0.02], codo: [0.2, -0.3, -1], dedos: AB, palma: DEN } },
  toca_hombro:   { dura: 1.8, lado: 'suyo', d: { en: 'su_hombro', a: [0, 0.02, 0.05], codo: [0.8, -0.6, 0], dedos: [0.9, -0.1, 0.4], palma: AB }, cara: { sonrisa: 0.7 } },

  // ── Cosas que uno hace sin darse cuenta ──
  brazos_cruzados: { d: { en: 'pecho', a: [-0.13, -0.11, 0.11], codo: [1, -0.7, 0.35], dedos: [-1, 0.2, 0], palma: [0, 0, -1] }, i: { en: 'pecho', a: [-0.13, -0.15, 0.14], codo: [1, -0.7, 0.35], dedos: [-1, 0.1, 0], palma: [0, 0, -1] } },
  manos_cintura: { ambas: { en: 'cadera', a: [0.02, 0.09, 0.01], codo: [1, 0.1, -0.35], dedos: [-0.6, -0.5, 0.7], palma: [-1, 0, 0] } },
  mano_cintura:  { d: { en: 'cadera', a: [0.02, 0.09, 0.01], codo: [1, 0.1, -0.35], dedos: [-0.6, -0.5, 0.7], palma: [-1, 0, 0] }, corre: [-0.03, 0], cadera: [0, 0, 0.05] },
  manos_atras:   { ambas: { en: 'cadera', a: [-0.12, -0.02, -0.17], codo: [1, 0, -0.5], dedos: [-0.6, -1, 0], palma: [0, 0, -1] } },
  manos_juntas:  { ambas: { en: 'ombligo', a: [0.03, -0.12, 0.10], codo: [1, -0.3, -0.2], dedos: [-0.6, -0.7, 0.3], palma: [0, 0, -1] } },
  manos_bolsillos: { ambas: { en: 'cadera', a: [0.045, -0.09, 0.05], codo: [0.7, 0, -1], dedos: [-0.15, -1, 0.15], palma: DEN } },
  se_acomoda_pelo: { dura: 2.4, d: { pasos: [[0, 'ojos', 0.10, 0.04, 0.05], [1.0, 'oreja', 0.05, 0.02, -0.03], [1.6, 'oreja', 0.05, -0.10, 0.0]], codo: [1, -0.5, 0.2], dedos: [-0.4, 0.8, -0.4], palma: DEN }, cabeza: [0, 0.05, 0.12], solo: 'f' },
  se_rasca_nuca: { dura: 2.4, d: { en: 'oreja', a: [0.01, 0.0, -0.09], codo: [1, 0.3, 0.2], dedos: [-1, 0.4, -0.2], palma: [-0.4, 0, 1], onda: [[1, 0.018, 3]] }, cabeza: [0, 0.10, -0.06] },
  se_tapa_sol:   { dura: 4.0, d: { en: 'ojos', a: [0.02, 0.07, 0.10], codo: [1, -0.1, 0.3], dedos: [-1, 0.1, 0.15], palma: AB }, cabeza: [0.10, -0.06, 0], de: 'sol' },
  ve_reloj:      { dura: 2.4, i: { en: 'pecho', a: [0.03, -0.10, 0.22], codo: [1, -0.6, 0], dedos: [-1, 0.05, 0.1], palma: AB }, cabeza: [0.12, 0.34, 0] },
  se_estira:     { dura: 3.6, ambas: { en: 'coronilla', a: [0.07, 0.24, -0.02], codo: [1, 0, 0], dedos: [-0.3, 1, 0], palma: AR }, tronco: [0, -0.12, 0], cabeza: [0, -0.16, 0], cara: { boca: 0.25 } },
  bosteza:       { dura: 2.8, d: { en: 'boca', a: [0.01, -0.02, 0.05], codo: [1, -0.6, 0.2], dedos: [-0.7, 0.7, 0], palma: [0, 0, -1] }, cabeza: [0, -0.12, 0], cara: { boca: 1, parpadeo: 0.8 } },
  manos_nuca:    { ambas: { en: 'oreja', a: [-0.02, 0.0, -0.10], codo: [1, 0.35, 0.1], dedos: [-1, 0.1, 0], palma: [0, 0, 1] }, cara: { parpadeo: 0.85, sonrisa: 0.3 } },
  dormido:       { d: { en: 'ombligo', a: [-0.03, 0.02, 0.03], dedos: DEN, palma: [0, 0, -1] }, cabeza: [0.22, 0.05, 0.16], cara: { parpadeo: 1 } },
  estira_cuello: { dura: 3.2, d: { en: 'oreja', a: [0.0, -0.09, -0.05], codo: [1, 0.2, 0.2], dedos: [-1, 0.2, -0.4], palma: DEN }, cabezaOnda: [[2, 0.26, 0.32]] },
  se_abanica:    { dura: 4.0, d: { en: 'barba', a: [0.10, -0.08, 0.20], codo: [0.6, -1, 0], dedos: [-0.4, 0.9, 0.1], palma: [-0.4, 0, -1], gira: [0.45, 3.2] }, cabeza: [0, -0.07, 0.05], de: 'sol' },
  respira_hondo: { dura: 4.2, tronco: [0, -0.07, 0], cabeza: [0, -0.12, 0], cara: { sonrisa: 0.5, parpadeo: 0.7 } },
  mira_alrededor: { dura: 4.4, cabezaOnda: [[0, 0.55, 0.23]], cara: { cejas: 0.2 } },
  mira_arriba:   { dura: 4.0, cabeza: [0.15, -0.36, 0], cara: { sonrisa: 0.4 } },
  se_frota_manos: { dura: 2.4, d: { en: 'ombligo', a: [0.0, 0.05, 0.22], dedos: [-0.4, 0.2, 1], palma: DEN, onda: [[2, 0.03, 3.4]] }, i: { en: 'ombligo', a: [0.0, 0.05, 0.22], dedos: [-0.4, 0.2, 1], palma: DEN, onda: [[2, 0.03, 3.4, 3.14]] }, cara: { sonrisa: 0.5 } },
  cambia_peso:   { dura: 4.0, corre: [0.045, 0], cadera: [0, 0, -0.07], tronco: [0, 0, 0.05] },

  // ── Manías: lo que hace que cada quien sea cada quien (las reparte caracter.js) ──
  se_limpia_lentes: { dura: 3.4, ambas: { en: 'pecho', a: [0.03, -0.06, 0.22], codo: [0.8, -1, 0], dedos: [-0.7, 0.4, 0.5], palma: DEN, onda: [[0, 0.018, 2.6], [1, 0.012, 1.9]] }, cabeza: [0, 0.26, 0] },
  se_seca_frente: { dura: 2.6, d: { pasos: [[0, 'ojos', -0.05, 0.05, 0.03], [1.2, 'ojos', 0.09, 0.05, 0.01], [1.8, 'ojos', 0.20, 0.0, 0.10]], codo: [1, -0.1, 0.4], dedos: [-1, 0.2, 0], palma: [0, 0, -1] }, cabeza: [0, 0.06, 0], cara: { boca: 0.2 } },
  se_talla_ojos: { dura: 2.8, ambas: { en: 'ojos', a: [0.035, -0.02, 0.025], codo: [1, -0.7, 0.2], dedos: [-0.5, 0.9, 0], palma: [0, 0, -1], onda: [[0, 0.012, 2.0]] }, cabeza: [0, 0.14, 0], cara: { parpadeo: 1 } },
  se_soba_brazo: { dura: 3.4, d: { en: 'pecho', a: [-0.27, -0.02, 0.06], codo: [0.7, -1, 0.4], dedos: [-1, 0.2, -0.3], palma: [-0.2, 0, -1], onda: [[1, 0.045, 0.8]] }, cabeza: [0.08, 0.08, 0.05] },
  se_acomoda_manga: { dura: 2.6, i: { en: 'ombligo', a: [0.05, 0.05, 0.24], codo: [1, -0.6, 0], dedos: [-0.6, 0.1, 0.8], palma: AB }, d: { en: 'ombligo', a: [-0.02, 0.09, 0.24], codo: [1, -0.5, 0], dedos: [-1, 0, 0.1], palma: AB, onda: [[0, 0.03, 1.1]] }, cabeza: [-0.12, 0.28, 0] },
  se_ajusta_cuello: { dura: 2.6, ambas: { en: 'pecho', a: [0.035, 0.13, 0.05], codo: [1, -0.5, 0], dedos: [-0.4, 0.9, -0.1], palma: [-0.3, 0, -1], onda: [[0, 0.012, 1.3]] }, cabeza: [0, -0.10, 0], cabezaOnda: [[0, 0.14, 0.7]] },
  se_sacude_ropa: { dura: 2.4, d: { en: 'ombligo', a: [0.0, 0.02, 0.05], codo: [1, -0.4, 0], dedos: [-1, -0.3, 0.1], palma: [0, 0, -1], onda: [[1, 0.055, 2.6]] }, cabeza: [0, 0.30, 0], tronco: [0, 0.06, 0] },
  se_quita_arena: { dura: 4.2, baja: 0.10, tronco: [0, 0.50, 0], cabeza: [0, 0.10, 0], ambas: { en: 'rodilla', a: [0.02, 0.02, 0.04], codo: [1, 0.1, 0], dedos: [-0.2, -1, 0.1], palma: [0, 0, -1], onda: [[1, 0.09, 1.7]] } },
  amarra_sandalia: { dura: 5.0, baja: 0.50, corre: [0, -0.05], piesD: [0.02, 0, 0.22], piesI: [0.02, 0.05, -0.24], rodilla: [0.2, 0.1, 1], tronco: [0, 0.58, 0], cabeza: [0, 0.16, 0], ambas: { en: 'piso', a: [0.03, 0.10, 0.30], codo: [1, 0.2, 0], dedos: [-0.4, -0.8, 0.4], palma: AB, onda: [[0, 0.025, 1.4], [1, 0.015, 2.1]] } },
  revisa_bolsas: { dura: 3.0, ambas: { en: 'cadera', a: [0.02, -0.03, 0.05], codo: [1, 0, -0.6], dedos: [-0.3, -1, 0.1], palma: [-0.6, 0, -0.6], onda: [[1, 0.035, 1.8]] }, cabeza: [0, 0.28, 0], cabezaOnda: [[0, 0.22, 0.6]], cara: { cejas: 0.6 } },
  desespera:     { dura: 2.6, ambas: { en: 'cadera', a: [0.02, 0.09, 0.01], codo: [1, 0.1, -0.35], dedos: [-0.6, -0.5, 0.7], palma: [-1, 0, 0] }, piesD: [0.05, 0.0, 0.10], paso: [0.022, 2.4], cabeza: [0, -0.10, 0.06], cabezaOnda: [[0, 0.16, 0.5]], cara: { cejas: -0.2 } },
  resopla:       { dura: 2.2, tronco: [0, 0.05, 0], cabeza: [0, 0.10, 0], cabezaOnda: [[0, 0.12, 0.8]], cara: { boca: 0.25, cejas: -0.3 } },
  suspira:       { dura: 3.6, troncoOnda: [[1, -0.055, 0.28]], cabeza: [0, 0.04, 0.05], cabezaOnda: [[1, -0.08, 0.28]], cara: { parpadeo: 0.5 } },
  tararea:       { dura: 4.4, cabezaOnda: [[2, 0.09, 0.8], [1, 0.03, 1.6]], troncoOnda: [[2, 0.03, 0.8]], cara: { sonrisa: 0.5, boca: 0.15 } },
  chifla:        { dura: 3.0, cabeza: [0, -0.10, 0], cabezaOnda: [[0, 0.12, 0.45]], cara: { boca: 0.3 } },
  baila_poquito: { dura: 3.8, d: { en: 'ombligo', a: [0.15, 0.08, 0.20], codo: [1, -0.6, -0.2], dedos: [-0.4, 0.3, 1], palma: DEN, onda: [[1, 0.05, 1.8]] }, i: { en: 'ombligo', a: [0.15, 0.08, 0.20], codo: [1, -0.6, -0.2], dedos: [-0.4, 0.3, 1], palma: DEN, onda: [[1, 0.05, 1.8, 3.14]] }, troncoOnda: [[2, 0.07, 0.9]], cabezaOnda: [[2, 0.10, 0.9, 3.14]], mece: [[0, 0.03, 0.9]], caderaOnda: [[2, 0.08, 0.9]], cara: { sonrisa: 0.9 } },
  victoria:      { dura: 1.8, d: { pasos: [[0, 'libre', 0.10, 0.06, 0.26], [0.35, 'libre', 0.12, 0.26, 0.20], [0.7, 'libre', 0.08, -0.12, 0.24]], codo: [0.7, -1, 0], dedos: [-0.4, 1, 0], palma: DEN }, tronco: [0, -0.03, 0.03], cara: { sonrisa: 1, boca: 0.3 } },
  choca_puno:    { dura: 1.4, d: { pasos: [[0, 'libre', 0.0, -0.22, 0.22], [0.5, 'libre', -0.02, -0.12, 0.50], [0.9, 'libre', 0.0, -0.22, 0.26]], codo: [0.7, -1, 0], dedos: FR, palma: DEN }, cara: { sonrisa: 0.8 } },
  saluda_dos:    { dura: 2.4, ambas: { en: 'libre', a: [0.16, 0.12, 0.22], codo: [0.6, -1, 0], dedos: AR, palma: FR, onda: [[0, 0.07, 2.3]] }, cabeza: [0, -0.03, 0.06], cara: { sonrisa: 1, cejas: 0.6 } },
  saludo_militar: { dura: 1.8, d: { pasos: [[0, 'ojos', 0.09, 0.05, 0.0], [0.9, 'ojos', 0.09, 0.05, 0.0], [1.3, 'ojos', 0.24, 0.10, 0.16]], codo: [1, -0.3, 0], dedos: [-0.7, 0.7, 0.1], palma: AB }, tronco: [0, -0.05, 0], cara: { sonrisa: 0.6 } },
  rie_tapado:    { dura: 2.4, d: { en: 'boca', a: [0.01, -0.01, 0.045], codo: [1, -0.7, 0.2], dedos: [-0.7, 0.7, 0], palma: [0, 0, -1] }, tronco: [0, 0.06, 0], troncoOnda: [[1, 0.025, 4.0]], cabeza: [0.12, 0.12, 0.08], cara: { sonrisa: 1 } },
  manos_cara:    { dura: 2.4, ambas: { en: 'boca', a: [0.075, 0.01, -0.02], codo: [1, -0.8, 0.2], dedos: [-0.15, 1, 0], palma: DEN }, cabeza: [0, -0.06, 0.04], cara: { cejas: 1, boca: 0.5, sonrisa: 0.6 } },
  mano_corazon:  { dura: 3.0, ambas: { en: 'pecho', a: [-0.03, 0.02, 0.045], codo: [1, -0.6, 0.1], dedos: [-1, 0.3, 0], palma: [0, 0, -1] }, cabeza: [0, -0.06, 0.12], cara: { sonrisa: 0.5, parpadeo: 0.4 } },
  corazon:       { dura: 2.8, ambas: { en: 'pecho', a: [0.03, 0.09, 0.22], codo: [1, -0.5, 0], dedos: [-0.7, 0.5, 0], palma: [-0.4, 0, 1] }, cabeza: [0, 0, 0.12], cara: { sonrisa: 1 } },
  beso_chef:     { dura: 2.0, d: { pasos: [[0, 'boca', 0.01, -0.02, 0.05], [0.8, 'boca', 0.01, -0.02, 0.05], [1.2, 'boca', 0.16, 0.10, 0.24]], codo: [1, -0.7, 0], dedos: [-0.4, 0.8, 0.2], palma: [0, 0.2, -1] }, cabeza: [0, -0.08, 0.05], cara: { sonrisa: 0.7, parpadeo: 0.5 } },
  siente_brisa:  { dura: 5.0, ambas: { en: 'libre', a: [0.16, -0.40, -0.03], codo: [0.6, -0.2, -1], dedos: [0.4, -0.9, 0.2], palma: FR }, tronco: [0, -0.07, 0], cabeza: [0, -0.16, 0], cabezaOnda: [[0, 0.10, 0.16]], cara: { parpadeo: 1, sonrisa: 0.5 } },
  huele_flor:    { dura: 5.0, baja: 0.16, tronco: [0, 0.56, 0], cabeza: [0, 0.04, 0], d: { en: 'boca', a: [0.03, -0.12, 0.12], codo: [1, -0.3, 0], dedos: [-0.5, 0.5, 0.6], palma: AR }, i: { en: 'muslo', a: [0.0, 0.05, 0.0], dedos: AB, palma: DEN }, cara: { parpadeo: 0.8, sonrisa: 0.5 } },
  huele_rico:    { dura: 2.8, cabeza: [0.15, -0.14, 0], cabezaOnda: [[0, 0.16, 0.4]], tronco: [0, -0.04, 0], cara: { sonrisa: 0.5, parpadeo: 0.7 } },
  soba_panza:    { dura: 2.8, d: { en: 'ombligo', a: [0.0, 0.0, 0.03], codo: [1, -0.4, 0], dedos: DEN, palma: [0, 0, -1], onda: [[0, 0.04, 0.9], [1, 0.03, 0.9, 1.57]] }, cabeza: [0, 0.12, 0.05], cara: { sonrisa: 0.3 } },
  mira_alla:     { dura: 4.4, cabeza: [0.52, -0.04, 0], tronco: [0.12, 0, 0], cara: { cejas: 0.2 } },
  mira_piso:     { dura: 3.2, cabeza: [0.10, 0.36, 0], tronco: [0, 0.04, 0] },
  se_asoma:      { dura: 4.4, tronco: [0.05, 0.34, 0.08], cabeza: [0.12, -0.16, 0], ambas: { en: 'muslo', a: [0.0, 0.06, 0.02], dedos: AB, palma: DEN }, corre: [0, -0.05], cara: { cejas: 0.6 } },
  recoge:        { dura: 3.6, baja: 0.42, corre: [0, -0.10], piesD: [0.03, 0, 0.14], piesI: [0.03, 0.03, -0.14], rodilla: [0.3, 0.2, 1], tronco: [0, 0.62, 0], d: { pasos: [[0, 'piso', 0.06, 0.12, 0.46], [1.4, 'piso', 0.02, 0.07, 0.48], [2.6, 'pecho', 0.02, -0.16, 0.26]], codo: [1, 0, 0], dedos: [-0.2, -0.8, 0.5], palma: AB }, i: { en: 'muslo', a: [0, 0.06, 0.10], dedos: [-0.4, -0.5, 0.8], palma: AB } },
  limpia_barra:  { d: { en: 'ombligo', a: [0.05, 0.02, 0.40], codo: [1, -0.4, 0], dedos: [-0.3, -0.1, 1], palma: AB, onda: [[0, 0.17, 0.7], [2, 0.05, 1.4]] }, i: { en: 'ombligo', a: [0.16, 0.0, 0.30], dedos: FR, palma: AB }, tronco: [0, 0.20, 0], troncoOnda: [[0, 0.06, 0.7]], cabeza: [0, 0.22, 0] },
  prueba:        { dura: 3.2, d: { pasos: [[0, 'ombligo', 0.02, 0.12, 0.34], [1.0, 'boca', 0.04, -0.04, 0.15], [1.8, 'boca', 0.04, -0.04, 0.15], [2.6, 'ombligo', 0.02, 0.12, 0.34]], codo: [0.8, -1, 0], dedos: [-0.6, 0.1, 0.6], palma: [-0.3, -0.3, -1] }, cabeza: [0, 0.04, 0.06], objeto: { que: 'tenedor', mano: 'd' }, cara: { cejas: 0.5 } },
  susurra:       { dura: 3.4, d: { en: 'boca', a: [0.05, 0.0, 0.05], codo: [1, -0.7, 0], dedos: [-0.1, 1, 0.3], palma: DEN }, tronco: [0, 0.16, 0], cabeza: [0.20, 0.02, 0], cara: { habla: true, sonrisa: 0.5 } },
  apoya_barba:   { d: { en: 'barba', a: [0.03, -0.055, 0.0], codo: [0.2, -1, 0.5], dedos: [-0.4, 0.9, 0], palma: [-0.4, 0.4, -0.8] }, tronco: [0, 0.16, 0.05], cabeza: [0, 0.05, 0.13] },
  codos_mesa:    { ambas: { en: 'mesa', a: [-0.07, 0.10, 0.34], codo: [1, -0.6, 0], dedos: [-0.8, 0.4, 0.3], palma: AB }, tronco: [0, 0.16, 0] },
  tamborilea:    { dura: 3.0, d: { en: 'muslo', a: [0.0, 0.03, 0.08], dedos: [-0.1, -0.2, 1], palma: AB, onda: [[1, 0.012, 5.2]] }, cabezaOnda: [[1, 0.03, 1.3]] },
  se_abraza_rodilla: { ambas: { en: 'rodilla', a: [-0.10, 0.04, 0.02], codo: [0.8, -0.8, 0], dedos: [-0.9, -0.2, 0.3], palma: AB }, tronco: [0, 0.14, 0] },
  se_ve_unas:    { dura: 3.0, d: { en: 'pecho', a: [0.0, -0.06, 0.26], codo: [0.7, -1, 0], dedos: [-0.4, 0.8, 0.4], palma: [0.2, 0.3, 1] }, cabeza: [-0.05, 0.28, 0.08] },
  revuelve_taza: { dura: 3.6, d: { en: 'mesa', a: [-0.02, 0.17, 0.32], codo: [0.9, -0.7, 0], dedos: [-0.4, -0.5, 0.6], palma: DEN, onda: [[0, 0.018, 1.5], [2, 0.018, 1.5, 1.57]] }, cabeza: [0, 0.26, 0] },
  idea:          { dura: 2.0, tipo: 'habla', d: { pasos: [[0, 'barba', 0.03, -0.05, 0.06], [0.6, 'ojos', 0.16, 0.06, 0.10]], codo: [0.8, -1, 0], dedos: AR, palma: [-0.4, 0, 1] }, cabeza: [0, -0.08, 0], cara: { cejas: 1, sonrisa: 0.7, boca: 0.2 } },
  ven_aca:       { dura: 2.2, tipo: 'habla', d: { en: 'libre', a: [0.06, -0.06, 0.38], codo: [0.7, -1, 0], dedos: [-0.1, 0.7, 0.4], palma: [0, 0.6, -1], onda: [[2, 0.09, 1.7], [1, 0.05, 1.7, 1.2]] }, cabeza: [0, 0, 0.08], cara: { sonrisa: 0.7 } },
  alto_ahi:      { dura: 1.8, tipo: 'habla', d: { en: 'libre', a: [0.02, -0.06, 0.48], codo: [0.7, -1, 0], dedos: [0, 1, 0.1], palma: FR }, tronco: [0, -0.05, 0], cabeza: [0, 0, -0.06], cara: { cejas: 0.6 } },
  shh:           { dura: 2.0, tipo: 'habla', d: { en: 'boca', a: [0.0, -0.02, 0.05], codo: [0.7, -1, 0], dedos: AR, palma: DEN }, tronco: [0, 0.10, 0], cara: { cejas: 0.5, sonrisa: 0.4 } },
  promesa:       { dura: 2.2, tipo: 'habla', d: { en: 'libre', a: [0.10, 0.02, 0.22], codo: [0.6, -1, 0], dedos: AR, palma: FR }, i: { en: 'pecho', a: [-0.03, 0.02, 0.05], codo: [1, -0.6, 0], dedos: DEN, palma: [0, 0, -1] }, cara: { cejas: 0.4 } },
  asi_fue:       { dura: 2.8, tipo: 'habla', ambas: { pasos: [[0, 'pecho', 0.06, 0.0, 0.28], [0.8, 'libre', 0.26, 0.10, 0.30], [1.7, 'libre', 0.20, -0.24, 0.32]], codo: [0.8, -1, 0], dedos: [0.1, 0.5, 1], palma: [-0.4, 0.8, 0.2] }, tronco: [0, -0.04, 0], cara: { cejas: 0.9, sonrisa: 0.6 } },
  olas:          { dura: 2.8, tipo: 'habla', d: { en: 'libre', a: [0.02, -0.16, 0.40], dedos: [-0.3, 0.1, 1], palma: AB, onda: [[0, 0.16, 0.5], [1, 0.05, 1.5]] }, cabezaOnda: [[0, 0.10, 0.5]], cara: { sonrisa: 0.4 } },
  incredulo:     { dura: 2.2, tipo: 'oye', d: { en: 'ojos', a: [0.0, 0.05, 0.02], codo: [1, -0.4, 0.2], dedos: [-0.9, 0.5, 0], palma: [0, 0, -1] }, cabeza: [0, 0.16, 0], cabezaOnda: [[0, 0.14, 1.0]], cara: { sonrisa: 0.5, parpadeo: 0.6 } },
  se_inclina:    { dura: 3.2, tipo: 'oye', tronco: [0, 0.17, 0], cabeza: [0, -0.10, 0.10], cara: { cejas: 0.5 } },
  se_echa_atras: { dura: 2.6, tipo: 'oye', tronco: [0, -0.13, 0], cabeza: [0, 0.03, -0.08], cara: { cejas: 0.7 } },

  // ── Con algo en la mano ──
  trae_copa:     { d: { en: 'libre', a: [-0.02, -0.26, 0.28], codo: [0.5, -1, -0.2], dedos: [-0.6, 0, 0.8], palma: [-0.8, 0, -0.5] }, objeto: { que: 'copa', mano: 'd' } },
  trae_vaso:     { d: { en: 'libre', a: [-0.02, -0.27, 0.26], codo: [0.5, -1, -0.2], dedos: [-0.6, 0, 0.8], palma: [-0.8, 0, -0.5] }, objeto: { que: 'coctel', mano: 'd' } },
  bebe:          { dura: 3.6, d: { pasos: [[0, 'libre', -0.02, -0.26, 0.28], [0.9, 'boca', 0.05, -0.05, 0.13], [2.2, 'boca', 0.05, -0.05, 0.13], [3.2, 'libre', -0.02, -0.26, 0.28]], codo: [0.7, -1, 0], dedos: [-0.7, 0.1, 0.4], palma: [-0.5, 0, -0.9] }, cabeza: [0, -0.07, 0], objeto: { que: 'copa', mano: 'd', suyo: true } },
  brinda:        { dura: 3.4, d: { pasos: [[0, 'libre', -0.02, -0.26, 0.28], [0.7, 'entre', 0, 0.52, 0], [1.5, 'entre', 0, 0.52, 0], [2.2, 'boca', 0.05, -0.05, 0.13], [3.0, 'boca', 0.05, -0.05, 0.13]], codo: [0.6, -1, 0], dedos: [-0.6, 0.1, 0.7], palma: [-0.8, 0, -0.5] }, cara: { sonrisa: 1, cejas: 0.4 }, objeto: { que: 'copa', mano: 'd', suyo: true } },
  brinda_todos:  { dura: 3.6, d: { pasos: [[0, 'libre', 0, -0.25, 0.28], [0.7, 'libre', 0.0, 0.16, 0.42], [1.7, 'libre', 0.0, 0.16, 0.42], [2.4, 'boca', 0.05, -0.05, 0.13], [3.2, 'boca', 0.05, -0.05, 0.13]], codo: [0.6, -1, 0], dedos: [-0.6, 0.1, 0.7], palma: [-0.8, 0, -0.5] }, cara: { sonrisa: 1 }, objeto: { que: 'copa', mano: 'd', suyo: true } },
  toma_cafe:     { dura: 3.6, d: { pasos: [[0, 'mesa', 0.05, 0.14, 0.30], [0.9, 'boca', 0.05, -0.04, 0.12], [2.2, 'boca', 0.05, -0.04, 0.12], [3.2, 'mesa', 0.05, 0.14, 0.30]], codo: [0.7, -1, 0], dedos: [-0.7, 0.1, 0.4], palma: [-0.5, 0, -0.9] }, objeto: { que: 'taza', mano: 'd' } },
  come:          { dura: 4.2, d: { pasos: [[0, 'mesa', 0.02, 0.12, 0.34], [0.9, 'mesa', 0.0, 0.08, 0.36], [1.9, 'boca', 0.04, -0.04, 0.17], [2.6, 'boca', 0.04, -0.04, 0.17], [3.6, 'mesa', 0.02, 0.12, 0.34]], codo: [0.8, -1, 0], dedos: [-0.6, 0.1, 0.6], palma: [-0.3, -0.3, -1] }, tronco: [0, 0.10, 0], cabeza: [0, 0.10, 0], objeto: { que: 'tenedor', mano: 'd' } },
  ve_celular:    { d: { en: 'pecho', a: [0.03, -0.08, 0.27], codo: [0.6, -1, 0], dedos: [-0.3, 0.8, 0.5], palma: [0, 0.5, -1] }, cabeza: [-0.06, 0.34, 0], objeto: { que: 'celular', mano: 'd' } },
  escribe_celular: { ambas: { en: 'pecho', a: [0.035, -0.12, 0.25], codo: [0.7, -1, 0], dedos: [-0.3, 0.7, 0.6], palma: [-0.5, 0.5, -0.8], onda: [[1, 0.006, 4]] }, cabeza: [0, 0.36, 0], objeto: { que: 'celular', en: 'pecho', a: [0, -0.02, 0.29], giro: [-0.7, 0, 0] } },
  habla_telefono: { d: { en: 'oreja', a: [0.045, -0.055, 0.03], codo: [0.9, -1, 0.2], dedos: [-0.15, 1, -0.1], palma: DEN }, cabeza: [0, 0, -0.08], objeto: { que: 'celular', mano: 'd' }, cara: { habla: true } },
  selfie:        { dura: 4.5, d: { en: 'libre', a: [0.05, 0.16, 0.42], codo: [0.6, -1, 0], dedos: [-0.4, 0.9, 0.1], palma: [0, -0.2, -1] }, cabeza: [-0.10, -0.12, 0.12], cara: { sonrisa: 1, cejas: 0.3 }, objeto: { que: 'celular', mano: 'd' } },
  toma_foto:     { dura: 4.0, ambas: { en: 'ojos', a: [0.055, -0.03, 0.13], codo: [1, -0.8, 0], dedos: [-0.3, 0.9, 0.3], palma: [-0.7, 0, -0.5] }, cabeza: [0, 0.03, 0], objeto: { que: 'camara', en: 'ojos', a: [0, 0.005, 0.13], giro: [0, 0, 0] } },
  foto_celular:  { dura: 4.0, ambas: { en: 'ojos', a: [0.06, -0.03, 0.30], codo: [0.9, -1, 0], dedos: [-0.3, 0.9, 0.3], palma: [-0.7, 0, -0.5] }, objeto: { que: 'celular', en: 'ojos', a: [0, 0.01, 0.33], giro: [0, 0, 1.5708] } },
  lee:           { ambas: { en: 'pecho', a: [0.085, -0.13, 0.27], codo: [0.8, -1, 0], dedos: [-0.35, 0.6, 0.6], palma: [-0.3, 0.6, -0.7] }, cabeza: [0, 0.36, 0], cabezaOnda: [[0, 0.05, 0.22]], objeto: { que: 'libro', en: 'pecho', a: [0, -0.06, 0.31], giro: [-0.75, 0, 0] } },
  pasa_hoja:     { dura: 1.6, d: { pasos: [[0, 'pecho', 0.08, -0.08, 0.31], [0.8, 'pecho', -0.09, -0.02, 0.32], [1.4, 'pecho', 0.08, -0.11, 0.28]], codo: [0.8, -1, 0], dedos: [-0.7, 0.4, 0.5], palma: [0, 0, -1] } },
  binoculares:   { ambas: { en: 'ojos', a: [0.055, -0.03, 0.09], codo: [1, -0.6, 0.1], dedos: [-0.3, 0.8, 0.4], palma: [-1, 0, -0.2] }, cabezaOnda: [[0, 0.30, 0.10]], objeto: { que: 'binoculares', en: 'ojos', a: [0, 0, 0.10], giro: [0, 0, 0] } },
  toma_nota:     { i: { en: 'ombligo', a: [-0.03, 0.10, 0.24], codo: [1, -0.6, 0], dedos: [-0.8, 0.1, 0.6], palma: AR }, d: { en: 'ombligo', a: [0.02, 0.17, 0.27], codo: [0.9, -0.8, 0], dedos: [-0.7, -0.3, 0.6], palma: [-0.3, -0.8, -0.2], onda: [[0, 0.02, 2.2], [2, 0.012, 3.1]] }, cabeza: [0, 0.34, 0], objeto: { que: 'tabla', en: 'ombligo', a: [0.02, 0.17, 0.30], giro: [-1.05, 0, 0] } },
  charola:       { d: { en: 'libre', a: [0.12, 0.02, 0.18], codo: [0.6, -1, 0], dedos: [0.2, 0.1, -1], palma: AR }, i: { en: 'cadera', a: [-0.10, 0.08, -0.14], codo: [1, 0, -0.6], dedos: [-1, -0.4, 0], palma: [0, 0, -1] }, objeto: { que: 'charola', mano: 'd', a: [0, 0.005, 0] } },
  sirve:         { dura: 4.4, d: { en: 'libre', a: [-0.05, -0.12, 0.44], codo: [0.9, -0.4, 0], dedos: [-0.6, 0.1, 0.8], palma: [-0.7, -0.4, -0.3] }, i: { en: 'cadera', a: [-0.10, 0.08, -0.14], codo: [1, 0, -0.6], dedos: [-1, -0.4, 0], palma: [0, 0, -1] }, tronco: [0, 0.20, 0], cabeza: [0, 0.24, 0], objeto: { que: 'botella', mano: 'd', inclina: 1.35 } },
  // El servicio, siempre con la charola en la derecha (postura «charola»): con la izquierda levanta el vaso de o.g.punto, limpia y pone el otro. Los tiempos los lee capa_bebidas.js
  levanta_vaso:  { dura: 2.5, tipo: 'juego', i: { pasos: [[0, 'cadera', 0.02, 0.06, 0.12], [0.7, 'hacia', 0, 0, 0.68], [1.0, 'hacia', 0, 0, 0.68], [1.7, 'libre', -0.30, -0.02, 0.32], [2.1, 'libre', -0.30, -0.04, 0.30], [2.5, 'cadera', 0.02, 0.06, 0.14]], codo: [1, -0.5, 0], dedos: [-0.35, 0, 1], palma: [-1, 0, 0] }, tronco: [0, 0.26, 0], cabeza: [0, 0.26, 0] },
  limpia_mesa:   { dura: 2.3, tipo: 'juego', i: { pasos: [[0, 'cadera', 0.02, 0.06, 0.12], [0.45, 'hacia', 0, 0, 0.66], [2.3, 'hacia', 0, 0, 0.66]], codo: [1, -0.3, 0], dedos: [-0.3, -0.1, 1], palma: [0, -1, 0], onda: [[0, 0.10, 0.9], [2, 0.05, 1.8]] }, tronco: [0, 0.28, 0], cabeza: [0, 0.26, 0] },
  pone_vaso:     { dura: 2.3, tipo: 'juego', i: { pasos: [[0, 'cadera', 0.02, 0.06, 0.14], [0.5, 'libre', -0.30, -0.02, 0.30], [0.8, 'libre', -0.30, 0.0, 0.32], [1.5, 'hacia', 0, 0, 0.68], [1.8, 'hacia', 0, 0, 0.68], [2.3, 'cadera', 0.02, 0.06, 0.14]], codo: [1, -0.5, 0], dedos: [-0.35, 0, 1], palma: [-1, 0, 0] }, tronco: [0, 0.24, 0], cabeza: [0, 0.24, 0] },
  regadera:      { d: { en: 'libre', a: [0.02, -0.38, 0.32], codo: [0.6, -0.4, -0.8], dedos: [0, -0.4, 1], palma: DEN, onda: [[0, 0.12, 0.28]] }, tronco: [0, 0.16, 0], troncoOnda: [[0, 0.16, 0.28]], cabeza: [0, 0.34, 0], objeto: { que: 'regadera', mano: 'd', inclina: 0.45, agua: true } },
  poda:          { ambas: { en: 'pecho', a: [0.05, -0.14, 0.34], codo: [1, -0.4, 0], dedos: [-0.4, 0, 1], palma: DEN, onda: [[0, 0.035, 1.5], [1, 0.05, 0.21]] }, tronco: [0, 0.18, 0], cabeza: [0, 0.18, 0], objeto: { que: 'tijeras', en: 'pecho', a: [0, -0.14, 0.44], giro: [0, 0, 0] } },
  barre:         { d: { en: 'pecho', a: [-0.02, 0.02, 0.22], codo: [1, -0.6, 0], dedos: [-0.9, 0.1, 0.4], palma: AB, onda: [[0, 0.05, 0.6]] }, i: { en: 'ombligo', a: [-0.02, 0.0, 0.26], codo: [1, -0.6, 0], dedos: [-0.9, 0.1, 0.4], palma: AR, onda: [[0, 0.16, 0.6, 3.14]] }, tronco: [0, 0.16, 0], troncoOnda: [[0, 0.12, 0.6]], cabeza: [0, 0.28, 0], objeto: { que: 'escoba', entre: ['d', 'i'] } },
  limpia_agua:   { d: { en: 'ombligo', a: [0.08, 0.17, 0.08], codo: [1, -0.4, -0.6], dedos: [-0.6, 0, 0.8], palma: AB, onda: [[2, 0.10, 0.35]] }, i: { en: 'ombligo', a: [-0.02, 0.02, 0.46], codo: [1, -0.6, 0], dedos: [-0.6, 0, 0.8], palma: AR, onda: [[2, 0.10, 0.35]] }, tronco: [0.2, 0.12, 0], cabeza: [0, 0.22, 0], objeto: { que: 'red', entre: ['d', 'i'] } },
  radio:         { dura: 4.0, d: { en: 'boca', a: [0.10, -0.06, 0.11], codo: [0.8, -1, 0], dedos: [-0.2, 0.9, 0.1], palma: [-0.7, 0, -0.7] }, cabeza: [-0.12, 0.05, -0.05], cara: { habla: true }, objeto: { que: 'radio', mano: 'd' } },
  coctelera:     { dura: 4.4, d: { en: 'oreja', a: [0.10, -0.10, 0.14], codo: [1, -0.6, 0], dedos: [-0.6, 0.5, 0.4], palma: DEN, onda: [[2, 0.075, 3.6], [1, 0.04, 3.6]] }, i: { en: 'oreja', a: [0.02, -0.20, 0.16], codo: [1, -0.6, 0], dedos: [-0.6, 0.5, 0.4], palma: AR, onda: [[2, 0.075, 3.6], [1, 0.04, 3.6]] }, cara: { sonrisa: 0.6 }, objeto: { que: 'coctelera', mano: 'd' } },
  seca_copa:     { i: { en: 'pecho', a: [0.04, -0.10, 0.23], codo: [0.8, -1, 0], dedos: [-0.5, 0.5, 0.6], palma: [-0.6, 0.3, -0.5] }, d: { en: 'pecho', a: [0.03, -0.05, 0.24], codo: [0.9, -0.8, 0], dedos: [-0.9, 0.2, 0.2], palma: [0, 0, -1], onda: [[0, 0.03, 1.8], [1, 0.02, 1.8, 1.57]] }, cabeza: [0, 0.26, 0], objeto: { que: 'copa', mano: 'i' } },
  pone_mesa:     { dura: 5.0, d: { pasos: [[0, 'pecho', 0.02, -0.12, 0.24], [1.1, 'ombligo', 0.02, 0.00, 0.50], [1.9, 'ombligo', 0.02, 0.00, 0.50], [2.9, 'pecho', 0.02, -0.12, 0.24], [3.8, 'ombligo', 0.16, 0.00, 0.46], [4.5, 'ombligo', 0.16, 0.00, 0.46]], codo: [0.8, -1, 0], dedos: [-0.5, 0, 0.9], palma: [-0.8, 0, -0.4] }, i: { en: 'ombligo', a: [0.10, -0.02, 0.36], codo: [1, -0.6, 0], dedos: [-0.2, -0.2, 1], palma: AB }, tronco: [0, 0.24, 0], cabeza: [0, 0.24, 0], objeto: { que: 'copa', mano: 'd' } },
  corta:         { d: { en: 'ombligo', a: [0.02, 0.04, 0.40], codo: [1, -0.6, 0], dedos: [-0.3, -0.3, 0.9], palma: DEN, onda: [[1, 0.045, 1.7], [2, 0.025, 1.7, 1.57]] }, i: { en: 'ombligo', a: [0.04, 0.00, 0.40], codo: [1, -0.6, 0], dedos: [-0.7, -0.4, 0.6], palma: AB }, tronco: [0, 0.16, 0], cabeza: [0, 0.32, 0], objeto: { que: 'cuchillo', mano: 'd' } },
  tiende:        { d: { en: 'ombligo', a: [0.10, -0.22, 0.52], codo: [1, -0.3, 0], dedos: [-0.2, -0.3, 1], palma: AB, onda: [[0, 0.20, 0.45], [2, 0.08, 0.9]] }, i: { en: 'ombligo', a: [0.08, -0.22, 0.46], codo: [1, -0.3, 0], dedos: [-0.2, -0.3, 1], palma: AB, onda: [[0, 0.08, 0.45, 3.14]] }, baja: 0.10, tronco: [0, 0.52, 0], troncoOnda: [[0, 0.08, 0.45]], cabeza: [0, 0.10, 0] },
  pule:          { d: { en: 'ombligo', a: [0.06, 0.04, 0.42], codo: [1, -0.4, 0], dedos: [-0.2, -0.1, 1], palma: AB, onda: [[0, 0.20, 0.8], [2, 0.05, 1.6]] }, i: { en: 'ombligo', a: [0.24, 0.02, 0.32], codo: [1, -0.3, 0], dedos: FR, palma: AB }, tronco: [0, 0.24, 0], troncoOnda: [[0, 0.08, 0.8]], cabeza: [0, 0.24, 0], objeto: { que: 'trapo', mano: 'd' } },
  jala_cabo:     { d: { en: 'ombligo', a: [-0.02, 0.05, 0.30], codo: [1, -0.4, -0.3], dedos: [-0.8, 0, 0.5], palma: AB, onda: [[2, 0.14, 0.5]] }, i: { en: 'ombligo', a: [-0.02, 0.03, 0.44], codo: [1, -0.4, 0], dedos: [-0.8, 0, 0.5], palma: AR, onda: [[2, 0.14, 0.5, 3.14]] }, baja: 0.06, piesD: [0.03, 0, -0.16], piesI: [0.03, 0, 0.16], tronco: [0, 0.10, 0], troncoOnda: [[1, 0.09, 0.5]], cabeza: [0, 0.18, 0] },
  audifono_dj:   { i: { en: 'oreja', a: [0.05, 0.0, 0.02], codo: [1, -0.8, 0.1], dedos: [-0.1, 1, 0], palma: DEN }, d: { en: 'ombligo', a: [0.06, 0.02, 0.36], codo: [0.8, -0.8, 0], dedos: [-0.2, -0.1, 1], palma: AB, onda: [[0, 0.03, 1.05], [2, 0.03, 0.5]] }, cabeza: [0, 0.16, 0.10], cabezaOnda: [[1, 0.08, 2.1]], mece: [[1, 0.012, 2.1]] },
  guitarra:      { i: { en: 'pecho', a: [0.36, 0.0, 0.17], codo: [0.6, -1, 0], dedos: [-0.3, 0.6, 0.4], palma: [-0.2, 0.3, -1], onda: [[0, 0.035, 0.4]] }, d: { en: 'ombligo', a: [0.03, 0.08, 0.21], codo: [1, 0.3, 0], dedos: [-0.8, -0.5, 0.2], palma: [0, 0, -1], onda: [[1, 0.055, 2.2]] }, cabeza: [0.12, 0.16, 0.05], cabezaOnda: [[2, 0.05, 0.55]], troncoOnda: [[2, 0.03, 0.55]], cara: { sonrisa: 0.4, habla: true }, objeto: { que: 'guitarra', en: 'ombligo', a: [0, 0.09, 0.15], giro: [0, 0, 0.32] } },
  pinta:         { d: { en: 'libre', a: [-0.06, -0.06, 0.44], codo: [0.7, -1, 0], dedos: [-0.2, 0.1, 1], palma: DEN, onda: [[0, 0.09, 0.42], [1, 0.05, 0.9]] }, i: { en: 'ombligo', a: [0.10, 0.06, 0.20], codo: [1, -0.6, 0], dedos: [-0.6, 0, 0.8], palma: AR }, cabeza: [-0.05, 0.08, 0.10], objeto: { que: 'pincel', mano: 'd' } },
  malvavisco:    { d: { en: 'libre', a: [-0.04, -0.24, 0.38], codo: [0.7, -1, 0], dedos: [-0.1, -0.05, 1], palma: DEN, onda: [[0, 0.03, 0.3]] }, cabeza: [0, 0.18, 0], objeto: { que: 'vara', mano: 'd' } },
  carga_maleta:  { d: { en: 'cadera', a: [0.10, -0.16, 0.0], codo: [0.3, 0, -1], dedos: AB, palma: DEN }, tronco: [0, 0, 0.05], objeto: { que: 'maleta', mano: 'd' } },
  lleva_toallas: { ambas: { en: 'ombligo', a: [0.10, 0.03, 0.27], codo: [0.8, -1, 0], dedos: [-0.5, 0.1, 0.8], palma: AR }, objeto: { que: 'toallas', en: 'ombligo', a: [0, 0.12, 0.30], giro: [0, 0, 0] } },
  lleva_pieza:   { ambas: { en: 'pecho', a: [0.13, -0.20, 0.30], codo: [0.9, -1, 0], dedos: [-0.4, 0.1, 0.9], palma: [-1, 0.4, 0] }, tronco: [0, -0.05, 0] },
  come_suelo:    { dura: 4.0, d: { pasos: [[0, 'rodilla', -0.02, 0.08, 0.10], [0.9, 'rodilla', 0.02, 0.02, 0.12], [1.9, 'boca', 0.03, -0.03, 0.06], [2.6, 'boca', 0.03, -0.03, 0.06], [3.5, 'rodilla', -0.02, 0.08, 0.06]], codo: [0.8, -1, 0], dedos: [-0.6, 0.3, 0.3], palma: [-0.3, 0, -1] }, tronco: [0, 0.08, 0], cara: { sonrisa: 0.2 } },
  canta:         { d: { en: 'libre', a: [0.04, -0.12, 0.34], codo: [0.7, -1, 0], dedos: [-0.3, 0.4, 0.9], palma: [-0.4, 0.8, 0], onda: [[0, 0.09, 0.27], [1, 0.07, 0.38]] }, i: { en: 'pecho', a: [0.02, 0.0, 0.05], codo: [1, -0.7, 0], dedos: DEN, palma: [0, 0, -1] }, tronco: [0, -0.05, 0], troncoOnda: [[2, 0.05, 0.42]], cabeza: [0, -0.10, 0], cabezaOnda: [[2, 0.08, 0.42], [0, 0.18, 0.13]], cara: { habla: true, sonrisa: 0.3 } },
  toca_placa:    { dura: 1.3, d: { en: 'hacia', a: [0, 0, 0.57], dedos: 'hacia', palma: [-0.2, -1, 0] }, cabeza: [0, 0.10, 0] },      // picar un apagador o un botón (capa_rondas.js); `punto` = la tecla
  senala_cielo:  { dura: 3.4, tipo: 'habla', d: { en: 'hacia', a: [0, 0, 0.60], dedos: 'hacia', palma: [-0.7, -0.7, 0] }, cabeza: [-0.1, -0.38, 0], cara: { cejas: 0.4, sonrisa: 0.3 } },
  cartas:        { i: { en: 'pecho', a: [0.02, -0.15, 0.24], codo: [0.8, -1, 0], dedos: [-0.4, 0.8, 0.3], palma: [0, 0.2, -1] }, d: { en: 'mesa', a: [0.05, 0.05, 0.26], dedos: [-0.4, 0, 0.9], palma: AB }, cabeza: [0, 0.27, 0], objeto: { que: 'cartas', mano: 'i' } },
  pone_ficha:    { dura: 2.0, d: { pasos: [[0, 'mesa', 0.05, 0.06, 0.22], [0.7, 'mesa', -0.06, 0.22, 0.38], [1.0, 'mesa', -0.10, 0.05, 0.42], [1.6, 'mesa', 0.05, 0.06, 0.22]], codo: [0.9, -0.7, 0], dedos: [-0.4, -0.2, 0.9], palma: AB }, tronco: [0, 0.12, 0], cabeza: [0, 0.26, 0] },
  piensa_jugada: { dura: 5.0, d: { en: 'barba', a: [0.02, -0.05, 0.05], codo: [0.3, -1, 0.3], dedos: [-0.5, 0.8, 0.1], palma: [0, 0.1, -1] }, tronco: [0, 0.10, 0], cabeza: [0, 0.24, 0.05] },
  mira_telescopio: { d: { en: 'ojos', a: [0.06, -0.14, 0.20], codo: [1, -0.8, 0], dedos: [-0.6, 0.2, 0.7], palma: AB }, i: { en: 'muslo', a: [0, 0.02, 0.02], dedos: AB, palma: DEN }, tronco: [0, 0.34, 0], cabeza: [0, -0.16, 0.05], baja: 0.05 },

  // ── Con todo el cuerpo ──
  a_ver_el_mar:  { ambas: { en: 'cadera', a: [0.02, 0.09, 0.01], codo: [1, 0.1, -0.35], dedos: [-0.6, -0.5, 0.7], palma: [-1, 0, 0] }, cabeza: [0, -0.05, 0], tronco: [0, -0.04, 0] },
  en_el_suelo:   { baja: 'suelo', corre: [0, -0.05], piesD: [-0.17, 0.02, 0.30], piesI: [-0.15, 0.05, 0.20], rodilla: [0.85, 0.12, 0.6], ambas: { en: 'muslo', a: [0.02, 0.03, 0.06], dedos: [-0.3, -0.3, 1], palma: AB }, tronco: [0, 0.10, 0] },
  tomando_el_sol: { baja: 'suelo', corre: [0, -0.05], piesD: [0.05, 0.09, 0.78], piesI: [0.05, 0.09, 0.52], rodilla: [0.1, 1, 0.2], ambas: { en: 'cadera', a: [0.13, -0.10, -0.30], codo: [0.5, 0.2, -1], dedos: [0.3, -0.1, -1], palma: AB }, tronco: [0, -0.42, 0], cabeza: [0, 0.10, 0] },
  en_cuclillas:  { baja: 0.52, corre: [0, -0.10], piesD: [0.03, 0, 0.12], piesI: [0.03, 0.03, -0.10], rodilla: [0.5, 0.3, 1], tronco: [0, 0.42, 0], cabeza: [0, 0.10, 0], ambas: { en: 'muslo', a: [0.0, 0.06, 0.16], dedos: [-0.5, -0.5, 0.8], palma: AB } },
  junta_conchas: { dura: 5.0, baja: 0.52, corre: [0, -0.10], piesD: [0.03, 0, 0.12], piesI: [0.03, 0.03, -0.10], rodilla: [0.5, 0.3, 1], tronco: [0, 0.50, 0], cabeza: [0, 0.16, 0], i: { en: 'muslo', a: [0.0, 0.06, 0.16], dedos: [-0.5, -0.5, 0.8], palma: AB }, d: { pasos: [[0, 'piso', 0.02, 0.10, 0.45], [2.0, 'piso', -0.05, 0.07, 0.50], [3.4, 'boca', 0.05, -0.10, 0.28], [4.6, 'boca', 0.05, -0.10, 0.28]], codo: [1, 0, 0], dedos: [-0.3, -0.6, 0.6], palma: AB } },
  siembra:       { baja: 0.55, corre: [0, -0.06], piesD: [0.02, 0, 0.20], piesI: [0.02, 0.06, -0.30], rodilla: [0.25, 0.1, 1], tronco: [0, 0.55, 0], cabeza: [0, 0.18, 0], ambas: { en: 'piso', a: [0.07, 0.10, 0.52], codo: [1, 0.2, 0], dedos: [-0.2, -0.7, 0.7], palma: AB, onda: [[2, 0.05, 0.6], [1, 0.03, 1.2]] } },

  baila_brazos:  { tipo: 'baile', ambas: { en: 'coronilla', a: [0.18, 0.12, 0.04], codo: [1, -0.4, 0], dedos: [-0.2, 1, 0], palma: FR, onda: [[0, 0.10, 1.05], [1, 0.07, 2.1]] }, mece: [[0, 0.05, 1.05], [1, 0.035, 2.1]], baja: 0.05, caderaOnda: [[2, 0.09, 1.05]], troncoOnda: [[2, 0.07, 1.05, 3.14]], cabezaOnda: [[1, 0.07, 2.1]], paso: [0.05, 1.05], cara: { sonrisa: 0.8 } },
  baila_salsa:   { tipo: 'baile', d: { en: 'ombligo', a: [0.13, 0.05, 0.26], codo: [1, -0.6, -0.2], dedos: [-0.4, 0.2, 1], palma: DEN, onda: [[2, 0.09, 1.6], [1, 0.04, 3.2]] }, i: { en: 'ombligo', a: [0.13, 0.05, 0.26], codo: [1, -0.6, -0.2], dedos: [-0.4, 0.2, 1], palma: DEN, onda: [[2, 0.09, 1.6, 3.14], [1, 0.04, 3.2]] }, baja: 0.05, mece: [[0, 0.055, 1.6]], caderaOnda: [[2, 0.12, 1.6], [0, 0.18, 1.6, 1.0]], troncoOnda: [[0, 0.14, 1.6, 4.1]], paso: [0.07, 1.6, 0.13], cara: { sonrisa: 0.9 } },
  baila_cumbia:  { tipo: 'baile', d: { en: 'libre', a: [0.20, -0.06, 0.24], codo: [0.6, -1, 0], dedos: [0.1, 1, 0.2], palma: FR, onda: [[0, 0.08, 0.9], [1, 0.08, 1.8]] }, i: { en: 'cadera', a: [0.03, 0.07, 0.03], codo: [1, 0.1, -0.35], dedos: [-0.6, -0.5, 0.7], palma: [-1, 0, 0] }, baja: 0.06, mece: [[0, 0.06, 0.9], [1, 0.02, 1.8]], caderaOnda: [[2, 0.13, 1.8]], troncoOnda: [[0, 0.20, 0.45]], paso: [0.06, 1.8, 0.10], cara: { sonrisa: 0.8 } },
  baila_palmas:  { tipo: 'baile', ambas: { en: 'pecho', a: [0.03, 0.10, 0.28], dedos: [-0.1, 0.9, 0.5], palma: DEN, onda: [[0, 0.08, 2.1]] }, baja: 0.04, mece: [[0, 0.04, 1.05], [1, 0.025, 2.1]], caderaOnda: [[2, 0.07, 1.05]], cabezaOnda: [[2, 0.09, 1.05]], paso: [0.05, 1.05], cara: { sonrisa: 1 } },
  baila_dj:      { tipo: 'baile', d: { en: 'coronilla', a: [0.12, 0.20, 0.16], codo: [1, -0.3, 0], dedos: [0, 1, 0.3], palma: FR, onda: [[1, 0.08, 2.1]] }, i: { en: 'cadera', a: [0.12, 0.02, 0.12], dedos: [0, -0.4, 1], palma: AB }, baja: 0.05, mece: [[1, 0.035, 2.1]], cabezaOnda: [[1, 0.10, 2.1]], paso: [0.04, 1.05], cara: { sonrisa: 0.7 } },
  baila_pareja_guia:  { tipo: 'baile', i: { en: 'entre', a: [0.34, 0.42, 0], codo: [0.6, -1, 0], dedos: 'su', palma: DEN }, d: { en: 'su_cintura', a: [0.0, 0.05, 0.04], codo: [1, -0.4, 0.2], dedos: [-1, 0.2, 0.2], palma: [0, 0, -1] }, baja: 0.04, mece: [[0, 0.05, 0.8]], caderaOnda: [[2, 0.07, 0.8]], paso: [0.05, 0.8, 0.08], cabeza: [0.10, 0.05, 0.05], cara: { sonrisa: 0.8 } },
  baila_pareja_sigue: { tipo: 'baile', d: { en: 'entre', a: [0.34, 0.42, 0], codo: [0.6, -1, 0], dedos: 'su', palma: DEN }, i: { en: 'su_hombro', a: [0, 0.04, 0.04], codo: [1, -0.4, 0.2], dedos: [-0.4, 0.2, 1], palma: AB }, baja: 0.04, mece: [[0, 0.05, 0.8, 3.14]], caderaOnda: [[2, 0.10, 0.8, 3.14]], paso: [0.05, 0.8, 0.08], cabeza: [-0.10, 0.02, -0.08], cara: { sonrisa: 0.9 } },

  yoga_montana:  { tipo: 'yoga', ambas: { en: 'coronilla', a: [0.045, 0.30, 0.0], codo: [1, 0, 0], dedos: [-0.12, 1, 0], palma: DEN }, cabeza: [0, -0.10, 0], tronco: [0, -0.04, 0], cara: { parpadeo: 0.75 } },
  yoga_guerrero: { tipo: 'yoga', piesD: [0.52, 0, 0.0], piesI: [0.46, 0, 0.0], corre: [0.20, 0], baja: 0.27, rodilla: [1, 0, 0.35], ambas: { en: 'libre', a: [0.55, 0.02, 0], codo: [0, -0.4, -1], dedos: AF, palma: AB }, cabeza: [-1.0, 0, 0] },
  yoga_guerrero1: { tipo: 'yoga', piesD: [0.02, 0, 0.42], piesI: [0.03, 0.05, -0.56], corre: [0, 0.05], baja: 0.24, rodilla: [0.1, 0.1, 1], ambas: { en: 'coronilla', a: [0.09, 0.28, 0.0], codo: [1, 0, 0], dedos: [-0.05, 1, 0], palma: DEN }, tronco: [0, -0.10, 0], cabeza: [0, -0.16, 0] },
  yoga_arbol:    { tipo: 'yoga', piesI: [-0.06, 0.62, 0.05], rodilla: [1, 0.05, 0.30], corre: [0.05, 0], ambas: { en: 'pecho', a: [0.022, 0.0, 0.13], codo: [1, -0.3, 0], dedos: [-0.05, 1, 0.12], palma: DEN } },
  yoga_triangulo: { tipo: 'yoga', piesD: [0.42, 0, 0], piesI: [0.38, 0, 0], corre: [-0.10, 0], baja: 0.10, tronco: [0, 0.06, 0.95], d: { en: 'libre', a: [0.12, -0.54, 0.05], dedos: AB, palma: FR }, i: { en: 'libre', a: [0.05, 0.56, 0.0], codo: [0, 0, -1], dedos: AR, palma: FR }, cabeza: [0.5, -0.2, 0.2] },
  yoga_media_luna: { tipo: 'yoga', ambas: { en: 'coronilla', a: [0.05, 0.28, 0.0], codo: [1, 0, 0], dedos: [-0.12, 1, 0], palma: DEN }, tronco: [0, 0, 0.42], corre: [-0.06, 0], cabeza: [0, 0, 0.10] },
  yoga_silla:    { tipo: 'yoga', baja: 0.27, corre: [0, -0.20], rodilla: [0.05, 0, 1], tronco: [0, 0.42, 0], ambas: { en: 'coronilla', a: [0.12, 0.24, 0.16], codo: [1, 0, 0], dedos: [0, 1, 0.3], palma: DEN }, cabeza: [0, -0.20, 0] },
  yoga_medita:   { tipo: 'yoga', baja: 'suelo', corre: [0, -0.05], piesD: [-0.17, 0.02, 0.30], piesI: [-0.15, 0.05, 0.20], rodilla: [0.85, 0.12, 0.6], ambas: { en: 'rodilla', a: [-0.02, 0.05, 0.0], codo: [0.6, -0.4, -1], dedos: [0.3, 0.1, 1], palma: AR }, cara: { parpadeo: 1, sonrisa: 0.2 } },

  // ── Deporte y juego ──
  listo:         { tipo: 'juego', baja: 0.16, corre: [0, -0.06], piesD: [0.12, 0, 0.04], piesI: [0.12, 0, -0.06], rodilla: [0.2, 0, 1], tronco: [0, 0.24, 0], cabeza: [0, -0.18, 0], ambas: { en: 'ombligo', a: [0.10, 0.04, 0.32], codo: [1, -0.6, 0], dedos: [-0.1, 0.2, 1], palma: [-0.7, 0.7, 0] }, mece: [[1, 0.02, 1.6]] },
  recibe:        { tipo: 'juego', dura: 0.9, baja: 0.26, corre: [0, -0.08], piesD: [0.14, 0, 0.08], piesI: [0.14, 0, -0.10], rodilla: [0.2, 0, 1], tronco: [0, 0.30, 0], cabeza: [0, -0.40, 0], ambas: { pasos: [[0, 'libre', -0.13, -0.42, 0.34], [0.35, 'libre', -0.13, -0.16, 0.50]], codo: [0.4, -1, 0], dedos: [-0.1, -0.1, 1], palma: AR } },
  coloca:        { tipo: 'juego', dura: 0.9, baja: 0.08, ambas: { pasos: [[0, 'ojos', 0.08, 0.10, 0.18], [0.3, 'coronilla', 0.08, 0.02, 0.18], [0.55, 'coronilla', 0.10, 0.22, 0.20]], codo: [1, -0.4, 0], dedos: [-0.2, 1, 0.2], palma: [-0.3, 0.5, 1] }, cabeza: [0, -0.46, 0] },
  remata:        { tipo: 'juego', dura: 1.0, salta: 0.42, d: { pasos: [[0, 'coronilla', 0.14, 0.10, -0.24], [0.42, 'coronilla', 0.08, 0.30, 0.10], [0.62, 'libre', -0.02, 0.05, 0.46], [0.9, 'libre', -0.05, -0.30, 0.34]], codo: [1, 0.2, 0], dedos: [0, 0.8, 0.6], palma: FR }, i: { en: 'libre', a: [0.05, 0.22, 0.40], dedos: [0, 0.6, 1], palma: AB }, tronco: [0.10, -0.06, 0], cabeza: [0, -0.30, 0] },
  lanza_disco:   { tipo: 'juego', dura: 1.3, d: { pasos: [[0, 'pecho', -0.30, -0.12, 0.16], [0.5, 'pecho', -0.30, -0.10, 0.14], [0.78, 'libre', 0.10, -0.12, 0.52], [1.2, 'libre', 0.24, -0.10, 0.44]], codo: [1, -0.3, 0], dedos: [-0.6, 0, 0.8], palma: AB }, tronco: [0.30, 0.08, 0], troncoOnda: [[0, -0.35, 0.38]], piesD: [0.06, 0, 0.20], piesI: [0.06, 0, -0.12], baja: 0.06, objeto: { que: 'disco', mano: 'd', hasta: 0.72 } },
  atrapa:        { tipo: 'juego', dura: 1.0, ambas: { en: 'pecho', a: [0.06, 0.06, 0.38], codo: [1, -0.6, 0], dedos: [-0.2, 0.7, 0.7], palma: [-0.4, 0, 1] }, baja: 0.07, piesD: [0.10, 0, 0.05], piesI: [0.10, 0, -0.05], cara: { sonrisa: 0.7 } },
  celebra:       { tipo: 'juego', dura: 2.2, salta: 0.16, ambas: { en: 'coronilla', a: [0.18, 0.24, 0.0], codo: [1, 0, 0], dedos: [0, 1, 0], palma: FR, onda: [[1, 0.06, 2.2]] }, cabeza: [0, -0.16, 0], cara: { sonrisa: 1, boca: 0.6 } },
  ni_modo:       { tipo: 'juego', dura: 2.4, ambas: { en: 'coronilla', a: [0.05, -0.02, 0.0], codo: [1, 0.1, 0.2], dedos: [-1, 0.2, 0], palma: AB }, tronco: [0, 0.08, 0], cabeza: [0, 0.14, 0], cara: { cejas: 0.7 } },
  estira_pierna: { dura: 6.0, piesI: [0.0, 0.42, -0.30], rodilla: [0.0, -0.6, 0.8], i: { en: 'pie', a: [0.0, 0.02, -0.02], codo: [0.5, 0, -1], dedos: AB, palma: FR }, d: { en: 'libre', a: [0.36, -0.10, 0.20], dedos: [0.8, 0, 0.5], palma: AB }, corre: [0.04, 0] },
  rema:          { tipo: 'juego', d: { en: 'libre', a: [0.02, -0.18, 0.36], dedos: DEN, palma: AB, onda: [[1, 0.12, 0.5], [2, 0.12, 0.5, 1.57]] }, i: { en: 'libre', a: [0.02, -0.18, 0.36], dedos: DEN, palma: AB, onda: [[1, 0.12, 0.5, 3.14], [2, 0.12, 0.5, 4.71]] }, troncoOnda: [[0, 0.22, 0.5]] },
};

// ── Se deja listo una sola vez: todo queda en listas de números, para que al moverse no se cree nada ──────────────────────────────────
const V = a => new THREE.Vector3(...a), PI2 = Math.PI * 2;
function brazo(b, clave) {
  if (!b) return null;
  const pasos = b.pasos ? b.pasos.map(([t, en, x, y, z]) => ({ t, en, a: V([x, y, z]) })) : [{ t: 0, en: b.en, a: V(b.a) }];
  return { clave, pasos, codo: V(b.codo || [0.6, -0.8, -0.3]).normalize(), dedos: typeof b.dedos === 'string' ? b.dedos : b.dedos ? V(b.dedos).normalize() : null, palma: V(b.palma || DEN).normalize(), onda: b.onda || null, gira: b.gira || null };
}
for (const [nombre, g] of Object.entries(GESTOS)) {
  g.nombre = nombre; g.d = brazo(g.d || g.ambas, 'd'); g.i = brazo(g.i || g.ambas, 'i');
  if (g.piesD) g.piesD = V(g.piesD); if (g.piesI) g.piesI = V(g.piesI); if (g.rodilla) g.rodilla = V(g.rodilla).normalize();
  g.piernas = !!(g.piesD || g.piesI || g.baja || g.corre || g.cadera || g.caderaOnda || g.mece || g.paso || g.salta);
  if (g.objeto?.a) g.objeto.a = V(g.objeto.a); if (g.objeto?.giro) g.objeto.giro = new THREE.Quaternion().setFromEuler(new THREE.Euler(...g.objeto.giro, 'YXZ'));
}

// ── El estado de cada persona ─────────────────────────────────────────────────────────────────────────────────────────────────────────
const capaNueva = () => ({ g: null, t: 0, w: 0, dura: Infinity, sigue: null, dSigue: Infinity, otro: null, oSigue: null, fase: 0, espejo: false });
/** Prepara a una persona para gesticular. Se llama con el cuerpo parado en su clip «quieto». */
export function dotaGestos(o) {
  o.g = { postura: capaNueva(), gesto: capaNueva(), punto: new THREE.Vector3(), señala: false, objeto: null, mano: null, manoD: ejesMano(o, 'd'), manoI: ejesMano(o, 'i') };
}
const ejes = new Map();
/** Hacia dónde salen los dedos y la palma de cada mano, en su propio marco (se mide una vez por cuerpo: de pie, la palma mira al muslo). */
function ejesMano(o, lado) {
  const k = o.archivo + lado; if (ejes.has(k)) return ejes.get(k);
  const h = o.huesos, m = h['mano_' + lado], q = new THREE.Quaternion(), dedos = new THREE.Vector3(), palma = new THREE.Vector3(lado === 'd' ? 1 : -1, 0, 0), a = new THREE.Vector3();
  m.updateWorldMatrix(true, false); o.obj.updateWorldMatrix(true, false);
  dedos.setFromMatrixPosition(m.matrixWorld).sub(a.setFromMatrixPosition(h['antebrazo_' + lado].matrixWorld)).normalize();
  palma.applyQuaternion(o.obj.getWorldQuaternion(q)); palma.addScaledVector(dedos, -palma.dot(dedos)).normalize();
  m.getWorldQuaternion(q).invert(); dedos.applyQuaternion(q); palma.applyQuaternion(q);
  const v = { dedos, base: marco(new THREE.Quaternion(), dedos, palma).invert() }; ejes.set(k, v); return v;
}
const _mx = new THREE.Matrix4(), _x = new THREE.Vector3(), _z = new THREE.Vector3(), _yy = new THREE.Vector3();
/** La orientación cuyo eje Y son los dedos y cuyo eje Z es la palma. */
function marco(q, dedos, palma) {
  _yy.copy(dedos).normalize(); _z.copy(palma).addScaledVector(_yy, -palma.dot(_yy)); if (_z.lengthSq() < 1e-4) _z.set(_yy.y, _yy.z, _yy.x).addScaledVector(_yy, -(_yy.y * _yy.x + _yy.z * _yy.y + _yy.x * _yy.z)); _z.normalize();
  _x.crossVectors(_yy, _z); return q.setFromRotationMatrix(_mx.makeBasis(_x, _yy, _z));
}

/**
 * Pide un gesto. `op`: { dura, con: otra persona, punto: hacia dónde señala, espejo: con la otra mano }.
 * Si el gesto no tiene `dura`, se queda de postura; `suelta(o)` la quita. Devuelve false si esa persona todavía no tiene cuerpo.
 */
export function haz(o, nombre, op) {
  const g = GESTOS[nombre]; if (!o.g || !g) return false;
  const c = g.dura || op?.dura ? o.g.gesto : o.g.postura, dura = op?.dura ?? g.dura ?? Infinity;
  if (op?.punto) o.g.punto.copy(op.punto);
  const espejo = op?.espejo ?? (o.car?.zurdo && !g.objeto ? true : false), otro = op?.con || null;
  if (c.g === g && c === o.g.postura) { c.otro = otro; c.espejo = espejo; return true; }
  if (c.w < 0.03 || !c.g) { c.g = g; c.t = 0; c.dura = dura; c.otro = otro; c.espejo = espejo; c.sigue = null; }
  else { c.sigue = g; c.dSigue = dura; c.oSigue = otro; c.eSigue = espejo; }
  c.suelta = false; return true;
}
/** Deja lo que estaba haciendo (la postura; con `todo`, también el gesto). */
export function suelta(o, todo = false) { if (!o.g) return; o.g.postura.suelta = true; o.g.postura.sigue = null; if (todo) { o.g.gesto.suelta = true; o.g.gesto.sigue = null; } }
export const haciendo = o => (o.g?.gesto.g && !o.g.gesto.suelta ? o.g.gesto.g.nombre : null);
export const postura = o => (o.g?.postura.g && !o.g.postura.suelta ? (o.g.postura.sigue || o.g.postura.g).nombre : null);

const _q = new THREE.Quaternion(), _qi = new THREE.Quaternion(), _qm = new THREE.Quaternion(), _meta = new THREE.Vector3(), _m2 = new THREE.Vector3(), _polo = new THREE.Vector3(), _de = new THREE.Vector3(), _pa = new THREE.Vector3();
const _ex = new THREE.Vector3(), _ey = new THREE.Vector3(), _ez = new THREE.Vector3(), _pd = new THREE.Vector3(), _pi = new THREE.Vector3(), _qd = new THREE.Quaternion(), _qii = new THREE.Quaternion(), _w = new THREE.Vector3(), _w2 = new THREE.Vector3();
const enMundo = (b, v) => { b.updateWorldMatrix(true, false); return v.setFromMatrixPosition(b.matrixWorld); };
const suave = x => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
let amplio = 1;      // qué tan grandes son los gestos de quien se está moviendo (caracter.js)
const ondea = (l, eje, t) => { let s = 0; if (l) for (let i = 0; i < l.length; i++) if (l[i][0] === eje) s += l[i][1] * Math.sin(t * l[i][2] * PI2 + (l[i][3] || 0)); return s * amplio; };

/** El punto del cuerpo (o de la otra persona) desde donde se mide. `s`: 1 mano derecha, −1 izquierda. */
function ancla(o, c, en, s, v) {
  const h = o.huesos, L = s > 0 ? 'd' : 'i', e = o.obj.scale.y;
  switch (en) {
    case 'libre': return enMundo(h['brazo_' + L], v);
    case 'boca': return enMundo(h.cabeza, v).addScaledVector(_ey, 0.045 * e).addScaledVector(_ez, 0.105 * e);
    case 'barba': return enMundo(h.cabeza, v).addScaledVector(_ey, 0.005 * e).addScaledVector(_ez, 0.10 * e);
    case 'ojos': return enMundo(h.cabeza, v).addScaledVector(_ey, 0.115 * e).addScaledVector(_ez, 0.10 * e);
    case 'oreja': return enMundo(h.cabeza, v).addScaledVector(_ey, 0.09 * e).addScaledVector(_ex, 0.075 * s * e);
    case 'coronilla': return enMundo(h.cabeza, v).addScaledVector(_ey, 0.21 * e);
    case 'pecho': return enMundo(h.columna2, v).addScaledVector(_ey, 0.05 * e).addScaledVector(_ez, 0.13 * e);
    case 'ombligo': return enMundo(h.columna, v).addScaledVector(_ey, 0.02 * e).addScaledVector(_ez, 0.13 * e);
    case 'cadera': return enMundo(h.pelvis, v).addScaledVector(_ex, 0.15 * s * e);
    case 'muslo': enMundo(h['muslo_' + L], v); return v.lerp(enMundo(h['pierna_' + L], _w), 0.62).addScaledVector(_ey, 0.075 * e);
    case 'rodilla': return enMundo(h['pierna_' + L], v).addScaledVector(_ey, 0.055 * e);
    case 'pie': return enMundo(h['pie_' + L], v);
    case 'piso': return v.copy(o.obj.position).addScaledVector(_ex, 0.10 * s);
    case 'mesa': return enMundo(h.pelvis, v).addScaledVector(_ey, 0.20 * e).addScaledVector(_ex, 0.14 * s * e);      // la cubierta de una mesa, vista desde quien está sentado
    case 'hacia': { enMundo(h['brazo_' + L], v); return v; }
    case 'su_mano': if (c.otro?.obj) return enMundo(c.otro.huesos['mano_' + L], v); break;
    case 'su_hombro': if (c.otro?.obj) { enMundo(c.otro.huesos.brazo_d, v); enMundo(c.otro.huesos.brazo_i, _w); const p = enMundo(h.columna2, _w2), frente = Math.abs(_ez.dot(_w3.subVectors(c.otro.obj.position, o.obj.position).normalize())) > 0.7;      // de lado, el hombro lejano (abrazar); de frente, el que queda más a la mano
      const lejos = v.distanceToSquared(p) > _w.distanceToSquared(p); if (frente ? _w3.subVectors(v, p).dot(_ex) * s < _w3.subVectors(_w, p).dot(_ex) * s : !lejos) v.copy(_w); return v; } break;
    case 'su_espalda': if (c.otro?.obj) return enMundo(c.otro.huesos.columna2, v).addScaledVector(_ez, 0.12 * e); break;
    case 'su_cintura': if (c.otro?.obj) return enMundo(c.otro.huesos.columna, v).addScaledVector(_ez, 0.06 * e).addScaledVector(_ex, 0.12 * s * e); break;
    case 'entre': if (c.otro?.obj) return v.copy(o.obj.position).add(c.otro.obj.position).multiplyScalar(0.5).addScaledVector(_ey, enMundo(h.pelvis, _w).y - o.obj.position.y); break;
  }
  return enMundo(h['brazo_' + L], v).addScaledVector(_ey, -0.25 * e).addScaledVector(_ez, 0.30 * e);      // no hay con quién: la mano queda al frente
}
const _w3 = new THREE.Vector3();
/** Metros vistos desde la persona → mundo. */
const suma = (v, a, s, e) => v.addScaledVector(_ex, a.x * s * e).addScaledVector(_ey, a.y * e).addScaledVector(_ez, a.z * e);
const rumbo = (v, a, s) => v.set(0, 0, 0).addScaledVector(_ex, a.x * s).addScaledVector(_ey, a.y).addScaledVector(_ez, a.z);

/** Con el brazo hacia o.g.punto, hasta donde alcance. */
const alPunto = (o, brazo, largo, v) => { enMundo(brazo, v); const d = _w2.subVectors(o.g.punto, v).length(); return v.addScaledVector(_w2, Math.min(largo, d) / Math.max(d, 1e-3)); };
let enBoca = 0;      // qué tanto está la mano en la boca (para inclinar la copa)
function mueveBrazo(o, c, b, s, w) {
  const L = s > 0 ? 'd' : 'i', h = o.huesos, e = o.obj.scale.y, P = b.pasos, t = c.t; let i = 0;
  while (i < P.length - 1 && t >= P[i + 1].t) i++;
  const p = P[i], n = P[i + 1];
  suma(ancla(o, c, p.en, s, _meta), p.a, s, e); let boca = p.en === 'boca' ? 1 : 0;
  if (p.en === 'hacia') { _meta.copy(enMundo(h['brazo_' + L], _w2)); _w3.subVectors(o.g.punto, _meta).normalize(); if (_w3.dot(_ez) < 0.05) _w3.addScaledVector(_ez, 0.6).normalize(); _meta.addScaledVector(_w3, Math.min(p.a.z * e, _w2.distanceTo(o.g.punto))); }
  if (n) { const k = suave((t - p.t) / (n.t - p.t)); if (n.en === 'hacia') alPunto(o, h['brazo_' + L], n.a.z * e, _m2); else suma(ancla(o, c, n.en, s, _m2), n.a, s, e); _meta.lerp(_m2, k); boca += ((n.en === 'boca' ? 1 : 0) - boca) * k; }
  if (b.onda) _meta.addScaledVector(_ex, ondea(b.onda, 0, t) * s).addScaledVector(_ey, ondea(b.onda, 1, t)).addScaledVector(_ez, ondea(b.onda, 2, t));
  if (b.dedos) {                                                                 // lo que llega a su lugar es el centro de la mano, no la muñeca
    if (b.dedos === 'hacia') _de.copy(_w3); else if (b.dedos === 'su') { if (c.otro?.obj) _de.subVectors(c.otro.obj.position, o.obj.position).setY(0).normalize(); else _de.copy(_ez); } else rumbo(_de, b.dedos, s).normalize();
    _meta.addScaledVector(_de, -0.085 * e);
  }
  alcanza(h['brazo_' + L], h['antebrazo_' + L], h['mano_' + L], _meta, rumbo(_polo, b.codo, s), w);
  if (b.dedos) {
    marco(_qm, _de, rumbo(_pa, b.palma, s)); if (b.gira) _qm.multiply(_q.setFromAxisAngle(_yFijo, b.gira[0] * Math.sin(t * b.gira[1] * PI2)));
    orienta(h['mano_' + L], _qm.multiply((s > 0 ? o.g.manoD : o.g.manoI).base), w);
  }
  if (boca > enBoca) enBoca = boca;
}
const _yFijo = new THREE.Vector3(0, 1, 0);
const LADOS = [['d', 1], ['i', -1]];

/** Cadera, rodillas y pies: la cadera se mueve y los pies se quedan donde pisan. */
function muevePiernas(o, c, w) {
  const g = c.g, h = o.huesos, t = c.t, e = o.obj.scale.y, piso = o.obj.position.y;
  enMundo(h.pie_d, _pd); enMundo(h.pie_i, _pi); h.pie_d.getWorldQuaternion(_qd); h.pie_i.getWorldQuaternion(_qii);
  const suela = Math.min(_pd.y, _pi.y) - piso, alto = enMundo(h.pelvis, _w).y - piso;
  let baja = g.baja === 'suelo' ? alto - 0.13 * e : (g.baja || 0) * e, sube = 0;
  if (g.salta) { const u = t / Math.min(c.dura, 0.95), brinco = u < 1 ? Math.max(0, Math.sin((u - 0.18) / 0.62 * Math.PI)) : 0; sube = u > 0.18 && u < 0.8 ? brinco * g.salta : 0; baja += u < 0.18 || (u > 0.8 && u < 1) ? 0.10 : 0; }
  const lx = (g.corre ? g.corre[0] : 0) + ondea(g.mece, 0, t), lz = (g.corre ? g.corre[1] : 0) + ondea(g.mece, 2, t), ly = ondea(g.mece, 1, t) - baja / e + sube;
  // la pelvis cuelga del cuerpo, que no está girado respecto a sí mismo: aquí sus ejes son los de la persona
  h.pelvis.position.x -= lx * w; h.pelvis.position.y += ly * w; h.pelvis.position.z += lz * w;
  const cg = (g.cadera ? g.cadera[0] : 0) + ondea(g.caderaOnda, 0, t), cl = (g.cadera ? g.cadera[2] : 0) + ondea(g.caderaOnda, 2, t);
  giraHueso(h.pelvis, _ey, cg * w); giraHueso(h.pelvis, _ez, cl * w);
  for (const [L, s] of LADOS) {
    const p = s > 0 ? g.piesD : g.piesI, m = s > 0 ? _pd : _pi, q = s > 0 ? _qd : _qii;
    if (p) { _m2.copy(o.obj.position).addScaledVector(_ex, (0.09 + p.x) * s * e).addScaledVector(_ey, suela + p.y * e).addScaledVector(_ez, p.z * e); m.lerp(_m2, w); }
    if (g.paso) { const f = Math.sin(t * g.paso[1] * PI2 / 1 + (s > 0 ? 0 : Math.PI)); m.addScaledVector(_ey, Math.max(0, f) * g.paso[0] * w).addScaledVector(_ez, (g.paso[2] || 0) * Math.sin(t * g.paso[1] * Math.PI + (s > 0 ? 0 : Math.PI)) * w); }
    if (sube) m.y += sube * w;
    alcanza(h['muslo_' + L], h['pierna_' + L], h['pie_' + L], m, rumbo(_polo, g.rodilla || _rod, s), 1);
    h['pie_' + L].updateWorldMatrix(true, false); orienta(h['pie_' + L], q, g.baja === 'suelo' ? 1 - w : 1);
  }
}
const _rod = new THREE.Vector3(0.12, 0.05, 1).normalize();

/** Avanza una capa: entra suave, dura lo que dura y sale suave. */
function avanza(c, dt) {
  if (!c.g) return 0;
  c.t += dt;
  const sale = c.sigue || c.suelta || c.t > c.dura;
  c.w += ((sale ? 0 : 1) - c.w) * Math.min(1, dt * (c.g.tipo === 'juego' ? 14 : sale ? 7 : 6)); if (c.w > 0.985 && !sale) c.w = 1;
  if (sale && c.w < 0.03) { if (c.sigue) { c.g = c.sigue; c.dura = c.dSigue; c.otro = c.oSigue; c.espejo = c.eSigue; c.sigue = null; c.t = 0; } else { c.g = null; c.otro = null; c.suelta = false; } c.w = 0; }
  return c.w;
}
/** Cada quien gesticula a su paso; en el juego, el yoga y el baile, todos al mismo tiempo. */
const prisa = (o, g) => (!o.car || !g || g.tipo === 'juego' || g.tipo === 'yoga' || g.tipo === 'baile' ? 1 : o.car.prisa);
/** Aplica lo que la persona trae entre manos, encima de su pose. Se llama una vez por cuadro, ya puesta la pose del modo. */
export function aplicaGestos(o, dt) {
  const G = o.g; if (!G) return;
  const wp = avanza(G.postura, dt * prisa(o, G.postura.g)), wg = avanza(G.gesto, dt * prisa(o, G.gesto.g)); G.objeto = null; enBoca = 0;
  if (!wp && !wg) return;
  o.obj.updateWorldMatrix(true, false); o.obj.getWorldQuaternion(_qi);
  _ex.set(-1, 0, 0).applyQuaternion(_qi); _ey.set(0, 1, 0).applyQuaternion(_qi); _ez.set(0, 0, 1).applyQuaternion(_qi);
  capa(o, G.postura, wp); capa(o, G.gesto, wg);
  G.enBoca = enBoca;
}
function capa(o, c, w) {
  const g = c.g; if (!g || w < 0.01) return;
  amplio = !o.car || g.tipo === 'juego' || g.tipo === 'yoga' ? 1 : o.car.amplio;
  const h = o.huesos, t = c.t, s = c.espejo || (g.lado === 'suyo' && c.otro?.obj && _w.subVectors(c.otro.obj.position, o.obj.position).dot(_ex) < 0) ? -1 : 1;
  if (g.piernas && (o.modo !== 'sentado' || o.alza > 0.95) && o.modo !== 'recostado' && !(o.accAnda && o.parado < 0.6 && !o.fijoPies)) muevePiernas(o, c, w);
  if (g.tronco || g.troncoOnda) {
    const T = g.tronco, gi = (T ? T[0] * s : 0) + ondea(g.troncoOnda, 0, t), inc = (T ? T[1] : 0) + ondea(g.troncoOnda, 1, t), la = (T ? T[2] * s : 0) + ondea(g.troncoOnda, 2, t);
    for (const n of TRONCO) { giraHueso(h[n], _ex, -inc * w / 3); giraHueso(h[n], _ez, la * w / 3); giraHueso(h[n], _ey, gi * w / 3); }
  }
  if (g.cabeza || g.cabezaOnda) {
    const C = g.cabeza, gi = (C ? C[0] * s : 0) + ondea(g.cabezaOnda, 0, t), inc = (C ? C[1] : 0) + ondea(g.cabezaOnda, 1, t), la = (C ? C[2] * s : 0) + ondea(g.cabezaOnda, 2, t);
    giraHueso(h.cuello, _ex, -inc * w * 0.45); giraHueso(h.cabeza, _ex, -inc * w * 0.55); giraHueso(h.cuello, _ez, la * w * 0.5); giraHueso(h.cabeza, _ez, la * w * 0.5); giraHueso(h.cuello, _ey, gi * w * 0.4); giraHueso(h.cabeza, _ey, gi * w * 0.6);
  }
  const a = s > 0 ? g.d : g.i, b = s > 0 ? g.i : g.d;
  if (a) mueveBrazo(o, c, a, 1, w); if (b) mueveBrazo(o, c, b, -1, w);
  if (g.objeto && w > 0.35 && !(g.objeto.hasta && t > g.objeto.hasta)) { o.g.objeto = g.objeto; o.g.mano = g.objeto.mano ? ((g.objeto.mano === 'd') === (s > 0) ? 'd' : 'i') : null; }
  if (g.cara && !c.cara && o.completo) { c.cara = true; cara(o.obj, g.cara); }
  if (c.cara && (c.sigue || c.suelta || t > c.dura) && w < 0.6) { c.cara = false; cara(o.obj, CARA_NORMAL); }
}
const TRONCO = ['columna', 'columna1', 'columna2'], CARA_NORMAL = { sonrisa: null, cejas: null, boca: null, parpadeo: null, habla: false };
