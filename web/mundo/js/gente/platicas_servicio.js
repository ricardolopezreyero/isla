// RLR · Isla La Encantada — Ricardo López Reyero
// Pláticas de quienes trabajan en la isla: con los huéspedes (servicio) y entre ellos (equipo); y unas cuantas de pareja y de amigos.
// Se escriben igual que en platicas.js. En «servicio», A es quien trabaja aquí y B el huésped.
// «limpieza» y «actividades» son servicio de esos oficios: a quien trae toallas no le toca preguntar qué quieren de comer.
// Se revisan con:  node herramientas/pruebas/platicas.mjs
export const GUION_SERVICIO = `
# servicio mesa
A [toma_nota] ¿Ya saben qué se les antoja?
B [mano_pecho] {B.antojo}. Llevo todo el día pensando en eso.
A [beso_chef] Hoy les quedó de concurso.
B [se_frota_manos] No me digas más.

# servicio mesa
A [charola] Con cuidado, que viene caliente.
B [huele_rico] Huele a casa de mi abuela.
A [mano_corazon] Eso le voy a decir al cocinero. Se va a poner a llorar.

# servicio mesa
B [ven_aca] ¿Me traes lo mismo que a ellos?
A [susurra] Es lo más rico de la carta, y casi nadie lo pide.
B [victoria] Tengo buen ojo.

# servicio mesa manana
A [sirve] ¿Más café?
B [asiente] Siempre.
A [rie] Así me gusta la gente en la mañana.

# servicio mesa manana
B [bosteza] ¿Qué hay para quien durmió tres horas?
A [idea] Chilaquiles, jugo de naranja y nada de preguntas.
B [mano_corazon] Eres un ángel.

# servicio mesa noche
A [sirve] Pruébelo y me dice la verdad.
B [bebe] Mmm… sabe a madera, a naranja…
A [sorpresa] ¡Muy bien! Le doy trabajo cuando quiera.

# servicio mesa
B [mano_pecho] Soy {B.oficio} y te digo una cosa: así atienden en muy pocos lados.
A [reverencia] Me alegró la semana.

# servicio alberca
A [charola] {B.bebida}, con poquito hielo.
B [no_me_digas] ¿Cómo sabías?
A [tu] Ayer me lo pidió así. Se me quedan esas cosas.

# servicio alberca dia
A [se_tapa_sol] ¿Le acerco una sombrilla? Ya pega fuerte.
B [para_nada] Otros cinco minutitos.
A [rie] Eso me dijo hace media hora.
B [rie_tapado] Está bien, está bien. La sombrilla.

# servicio alberca
A [lleva_toallas] Toalla seca, recién salida del sol.
B [mano_corazon] Está calientita.
A [asiente] Es el mejor invento del mundo.

# servicio alberca
B [ven_aca] ¿Tendrá una almohadita para la hamaca?
A [lleva_toallas] Dos: una para la cabeza y otra por si se queda dormido.
B [rie] Me conoce muy bien.

# servicio alberca dia
A [pase_usted] Este sombrero lo tejieron aquí en la isla.
B [se_tapa_sol] Justo lo que me hacía falta.
A [asiente] Le queda mejor que a mí, y eso me duele tantito.

# servicio mesa noche
A [pase_usted] ¿Le acerco una cobija? Ya empezó la brisa.
B [mano_corazon] Por favor. Pensé que sólo yo tenía frío.
A [reverencia] Para eso las tenemos dobladas junto a la puerta.

# servicio mesa
A [toma_nota] ¿Un quesito antes del postre?
B [piensa] ¿Cuál escogería usted?
A [beso_chef] El de ceniza, con miel. Y luego me cuenta.

# servicio playa dia
B [mira_alla] ¿Esos que saltan son delfines?
A [binoculares] A ver… sí. Es la familia de siempre.
B [sorpresa] ¡No lo puedo creer!
A [te_cuento] Pasan casi todas las mañanas. Uno tiene la aleta mordida.

# servicio playa
A [saluda] ¿Ya se metió al agua?
B [poquito] Hasta los tobillos.
A [senala_alla] Por aquel lado está más calientita. Hágame caso.

# servicio playa tarde
A [senala_alla] En diez minutos se pone el sol justo ahí.
B [toma_foto] ¿Me quedo aquí?
A [asiente] Dos pasos a la izquierda. Ahora sí: perfecto.

# servicio calle
B [da_vueltas] Creo que ando {B:perdido/perdida}.
A [rie] Aquí nadie se pierde, nomás pasea de más.
B [ladea] ¿Y {B.rincon}?
A [senala_alla] Derecho, y cuando huela a flores, a la derecha.

# servicio calle
A [saluda] ¿Cómo va el descanso?
B [suspira] Ya no me acuerdo de qué día es.
A [pulgar_arriba] Entonces va muy bien.

# servicio jardin
B [en_cuclillas] ¿Cómo se llama esta flor?
A [siembra] Ave del paraíso. Fíjese: parece que va a salir volando.
B [foto_celular] Es la más bonita que he visto.
A [mano_corazon] La sembré yo hace tres años.

# servicio jardin
A [regadera] A esta le platico todos los días.
B [incredulo] ¿Y te contesta?
A [senala_alla] Mire cuántas flores dio. Eso es contestar.

# servicio marina
A [pase_usted] Con cuidado al subir, que se mueve tantito.
B [cambia_peso] ¿Y si me mareo?
A [senala_alla] Vea siempre el horizonte. Nunca falla.

# servicio spa
A [namaste] Respire hondo. Aquí el reloj no manda.
B [respira_hondo] Ya siento los hombros más abajo.
A [asiente] Y todavía no empezamos.

# servicio lobby
A [lleva_toallas] Su cuarto quedó listo, con vista al mar.
B [victoria] ¡Sabía que hoy iba a ser un buen día!
A [pase_usted] Por aquí. Le cuento en el camino dónde se desayuna mejor.

# servicio lobby noche
B [susurra] ¿A esta hora queda algo de cenar?
A [shh] La cocina ya cerró… pero yo conozco a la cocinera.
B [manos_juntas] Te debo una.

# servicio mirador
A [senala_alla] Con buen tiempo se ve la costa.
B [mira_telescopio] ¡La veo! Qué chiquita se ve.
A [asiente] Así se ven los problemas desde aquí.

# servicio
B [explica] Mañana me voy. No quiero.
A [mano_corazon] Todos dicen lo mismo, y muchos vuelven.
B [promesa] Yo vuelvo.
A [da_la_mano] Aquí lo espero.

# servicio
B [aplaude] Le dije a tu jefe que eres {A:el mejor/la mejor}.
A [manos_cara] ¡Ay, qué pena! Gracias.
B [brazo_hombro] Nada de pena. Es la verdad.

# equipo
A [resopla] Hoy no he parado.
B [toca_hombro] Siéntate tantito, yo te cubro.
A [mano_corazon] Cinco minutos. Te debo una.
B [enumera] Ya van tres.

# equipo
A [radio] ¿Quién dejó el carrito en la sombra?
B [chifla] No sé de qué me hablas.
A [incredulo] Tiene tu gorra encima.
B [rie_tapado] Ah, ese carrito.

# equipo
A [te_cuento] Una niña me regaló una concha.
B [se_enternece] ¿Y la guardaste?
A [revisa_bolsas] Aquí la traigo. De la suerte.

# equipo mesa
A [se_inclina] La mesa del fondo cumple veinte años de casados.
B [idea] Les llevamos postre y cantamos.
A [choca_puno] Por eso me caes bien.

# equipo mesa noche
A [enumera] Doce mesas, cero quejas y dos propuestas de matrimonio.
B [no_me_digas] ¿Y qué dijeron?
A [corazon] Que sí las dos.

# equipo manana
A [saluda_dos] ¡Buenos días! ¿Viste el amanecer?
B [asiente] Desde la cocina. Se puso todo rosa.
A [suspira] Y nos pagan por verlo.

# equipo manana
A [ve_reloj] Llegaste antes que yo.
B [saludo_militar] Primera vez en la historia.
A [aplaude] Hay que anotarlo en algún lado.

# equipo jardin
A [poda] Esta palmera creció más que mi sobrino.
B [asi_de_grande] Y eso que tu sobrino come por tres.
A [carcajada] Ni me digas.

# equipo jardin
A [mira_arriba] Va a llover en la tarde.
B [incredulo] Pero si está todo azul.
A [soba_panza] Me lo dice la rodilla. Nunca falla.
B [rie] Eso no es la rodilla.

# equipo alberca
A [limpia_agua] Ya encontré tres lentes y un arete.
B [piensa] El arete es de la señora del sombrero.
A [pulgar_arriba] Se lo llevo antes de que lo busque.

# equipo playa
A [mira_alla] Anoche salió una tortuga, justo ahí.
B [sorpresa] ¿Y ya marcaron el nido?
A [promesa] Con cuatro estacas. Que nadie lo pise.

# equipo calle
A [cambia_peso] ¿A qué hora sales?
B [ve_reloj] A las seis. ¿Por?
A [olas] Nadamos un rato, como antes.
B [choca_mano] Va. El último paga los tacos.

# equipo lobby
A [susurra] El del saco lleva una hora buscando su cuarto.
B [asiente] Ya le dije dos veces. Le gusta el paseo.
A [no_se] Pues que pasee.

# equipo noche
A [se_talla_ojos] ¿Ya acabamos?
B [mira_arriba] Ya. Mira nada más qué cielo.
A [suspira] Cuando lo veo se me quita lo cansado.

# pareja
A [se_acomoda_pelo] ¿Qué? ¿Tengo algo en la cara?
B [niega] Nada. Nomás te estaba viendo.
A [rie_tapado] Ay, ya.

# pareja
A [piensa] ¿Te acuerdas de nuestra primera cita?
B [manos_cara] Se me cayó la copa encima de tu ropa.
A [rie] Por eso me acuerdo.

# pareja calle
A [senala_alla] ¿Y si nos perdemos por ahí?
B [de_la_mano] Contigo, por donde sea.

# pareja noche
A [siente_brisa] Quédate así tantito.
B [abraza] ¿Así?
A [asiente_poco] Así.

# pareja mesa
A [prueba] Dame a probar del tuyo.
B [para_nada] Siempre dices que no quieres, y luego te lo acabas.
A [poquito] Nomás tantito.
B [sirve] Ten. La mitad, como siempre.

# pareja playa
A [junta_conchas] Escoge una.
B [recoge] Esta, la chueca.
A [ladea] ¿Por qué esa?
B [corazon] Porque nadie más la iba a escoger.

# tres
A [te_cuento] A ver, los tres: ¿playa o montaña?
B [olas] Playa.
C [senala_alla] Montaña.
A [no_se] Pues por eso venimos a una isla con volcán.

# tres
A [idea] El que se ría primero paga la cena.
B [brazos_cruzados] Va.
C [carcajada] ¡No, así no se vale!
A [tu] Ya perdiste.

# tres mesa
A [brinda_todos] Por los que estamos.
B [brinda] Y por los que ya vienen en camino.
C [brinda] ¡Y por el postre!

# limpieza
A [pase_usted] Le traje toallas limpias.
B [se_enternece] ¿Recién salidas? Están tibias.
A [asiente] Del sol, no de la máquina.

# limpieza
A [reverencia] ¿Le arreglo el cuarto ahorita o más tarde?
B [idea] Más tarde, que mi {B:marido/esposa} sigue en la cama.
A [pulgar_arriba] Ni ruido hago.

# limpieza
B [mano_pecho] Perdón por la arena en el piso.
A [rie] Si no hay arena, no fueron a la playa.
B [asiente] Entonces fuimos muchísimo.

# limpieza
B [ven_aca] ¿Cómo hacen el cisne con la toalla?
A [te_cuento] Dos vueltas, un doblez y mucha paciencia.
B [asi_de_grande] El mío parecía pato.

# limpieza
A [pase_usted] Le dejé otra almohada, por si acaso.
B [mano_corazon] ¿Cómo supo?
A [poquito] Uno se fija.

# limpieza manana
A [saluda] Buenos días. ¿Durmió bien?
B [asiente] Como piedra. Esa cama es un peligro.
A [rie] Aquí nadie llega temprano al desayuno.

# limpieza noche
A [reverencia] ¿Le dejo una cobija? Refresca en la madrugada.
B [mano_corazon] Por favor. Y gracias.
A [asiente] En la silla se la dejo, a la mano.

# limpieza dia
B [no_me_digas] ¿Ya quedó todo? ¡Si salí diez minutos!
A [se_frota_manos] Somos dos y nos gusta el trabajo.
B [aplaude] Se nota.

# limpieza
B [senala_atras] Dejé un libro abierto en la mesa.
A [asiente] Ahí sigue, en la misma página.
B [mano_corazon] Eso sí es cuidado.

# actividades
A [saluda] ¿Ya saben qué van a hacer hoy?
B [no_se] Nada. ¿Está mal?
A [rie] Es la actividad más pedida.

# actividades
A [senala_alla] Por allá se ven tortugas, si uno va despacio.
B [sorpresa] ¿De verdad?
A [susurra] La clave es el «despacio».

# actividades
B [mano_pecho] Yo nunca he hecho esto.
A [pulgar_arriba] Mejor. Así no traes mañas.
B [respira_hondo] Va. ¿Por dónde empezamos?

# actividades
A [enumera] Hay caminata, hay mar y hay hamaca.
B [idea] ¿Se pueden las tres?
A [asiente] En ese orden, sí.

# actividades
B [palmas_arriba] ¿Y si me canso a la mitad?
A [asiente] Nos sentamos, vemos el mar y decimos que ése era el plan.
B [rie] Me apunto.

# actividades manana
A [ven_aca] A esta hora el agua está como un espejo.
B [bosteza] Dame un café y voy.
A [pulgar_arriba] Aquí te espero.

# actividades tarde
A [senala_alla] En un rato se pone el sol. El mejor lugar es ése.
B [asiente] ¿Ahí, donde no hay nadie?
A [susurra] Por eso.

# actividades noche
A [mira_arriba] Mañana salimos temprano. ¿Los apunto?
B [mas_o_menos] ¿Qué tan temprano?
A [poquito] Con las aves.

# actividades
B [mano_pecho] Traigo a mi {B:mamá/papá}, que camina despacito.
A [asiente] Entonces hacemos la ruta corta, que es la más bonita.
B [se_enternece] Gracias por pensarlo.
`;
