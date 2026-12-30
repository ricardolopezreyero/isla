// RLR · Isla La Encantada — Ricardo López Reyero
// Tabla de usos: qué se le puede hacer a cada cosa de la isla. UN RENGLÓN = UN USO; todo lo demás (encontrarla cerca, el aviso, la
// animación, el sonido, acordarse de cómo la dejaste) ya lo hace capa_usos.js. Para agregar un uso, copia el renglón que más se parezca.
//
//   id       nombre del uso (único)
//   objeto   ids del catálogo que responden (/catalogo): se buscan solos en todos los conjuntos donde aparezcan
//   conjunto ids de conjuntos, cuando lo que se usa es del mueble y no de un objeto suelto (un cajón, una puerta)
//   var      sólo esas variantes del conjunto («AC»)
//   juntas   true = todas las que haya en la misma mesa se usan de una vez (las velas de un centro)
//   hace     quién lo mueve: una de las OBRAS de usos_obras.js, que explica lo que acepta cada una
//   texto    lo que dice el aviso: [en reposo, ya usado]. Corto, en segunda persona y diciendo qué va a pasar
//   suena    [al usarlo, al deshacerlo]: sonidos de sonido/toques.js     bucle: sonido que se queda mientras esté en uso (TIPOS de capa_sonido.js)
//   en       punto que se mira y donde aparece el puntito dorado: [x derecha, y frente, z arriba] en metros, en el marco del objeto o conjunto
//            (sin él, el centro del objeto). Puede ser { conjunto: [x, y, z] } si cambia de uno a otro
//   radio    a cuántos metros se ofrece (1.7 si no se dice)        dura   segundos de la animación
//   (luz) alcance  metros que obedecen al apagador    alumbra  fuerza de la luz que da al cuarto    viva  cuánto más brilla recién prendida (una vela: 1.8)
//           siempre  no depende de la hora: ya está prendida al llegar; con `apagada`, está esperando a que alguien la prenda
//
// Medidas de los muebles: las mismas de herramientas/objetos/conjuntos/usos.py, que es donde se modela lo que llevan adentro.
const VELAS = ['vela_aromatica', 'vela_fanal', 'vela_votiva', 'vaso_vela_barro', 'candelabro', 'villa_vela_tres_mechas', 'villa_velas_pilar', 'villa_candelabro_triple'];

export const USOS = [
  // ── Luz y fuego ──
  { id: 'lampara_buro', conjunto: ['buro_izq', 'buro_der'], hace: 'luz', texto: ['Prender la lámpara', 'Apagar la lámpara'], suena: ['clic', 'clic'], en: { buro_izq: [-0.085, -0.075, 0.32], buro_der: [0.085, -0.075, 0.32] }, alcance: 0.92, alumbra: 0.085 },
  { id: 'lampara_escritorio', objeto: ['lampara_escritorio', 'villa_lampara_banquero'], hace: 'luz', texto: ['Prender la lámpara de lectura', 'Apagar la lámpara de lectura'], suena: ['clic', 'clic'], alcance: 0.34, siempre: true, apagada: true, alumbra: 0.035 },
  { id: 'velas', objeto: VELAS, juntas: true, hace: 'luz', texto: ['Prender las velas', 'Apagar las velas'], suena: ['cerillo', 'soplido'], alcance: 0.2, humo: true, alumbra: 0.014, viva: 1.8, radio: 1.5 },
  { id: 'linterna', objeto: ['linterna_teca', 'villa_farol_mimbre'], hace: 'luz', texto: ['Prender el farol', 'Apagar el farol'], suena: ['cerillo', 'soplido'], alcance: 0.3, humo: true, alumbra: 0.02, viva: 1.8 },
  { id: 'antorcha', objeto: ['villa_antorcha'], hace: 'luz', texto: ['Prender la antorcha', 'Apagar la antorcha'], suena: ['fogon', 'soplido'], en: [0, 0, 1.62], alcance: 0.5, humo: true, chispas: true, alumbra: 0.25, dura: 1.1 },
  { id: 'fogata', ancla: 'fuego', hace: 'luz', texto: ['Encender el fuego', 'Apagar el fuego'], suena: ['fogon', 'soplido'], alcance: 1.3, siempre: true, humo: true, chispas: true, radio: 2.6, dura: 1.4 },
  { id: 'asador', conjunto: ['villa_parrilla'], hace: 'luz', texto: ['Prender el asador', 'Apagar el asador'], suena: ['fogon', 'soplido'], bucle: { tipo: 'fuego', vol: 0.5, radio: 12 }, en: [0, 0, 0.06], alcance: 0.7, humo: true, chispas: true, alumbra: 0.12, dura: 1.6 },
  { id: 'incienso', objeto: ['resort_incienso'], hace: 'humea', texto: ['Prender el incienso', 'Apagar el incienso'], suena: ['cerillo', 'soplido'], en: [0, 0.09, 0.085], sale: 'humo', cada: 0.03 },
  { id: 'tele', conjunto: ['consola_tele'], hace: 'luz', texto: ['Prender la tele', 'Apagar la tele'], suena: ['tele_clic', 'tele_clic'], bucle: { tipo: 'tele', vol: 0.7, radio: 9 }, en: [0, -0.16, 0.86], alcance: 0.8, siempre: true, radio: 3.2, alumbra: 0.05 },
  { id: 'ventilador', ancla: 'ventilador', hace: 'aspas', texto: ['Prender el ventilador', 'Apagar el ventilador'], suena: ['aspas', 'aspas'], radio: 1.9 },

  // ── Lo que se abre ──  (caja = lo que se borra del mueble pintado: el frente y su jaladera)
  { id: 'cajon_buro', conjunto: ['buro_izq', 'buro_der'], hace: 'abre', texto: ['Abrir el cajón', 'Cerrar el cajón'], suena: ['cajon_abre', 'cajon_cierra'], en: [0, 0.24, -0.10], caja: [-0.2598, 0.205, -0.1755, 0.2598, 0.27, -0.0325], piezas: [{ que: 'uso_buro_hueco' }, { que: 'uso_buro_cajon', sale: 0.27 }] },
  { id: 'cajon_juegos', conjunto: ['consola_tele'], salvo: ['suite', 'horizonte'], hace: 'abre', texto: ['Ver los juegos de mesa', 'Guardar los juegos'], suena: ['cajon_abre', 'cajon_cierra'], en: [0, 0.2, -0.22], caja: [-0.328, 0.165, -0.409, 0.328, 0.225, -0.035], piezas: [{ que: 'uso_consola_hueco' }, { que: 'uso_consola_cajon', sale: 0.25 }] },
  { id: 'cajon_closet', conjunto: ['closet_vestido'], salvo: ['suite'], hace: 'abre', texto: ['Abrir el cajón del clóset', 'Cerrar el cajón del clóset'], suena: ['cajon_abre', 'cajon_cierra'], en: [0, 0.26, -0.11], caja: [-0.5385, 0.235, -0.2245, 0.5385, 0.29, -0.0085], piezas: [{ que: 'uso_closet_hueco' }, { que: 'uso_closet_cajon', sale: 0.30 }], dura: 0.9 },
  { id: 'minibar', conjunto: ['minibar_cafe'], salvo: ['suite'], hace: 'abre', texto: ['Abrir el minibar', 'Cerrar el minibar'], suena: ['puerta_abre', 'puerta_cierra'], en: [-0.19, 0.24, -0.36], caja: [-0.4015, 0.212, -0.8345, 0.0215, 0.275, -0.0455], piezas: [{ que: 'uso_minibar_hueco' }, { que: 'uso_minibar_puerta', gira: 104, eje: [-0.402, 0.234] }], dura: 0.9 },
  { id: 'refrigerador', conjunto: ['villa_cocina_prep'], hace: 'abre', texto: ['Abrir el refrigerador', 'Cerrar el refrigerador'], suena: ['puerta_abre', 'puerta_cierra'], en: [-1.59, 0.66, 0.9], radio: 1.9, caja: [-2.046, 0.585, 0.002, -1.134, 0.70, 1.676], piezas: [{ que: 'uso_refri_hueco' }, { que: 'uso_refri_izq', gira: 98, eje: [-2.046, 0.650] }, { que: 'uso_refri_der', gira: -98, eje: [-1.134, 0.650], tarda: 0.12 }], dura: 1.1 },
  { id: 'caja_fuerte', objeto: ['caja_fuerte'], hace: 'abre', texto: ['Abrir la caja fuerte', 'Cerrar la caja fuerte'], suena: ['caja_teclas', 'caja_cierra'], en: [0, 0.19, 0.12], quita: [-0.215, 0.150, 0.004, 0.215, 0.23, 0.232], espera: 0.95, piezas: [{ que: 'uso_caja_hueco' }, { que: 'uso_caja_puerta', gira: 105, eje: [-0.196, 0.184] }], dura: 0.8 },
  { id: 'cortinas', ancla: 'ventanal', hace: 'corre', texto: ['Cerrar las cortinas', 'Abrir las cortinas'], suena: ['cortina', 'cortina'], radio: 2.0, dura: 1.5 },

  // ── Servirse algo ──  (sirve = variante de uso_trago; donde = en qué punto aparece, en el marco del objeto)
  { id: 'cafe', objeto: ['cafetera_capsulas', 'villa_cafetera_casa'], hace: 'sirve', texto: ['Hacerte un café', 'Tomarte el café'], suena: ['cafetera'], sirve: { cafetera_capsulas: 'G', villa_cafetera_casa: 'A' }, donde: { cafetera_capsulas: [0, 0.092, 0.0195], villa_cafetera_casa: [0, 0.075, 0.077] }, chorro: 0.09, vapor: true, dura: 2.2 },
  { id: 'whisky', objeto: ['villa_licorera'], juntas: true, hace: 'sirve', texto: ['Servirte un trago', 'Tomarte el trago'], suena: ['hielos'], sirve: 'B', donde: [0.11, 0.13, 0], chorro: 0.16, dura: 1.3 },
  { id: 'champana', objeto: ['villa_champana_hielera'], hace: 'sirve', texto: ['Servirte champaña', 'Brindar'], suena: ['corcho'], sirve: 'D', donde: [-0.18, 0.05, 0], chorro: 0.2, dura: 1.8 },
  { id: 'limonada', objeto: ['villa_jarra_limonada'], hace: 'sirve', texto: ['Servirte limonada', 'Tomarte la limonada'], suena: ['servir'], sirve: 'E', donde: [0.02, 0.17, 0], chorro: 0.2, dura: 1.5 },
  { id: 'agua_fresca', objeto: ['resort_dispensador'], hace: 'sirve', texto: ['Servirte agua fresca', 'Tomarte el agua'], suena: ['llave_agua'], sirve: 'F', donde: [0, 0.205, 0], chorro: 0.14, dura: 1.4 },
  { id: 'coco', objeto: ['coco_frio'], hace: 'toma', texto: ['Tomar agua de coco', 'Pedir otro coco'], suena: ['sorbo', 'copa_mesa'], popote: true },
  { id: 'trago', objeto: ['margarita', 'martini', 'mojito', 'old_fashioned', 'paloma', 'negroni', 'mezcal_servido', 'cerveza_servida', 'copa_tinto_servida', 'copa_blanco_servida', 'copa_rosado_servida', 'copa_espumoso_servida', 'limonada', 'agua_jamaica', 'carajillo'], hace: 'toma', texto: ['Tomarle un sorbo', 'Pedir otro'], suena: ['sorbo', 'copa_mesa'], radio: 1.35, uno: true },
  { id: 'cafe_mesa', objeto: ['cafe_servido', 'espresso_servido'], hace: 'toma', texto: ['Tomarle al café', 'Pedir otro café'], suena: ['sorbo', 'servir'], radio: 1.35, uno: true },
  { id: 'tetera', objeto: ['villa_tetera_estufa'], hace: 'humea', texto: ['Poner a hervir el agua', 'Apagar la hornilla'], suena: ['fogon', 'clic'], bucle: { tipo: 'hervor', vol: 0.8, radio: 7 }, en: [0.14, 0, 0.16], sale: 'vapor', cada: 0.045 },
  { id: 'dispensa_te', objeto: ['tetera'], hace: 'sirve', texto: ['Servirte un té', 'Tomarte el té'], suena: ['servir'], sirve: 'A', donde: [0.198, 0.058, 0], chorro: 0.12, vapor: true, dura: 1.5 },

  // ── Música ──
  { id: 'tocadiscos', objeto: ['villa_tocadiscos'], hace: 'disco', texto: ['Poner un disco', 'Quitar el disco'], suena: ['aguja', 'clic'], bucle: { tipo: 'disco', vol: 0.9, radio: 22 }, en: [0, 0, 0.13], dura: 1.1 },
  { id: 'bocina', objeto: ['villa_bocina_portatil', 'villa_bocina_torre', 'bocina_tela'], hace: 'late', texto: ['Poner música', 'Apagar la música'], suena: ['encendido', 'apagado'], bucle: { tipo: 'bocina', vol: 0.9, radio: 22 } },
  { id: 'piano', conjunto: ['villa_partitura'], hace: 'melodia', texto: ['Tocar el piano', 'Tocar otra cosa'], en: [0, 0.4, -0.27], radio: 1.9 },
  { id: 'cuenco', objeto: ['resort_cuenco_tibetano'], hace: 'golpea', texto: ['Tocar el cuenco'], suena: ['cuenco'], mats: ['madera_obj'], en: [0, 0, 0.09] },
  { id: 'campanilla', objeto: ['villa_campanilla'], hace: 'sacude', texto: ['Tocar la campanilla'], suena: ['campanilla'], dice: ['«Enseguida voy», contestan.', '«¿Le preparo algo de tomar?», preguntan.', '«¡Voy para allá!», se oye al fondo.'] },
  { id: 'timbre', objeto: ['timbre'], hace: 'aprieta', texto: ['Tocar el timbre'], suena: ['timbre'], dice: ['«¡Oído!», contestan en la cocina.', '«¡Sale!», gritan desde la plancha.', '«¡Marchando!», contesta el chef.'] },

  // ── Curiosear ──
  { id: 'libro', objeto: ['villa_libro_abierto'], hace: 'hojea', texto: ['Hojear el libro', 'Pasar la hoja'], suena: ['pagina'], dura: 0.75 },
  { id: 'globo', objeto: ['villa_globo_terraqueo'], hace: 'gira', mats: ['impreso_villa'], texto: ['Girar el globo'], suena: ['globo'] },
  { id: 'reloj_arena', objeto: ['villa_reloj_arena'], hace: 'voltea', texto: ['Voltear el reloj de arena'], suena: ['arena'], dura: 0.8 },
  { id: 'telescopio', objeto: ['villa_telescopio'], hace: 'mira', texto: ['Mirar por el telescopio', 'Dejar de mirar'], suena: ['lente', 'lente'], en: [0, -0.35, 1.3], radio: 1.6 },
  { id: 'timon', objeto: ['resort_timon'], hace: 'gira', eje: 'frente', en: [0, 0.06, 0], texto: ['Girar el timón'], suena: ['timon'], radio: 2.0 },
  { id: 'pelota', objeto: ['villa_pelota_playa'], hace: 'rueda', texto: ['Patear la pelota'], suena: ['pelota'], radio: 1.5 },
  { id: 'telefono', objeto: ['telefono_cuarto', 'villa_telefono_mesa'], hace: 'contesta', texto: ['Llamar a recepción'], suena: ['telefono'], auricular: { telefono_cuarto: [-0.115, -0.09, 0.052, 0.115, -0.018, 0.12], villa_telefono_mesa: [-0.13, -0.012, 0.088, 0.13, 0.055, 0.14] }, dice: ['Recepción: «Con gusto, le subimos más toallas».', 'Recepción: «El atardecer de hoy se ve mejor desde la azotea».', 'Recepción: «Le aparto mesa para la cena».', 'Recepción: «Mañana sale el snorkel a las ocho, ¿lo anoto?».', 'Recepción: «Que descanse. Aquí estamos toda la noche».'] },
  { id: 'secadora', objeto: ['secadora_pelo'], hace: 'humea', texto: ['Prender la secadora', 'Apagar la secadora'], suena: ['clic', 'clic'], bucle: { tipo: 'secadora', vol: 0.9, radio: 8 }, sale: 'aire', cada: 0.022, en: [0, 0.18, 0.14] },
  { id: 'planta', objeto: ['villa_planta_ficus', 'villa_planta_monstera', 'villa_planta_palma', 'villa_planta_sansevieria', 'sansevieria', 'palmita_maceta', 'platanillo_maceta', 'orquidea_maceta', 'agave_maceta'], hace: 'riega', texto: ['Regar la planta', null], suena: ['riego'], dura: 2.8 },
  { id: 'jacuzzi', conjunto: ['villa_jacuzzi'], hace: 'burbujea', texto: ['Prender el burbujeo', 'Apagar el burbujeo'], suena: ['encendido', 'apagado'], bucle: { tipo: 'jacuzzi', vol: 0.9, radio: 18 }, en: [0, 0, 0.06], radio: 2.4 },

  // ── Servicio: patios y cuartos de máquinas ──  (paso = la hoja cerrada no deja pasar: edificios/capa_servicios.js)
  { id: 'patio_maquinas', objeto: ['maq_puerta_patio'], hace: 'abre', paso: true, texto: ['Asomarte al patio de máquinas', 'Cerrar el patio de máquinas'], suena: ['puerta_abre', 'puerta_cierra'], en: [0.30, 0, 1.04], quita: [-0.52, -0.09, 0, 0.52, 0.09, 2.1], piezas: [{ que: 'uso_marco_patio' }, { que: 'uso_puerta_patio', gira: 98, eje: [-0.448, 0.036] }], radio: 1.9, dura: 1.1 },
  { id: 'cuarto_maquinas', objeto: ['maq_puerta_nave'], hace: 'abre', paso: true, texto: ['Entrar al cuarto de máquinas', 'Cerrar el cuarto de máquinas'], suena: ['puerta_abre', 'puerta_cierra'], en: [0, 0, 1.04], quita: [-1.00, -0.09, 0, 1.00, 0.09, 2.55], piezas: [{ que: 'uso_marco_nave' }, { que: 'uso_puerta_nave_izq', gira: 98, eje: [-0.926, 0.036] }, { que: 'uso_puerta_nave_der', gira: -98, eje: [0.926, 0.036] }], radio: 2.2, dura: 1.3 },
  { id: 'centro_carga', objeto: ['maq_centro_carga'], hace: 'abre', texto: ['Abrir el centro de carga', 'Cerrar el centro de carga'], suena: ['puerta_abre', 'clic'], en: [0.06, 0.07, 0.32], quita: [-0.215, 0.0405, 0.002, 0.215, 0.075, 0.618], piezas: [{ que: 'uso_tablero_hueco' }, { que: 'uso_tablero_puerta', gira: 112, eje: [-0.198, 0.044] }], dura: 0.8 },
  { id: 'manometro', objeto: ['maq_manometro'], hace: 'lee', texto: ['Leer el manómetro'], suena: ['lente'], dice: ['4.1 bar: la aguja está en la zona verde.', '3.8 bar, parejito. Así llega el agua a la regadera.', '4.0 bar. No tiembla: la bomba trabaja descansada.'] },
  { id: 'termometro', objeto: ['maq_termometro'], hace: 'lee', texto: ['Leer el termómetro'], suena: ['lente'], dice: ['7 °C: el agua helada sale en su punto.'] },
  { id: 'medidor', objeto: ['maq_medidor'], hace: 'lee', texto: ['Leer el medidor'], suena: ['lente'], dice: ['Hoy el sol ha puesto más de lo que se ha gastado.', 'Ahorita todo sale de los paneles; las baterías están llenas.'] },
  { id: 'bitacora', objeto: ['maq_bitacora'], hace: 'lee', texto: ['Leer la bitácora'], suena: ['pagina'], dice: ['«Lunes, 7:10. Filtros lavados. Presión 4.0 bar. Sin fugas.»', '«Miércoles. Se engrasaron los baleros. La bomba 2 descansa, trabaja la 1.»', '«Viernes. Prueba de emergencia: 9 segundos en entrar. Todo bien.»', '«Domingo. Se limpiaron los paneles al amanecer, antes de que calentaran.»'] },
  { id: 'planos', objeto: ['maq_planos'], hace: 'lee', texto: ['Ver los planos'], suena: ['pagina'], dice: ['Verde, agua fría; naranja, caliente; azul, helada; rojo, incendio. Las flechas dicen hacia dónde va.', 'Todo sale de aquí y todo regresa: cada tubo trae su letrero.'] },
];

/** Asientos: cómo se le dice a cada uno. Los declaran los edificios y las capas del paisaje; aquí sólo se nombran. */
export const ASIENTOS = {
  silla: { texto: 'Sentarte en la silla' }, sillon: { texto: 'Sentarte en el sillón' }, sofa: { texto: 'Sentarte en el sofá' }, banco: { texto: 'Sentarte en el banco' }, banca: { texto: 'Sentarte en la banca' },
  cojin: { texto: 'Sentarte en el cojín' }, tronco: { texto: 'Sentarte en el tronco' }, cama: { texto: 'Acostarte en la cama', acostado: true }, camastro: { texto: 'Recostarte en el camastro', acostado: true },
  balinesa: { texto: 'Recostarte en la cama balinesa', acostado: true }, hamaca: { texto: 'Mecerte en la hamaca', acostado: true, mece: 1 }, jacuzzi: { texto: 'Meterte al jacuzzi' },
};
