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
  { id: 'lampara_pie', ancla: 'lampara', hace: 'luz', texto: ['Prender la lámpara', 'Apagar la lámpara'], suena: ['clic', 'clic'], alcance: 0.75, alumbra: 0.085 },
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
  // Los cajones, puertas, minibares y refrigeradores van aparte, en CAJONES (al final de este archivo): los abre cajones.js
  { id: 'caja_fuerte', objeto: ['caja_fuerte'], hace: 'abre', texto: ['Abrir la caja fuerte', 'Cerrar la caja fuerte'], suena: ['caja_teclas', 'caja_cierra'], en: [0, 0.19, 0.12], quita: [-0.215, 0.150, 0.004, 0.215, 0.23, 0.232], espera: 0.95, piezas: [{ que: 'uso_caja_hueco' }, { que: 'uso_caja_puerta', gira: 105, eje: [-0.196, 0.184] }], dura: 0.8 },

  // ── Servirse algo ──  (sirve = id de data/bebidas.json; donde = en qué punto queda el vaso, en el marco del objeto. Tomárselo y pedir otro: capa_bebidas.js)
  { id: 'cafe', objeto: ['cafetera_capsulas', 'villa_cafetera_casa'], hace: 'sirve', texto: ['Hacerte un café'], suena: ['cafetera'], sirve: { cafetera_capsulas: 'espresso_servido', villa_cafetera_casa: 'cafe_servido' }, donde: { cafetera_capsulas: [0, 0.092, 0.0195], villa_cafetera_casa: [0, 0.075, 0.077] }, chorro: 0.09, vapor: true, dura: 2.2 },
  { id: 'whisky', objeto: ['villa_licorera'], juntas: true, hace: 'sirve', texto: ['Servirte un trago'], suena: ['hielos'], sirve: 'old_fashioned', donde: [0.11, 0.13, 0], chorro: 0.16, dura: 1.3 },
  { id: 'champana', objeto: ['villa_champana_hielera'], hace: 'sirve', texto: ['Servirte champaña'], suena: ['corcho'], sirve: 'copa_espumoso_servida', donde: [-0.18, 0.05, 0], chorro: 0.2, dura: 1.8 },
  { id: 'limonada', objeto: ['villa_jarra_limonada'], hace: 'sirve', texto: ['Servirte limonada'], suena: ['servir'], sirve: 'limonada', donde: [0.02, 0.17, 0], chorro: 0.2, dura: 1.5 },
  { id: 'agua_fresca', objeto: ['resort_dispensador'], hace: 'sirve', texto: ['Servirte agua fresca'], suena: ['llave_agua'], sirve: 'copa_agua_servida', donde: [0, 0.205, 0], chorro: 0.14, dura: 1.4 },
  { id: 'tetera', objeto: ['villa_tetera_estufa'], hace: 'humea', texto: ['Poner a hervir el agua', 'Apagar la hornilla'], suena: ['fogon', 'clic'], bucle: { tipo: 'hervor', vol: 0.8, radio: 7 }, en: [0.14, 0, 0.16], sale: 'vapor', cada: 0.045 },
  { id: 'dispensa_te', objeto: ['tetera'], hace: 'sirve', texto: ['Servirte un té'], suena: ['servir'], sirve: 'te_verde', donde: [0.198, 0.058, 0], chorro: 0.12, vapor: true, dura: 1.5 },

  // ── Música ──
  { id: 'tocadiscos', objeto: ['villa_tocadiscos'], hace: 'disco', texto: ['Poner un disco', 'Quitar el disco'], suena: ['aguja', 'clic'], bucle: { tipo: 'disco', vol: 0.9, radio: 22 }, en: [0, 0, 0.13], dura: 1.1 },
  { id: 'bocina', objeto: ['villa_bocina_portatil', 'villa_bocina_torre', 'bocina_tela'], hace: 'late', texto: ['Poner música', 'Apagar la música'], suena: ['encendido', 'apagado'], bucle: { tipo: 'bocina', vol: 0.9, radio: 22 } },
  { id: 'piano', conjunto: ['villa_partitura'], hace: 'melodia', texto: ['Tocar el piano', 'Tocar otra cosa'], en: [0, 0.4, -0.27], radio: 1.9 },
  { id: 'cuenco', objeto: ['resort_cuenco_tibetano'], hace: 'golpea', texto: ['Tocar el cuenco'], suena: ['cuenco'], mats: ['madera_obj'], en: [0, 0, 0.09] },
  { id: 'campanilla', objeto: ['villa_campanilla'], hace: 'sacude', texto: ['Tocar la campanilla'], llama: 'mesero', suena: ['campanilla'], dice: ['«Enseguida voy», contestan.', '«¿Le preparo algo de tomar?», preguntan.', '«¡Voy para allá!», se oye al fondo.'] },
  { id: 'timbre', objeto: ['timbre'], hace: 'aprieta', texto: ['Tocar el timbre'], suena: ['timbre'], dice: ['«¡Oído!», contestan en la cocina.', '«¡Sale!», gritan desde la plancha.', '«¡Marchando!», contesta el chef.'] },

  // ── Curiosear ──
  { id: 'libro', objeto: ['villa_libro_abierto'], hace: 'hojea', texto: ['Hojear el libro', 'Pasar la hoja'], suena: ['pagina'], dura: 0.75 },
  { id: 'globo', objeto: ['villa_globo_terraqueo'], hace: 'gira', mats: ['impreso_villa'], texto: ['Girar el globo'], suena: ['globo'] },
  { id: 'reloj_arena', objeto: ['villa_reloj_arena'], hace: 'voltea', texto: ['Voltear el reloj de arena'], suena: ['arena'], dura: 0.8 },
  { id: 'telescopio', objeto: ['villa_telescopio'], hace: 'mira', texto: ['Mirar por el telescopio', 'Dejar de mirar'], suena: ['lente', 'lente'], en: [0, -0.35, 1.3], radio: 1.6 },
  { id: 'timon', objeto: ['resort_timon'], hace: 'gira', eje: 'frente', en: [0, 0.06, 0], texto: ['Girar el timón'], suena: ['timon'], radio: 2.0 },
  { id: 'pelota', objeto: ['villa_pelota_playa'], hace: 'rueda', texto: ['Patear la pelota'], suena: ['pelota'], radio: 1.5 },
  { id: 'telefono', objeto: ['telefono_cuarto', 'villa_telefono_mesa'], hace: 'contesta', texto: ['Llamar a recepción'], llama: 'hoja', suena: ['telefono'], auricular: { telefono_cuarto: [-0.115, -0.09, 0.052, 0.115, -0.018, 0.12], villa_telefono_mesa: [-0.13, -0.012, 0.088, 0.13, 0.055, 0.14] }, dice: ['Recepción: «Con gusto, le subimos más toallas».', 'Recepción: «El atardecer de hoy se ve mejor desde la azotea».', 'Recepción: «Le aparto mesa para la cena».', 'Recepción: «Mañana sale el snorkel a las ocho, ¿lo anoto?».', 'Recepción: «Que descanse. Aquí estamos toda la noche».'] },
  { id: 'secadora', objeto: ['secadora_pelo'], hace: 'humea', texto: ['Prender la secadora', 'Apagar la secadora'], suena: ['clic', 'clic'], bucle: { tipo: 'secadora', vol: 0.9, radio: 8 }, sale: 'aire', cada: 0.022, en: [0, 0.18, 0.14] },
  { id: 'planta', objeto: ['villa_planta_ficus', 'villa_planta_monstera', 'villa_planta_palma', 'villa_planta_sansevieria', 'sansevieria', 'palmita_maceta', 'platanillo_maceta', 'orquidea_maceta', 'agave_maceta'], hace: 'riega', texto: ['Regar la planta', null], suena: ['riego'], dura: 2.8 },
  // ── Servicio ──  (obras de usos_servicio.js; da = qué se entrega: un renglón de su tabla COSAS; vars = los colores o modelos que va alternando)
  { id: 'pedir_toalla', conjunto: ['servicio_mostrador_alberca', 'servicio_armario_playa', 'servicio_armario_spa', 'servicio_baul', 'servicio_banca_baul'], hace: 'entrega', da: 'toalla', texto: ['Pedir una toalla', 'Devolver la toalla'], suena: ['cojin'], en: { servicio_mostrador_alberca: [-1.56, -2.45, 0.22], servicio_armario_playa: [-0.92, 0.42, 0.75], servicio_armario_spa: [-0.92, 0.42, 0.75], servicio_baul: [-0.32, 0, 0.55], servicio_banca_baul: [-0.22, 0, 0.56] }, radio: 4.4, dice: ['«Toalla de algodón, recién doblada».', '«¿Se la llevo a su camastro?»', '«Aquí tiene. El agua está deliciosa».'] },
  { id: 'pedir_almohada', conjunto: ['servicio_mostrador_alberca', 'servicio_armario_playa', 'servicio_armario_spa', 'servicio_baul'], hace: 'entrega', da: 'almohada', vars: 'ABC', texto: ['Pedir una almohadita', 'Devolver la almohadita'], suena: ['cojin'], en: { servicio_mostrador_alberca: [1.56, -2.45, 0.22], servicio_armario_playa: [0.92, 0.42, 0.75], servicio_armario_spa: [0.92, 0.42, 0.75], servicio_baul: [0.13, -0.08, 0.62] }, radio: 4.4, dice: ['«Para la hamaca, esta es la mejor».', '«Suavecita, de lino lavado».', '«¿Le acomodo otra?»'] },
  { id: 'pedir_sombrero', conjunto: ['servicio_mostrador_alberca', 'servicio_armario_playa', 'servicio_banca_baul'], hace: 'entrega', da: 'sombrero', vars: 'ABC', texto: ['Pedir un sombrero', 'Devolver el sombrero'], suena: ['cojin'], en: { servicio_mostrador_alberca: [-2.70, -2.45, 0.30], servicio_armario_playa: [-0.92, 0.42, 1.28], servicio_banca_baul: [0.22, 0, 0.56] }, radio: 4.7, gesto: 'pase_usted', dice: ['«De palma tejida en la isla».', '«Le queda perfecto».', '«El sol de hoy está fuerte: buena idea».'] },
  { id: 'pedir_sombrilla', conjunto: ['servicio_sombrillas'], hace: 'entrega', da: 'sombrilla', texto: ['Pedir una sombrilla', 'Devolver la sombrilla'], suena: ['cortina'], en: [0, 0.05, 0.92], radio: 2.4, gesto: 'pase_usted', dice: ['«Sombra a donde vaya».', '«De lino y bambú: no pesa nada».'] },
  { id: 'agua_de_fruta', objeto: ['servicio_agua_pepino', 'servicio_agua_sandia'], hace: 'sirve', texto: ['Servirte agua con fruta'], suena: ['llave_agua'], sirve: { servicio_agua_pepino: 'agua_pepino', servicio_agua_sandia: 'agua_sandia' }, donde: [0, 0.168, 0], chorro: 0.135, dura: 1.4 },
  { id: 'toalla_fria', objeto: ['servicio_toallas_hielo', 'servicio_toallitas_calientes'], hace: 'prueba', bocado: { servicio_toallas_hielo: ['toallita', 'A'], servicio_toallitas_calientes: ['toallita', 'B'] }, seca: true, largo: 3, texto: ['Refrescarte con una toallita'], suena: ['cojin'] },
  { id: 'bruma', objeto: ['servicio_bruma_mineral'], hace: 'rocia', texto: ['Refrescarte con la bruma'], suena: ['riego'], radio: 1.5 },
  { id: 'llamar_anfitrion', objeto: ['servicio_timbre_sol'], hace: 'pica', texto: ['Llamar al mesero'], llama: 'mesero', suena: ['timbre'], dice: ['«Enseguida voy con usted».', '«¿Le llevo algo fresco?»', '«A sus órdenes».'] },
  { id: 'paleta', objeto: ['servicio_paletas_hielo', 'servicio_fruta_hielo'], hace: 'prueba', bocado: ['bocado', 'A'], largo: 3.2, texto: ['Probar una paleta de mango'], suena: ['hielos'] },
  { id: 'abrir_carta', objeto: ['servicio_porta_menu', 'servicio_menus_piel', 'servicio_libro_reservas'], hace: 'entrega', da: 'carta', texto: ['Pedir la carta', 'Devolver la carta'], suena: ['pagina'], gesto: 'pase_usted', radio: 2.2, dice: ['«La pesca de hoy llegó hace una hora».', '«Si me permite, el pulpo está extraordinario».', '«Tómese su tiempo».'] },
  { id: 'pedir_cobija', conjunto: ['servicio_brisa', 'servicio_cobijas'], hace: 'entrega', da: 'cobija', texto: ['Pedir una cobija', 'Devolver la cobija'], suena: ['cojin'], en: { servicio_brisa: [-0.50, 0.08, 0.2], servicio_cobijas: [0, 0, 0.34] }, radio: 2.2, dice: ['«Para la brisa de la terraza».', '«Tejida a mano. Que la disfrute».'] },
  { id: 'campana', objeto: ['servicio_campana_grande'], hace: 'levanta', texto: ['Levantar la campana', 'Bajar la campana'], suena: ['copa_mesa', 'copa_mesa'], dura: 0.9, dice: ['«Buen provecho».', '«Recién salido de la brasa».'] },
  { id: 'samovar', objeto: ['servicio_samovar', 'servicio_tetera_hierro'], hace: 'sirve', texto: ['Servirte un té'], suena: ['servir'], sirve: { servicio_samovar: 'te_menta', servicio_tetera_hierro: 'te_verde' }, donde: { servicio_samovar: [0, 0.19, 0], servicio_tetera_hierro: [0.17, 0.06, 0] }, chorro: 0.12, vapor: true, dura: 1.8 },
  { id: 'probar_queso', objeto: ['servicio_queso_azul', 'servicio_queso_ceniza', 'servicio_queso_hoja'], juntas: true, hace: 'prueba', bocado: ['bocado', 'B'], texto: ['Probar un queso'], dice: ['«Con un poco de miel, por favor».', '«Es de leche de cabra, muy suave».'] },
  { id: 'probar_dulce', objeto: ['servicio_macarons_torre', 'servicio_chocolates_caja', 'servicio_petits_piso'], hace: 'prueba', bocado: { servicio_macarons_torre: ['bocado', 'D'], servicio_chocolates_caja: ['bocado', 'C'], servicio_petits_piso: ['bocado', 'D'] }, texto: ['Probar un dulce'], dice: ['«Uno nunca es suficiente».', '«Los hacemos cada mañana».'] },
  { id: 'probar_pan', objeto: ['servicio_pan_campo', 'servicio_pan_focaccia'], juntas: true, hace: 'prueba', bocado: ['bocado', 'E'], texto: ['Probar el pan'], dice: ['«Todavía está tibio».'] },
  { id: 'lampara_carta', objeto: ['servicio_lampara_mesa_sin_cable', 'servicio_lampara_lectura', 'servicio_lampara_atril'], hace: 'luz', texto: ['Prender la lamparita', 'Apagar la lamparita'], suena: ['clic', 'clic'], alcance: 0.22, siempre: true, alumbra: 0.02, radio: 1.5 },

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

// ── Cajones y puertas de los muebles ─────────────────────────────────────────────────────────────────────────
// Aquí sólo van las palabras, el sonido, cuánto se abre y de qué está forrado cada uno. DÓNDE hay un cajón sale del mueble (herramientas/estudio/
// kit.py) y QUÉ guarda, de herramientas/objetos/contenido_cajones.py: un cajón nuevo no toca este archivo. Los abre cajones.js.
const PUERTA = ['puerta_mueble', 'puerta_mueble_c'], FRIO = ['puerta_abre', 'puerta_cierra'];
export const CAJONES = {
  // A cuántos metros del centro de cada edificio se empieza a buscar (y se bajan las dos tablas)
  hasta: { ala: 48, villa: 34, horizonte: 115, suite: 30, lobby: 50, spa: 50, restaurante: 65, club_nautico: 45, yate: 26, yate_b: 26, yate_c: 26, yate_insignia: 36 },
  cajon: { texto: ['Abrir el cajón', 'Cerrar el cajón'], suena: ['cajon_abre', 'cajon_cierra'], dura: 0.85 },
  // Lo que tiene puerta, por mueble: gira = grados que abre; radio = a cuántos metros se ofrece
  puertas: {
    otra: { texto: ['Abrir la puerta', 'Cerrar la puerta'], suena: PUERTA, gira: 104, dura: 0.8 },
    closet_puerta: { texto: ['Abrir el clóset', 'Cerrar el clóset'], suena: PUERTA, gira: 96, dura: 1.0 },
    minibar: { texto: ['Abrir el minibar', 'Cerrar el minibar'], suena: FRIO, gira: 104, dura: 0.9 },
    refrigerador: { texto: ['Abrir el refrigerador', 'Cerrar el refrigerador'], suena: FRIO, gira: 98, dura: 1.0, radio: 1.9 },
    cocina_alta: { texto: ['Abrir la alacena', 'Cerrar la alacena'], suena: PUERTA, gira: 102, dura: 0.8 },
    cocina_tarja: { texto: ['Abrir la alacena', 'Cerrar la alacena'], suena: PUERTA, gira: 104, dura: 0.8 },
    estacion_meseros: { texto: ['Abrir la alacena', 'Cerrar la alacena'], suena: PUERTA, gira: 104, dura: 0.8 },
    bar_salon: { texto: ['Abrir la cava del bar', 'Cerrar la cava del bar'], suena: PUERTA, gira: 104, dura: 0.8 },
    vitrina: { texto: ['Abrir la vitrina', 'Cerrar la vitrina'], suena: FRIO, gira: 100, dura: 0.9 },
    asador: { texto: ['Abrir el mueble del asador', 'Cerrar el mueble del asador'], suena: PUERTA, gira: 104, dura: 0.8 },
  },
  // De qué va forrado cada cajón (el nombre que lleva en contenido_cajones.py). tabique: divisiones de madera; madera: la caja; claro + luz: refrigerador
  forros: {
    noche: { tela: 'terciopelo', color: '#3a4a66' }, vino: { tela: 'terciopelo', color: '#6e3040' }, botella: { tela: 'terciopelo', color: '#2c5344' }, rosa: { tela: 'terciopelo', color: '#b48488' },
    arena: { tela: 'lino_cama', color: '#cabda6' }, marfil: { tela: 'lino_cama', color: '#e4dccd' }, lino: { tela: 'lino_cama', color: '#d9d2c4' },
    nogal: { tela: 'madera_obj', color: '#ab9474', tabique: '#8a6a4a', madera: '#b29c7e' }, teca: { tela: 'madera_obj', color: '#a98e6c', madera: '#a08463' },
    frio: { tela: 'satinado', color: '#eef0f0', madera: '#eef0f0', dentro: '#e9ecec', claro: true, luz: true, vidrio: true, canto: true },
  },
};
