// RLR · Isla La Encantada — Ricardo López Reyero
// Pláticas que sólo salen si a alguien le queda por su manera de ser: el bromista bromea, el gruñón se queja (y luego se ablanda), el
// tímido contesta corto, el soñador se va a las nubes. Se escriben igual que en platicas.js; la condición nueva es «A=bromista» o «B=gruñón».
// Caracteres: alegre · entusiasta · bromista · sereno · formal · curioso · reservado · cansado · soñador · nostálgico · gruñón · apasionado.
// Se revisan con:  node herramientas/pruebas/platicas.mjs
export const GUION_CARACTER = `
# A=bromista huespedes
A [susurra] Oye, me dijeron que el volcán se despierta a las seis.
B [manos_cara] ¿¡Qué!?
A [carcajada] A desayunar, como todos.
B [niega] Un día no te voy a creer nada.

# A=bromista huespedes
A [enumera] Ya hice ejercicio hoy: subí la copa, bajé la copa, subí la copa…
B [rie] ¿Y cuántas repeticiones?
A [poquito] Las que me dejó el mesero.

# A=bromista
A [saludo_militar] Reporte del día: cero pendientes, mucho sol y un poco de hambre.
B [rie_tapado] Enterado, mi capitán.
A [explica_ambas] Recomiendo atacar el bufete por el lado de los postres.

# B=bromista huespedes
A [no_se] ¿Tú sabes nadar?
B [explica] Claro. En la sopa, ni quien me gane.
A [rie] Eres imposible.
B [mano_pecho] Imposible de olvidar, dirás.

# B=bromista equipo
A [toma_nota] ¿Ya acomodaste las toallas?
B [promesa] Ya. Hasta hice un cisne.
A [incredulo] Eso parece un pato.
B [rie] Es un cisne de vacaciones.

# A=bromista pareja
A [te_cuento] Te tengo una sorpresa.
B [manos_cara] ¿Qué es?
A [asi_de_grande] Que hoy yo escojo la película… y tú el postre.
B [rie] Trato hecho.

# A=bromista B=gruñón
A [tu] A ver, una sonrisita. Chiquita.
B [resopla] No tengo de qué reírme.
A [baila_poquito] ¿Ni así?
B [rie_tapado] …Ya, ya. Me ganaste.

# A=bromista playa
A [olas] El mar me acaba de decir algo.
B [ladea] ¿Qué te dijo?
A [no_se] Nada, sólo me hizo ola.
B [incredulo] Voy a fingir que no oí eso.

# A=gruñón huespedes
A [resopla] Demasiado sol.
B [palmas_arriba] Es una isla.
A [mas_o_menos] Bueno. Pero que le bajen tantito.
B [rie] Ahorita les digo.

# A=gruñón huespedes
A [ve_reloj] Llevo diez minutos esperando mi café.
B [rie] Lo pediste hace dos.
A [brazos_cruzados] Pues se sienten como diez.
B [toca_hombro] Respira. Estás de vacaciones.

# A=gruñón mesa
A [niega] No me gusta nada cuando presumen la comida.
B [ladea] ¿Y qué tal estuvo?
A [beso_chef] …La mejor de mi vida. Pero no le digas a nadie.

# B=gruñón
A [ven_aca] Ándale, ven a caminar.
B [desespera] Está lejísimos.
A [poquito] Son cien pasos.
B [resopla] Cincuenta y me siento.

# B=gruñón pareja
A [senala_alla] ¿No es precioso?
B [mas_o_menos] Está bien.
A [ladea] ¿Nada más «está bien»?
B [mano_corazon] Está precioso. Tú también. Ya, ya lo dije.

# A=gruñón equipo
A [desespera] ¿Quién movió las macetas otra vez?
B [no_se] El viento, a lo mejor.
A [incredulo] El viento no las acomoda por tamaño.
B [rie_tapado] Es un viento muy ordenado.

# A=gruñón B=gruñón
A [resopla] Mucha gente hoy.
B [asiente] Muchísima.
A [asiente] Y mucho ruido.
B [mas_o_menos] Oye, qué bien nos llevamos.

# A=soñador huespedes
A [mira_arriba] Si te quedas viendo las nubes, se vuelven barcos.
B [mira_arriba] Yo veo un perro.
A [siente_brisa] Un perro que navega. Mejor todavía.

# A=soñador noche
A [senala_cielo] ¿Ves esa? Le puse nombre.
B [mira_arriba] ¿A una estrella?
A [suspira] Alguien tenía que hacerlo.
B [se_enternece] ¿Y cómo se llama?
A [susurra] Eso no se dice, porque se apaga.

# A=soñador playa
A [siente_brisa] A veces pienso que el mar respira.
B [ladea] ¿Cómo?
A [olas] Escucha. Adentro… y afuera.
B [respira_hondo] …Ay, sí es cierto.

# B=soñador
A [tu] ¿En qué piensas?
B [mira_arriba] En nada. En todo.
A [rie] Eso no ayuda mucho.
B [explica] En que me gustaría que hoy durara tres días.

# A=soñador pareja
A [senala_alla] Ahí pondría yo nuestra casa.
B [ladea] ¿En el agua?
A [asi_de_grande] Con una puerta de cada lado, para que entre el mar.
B [abraza] Yo llevo la mesa.

# B=soñador equipo
A [toma_nota] Te faltó apuntar las sillas.
B [mano_pecho] Perdón. Me quedé viendo un colibrí.
A [ladea] ¿Otra vez?
B [explica_ambas] Es que era otro colibrí.

# A=entusiasta huespedes
A [victoria] ¡Hoy hacemos todo! ¡Kayak, cráter y fogata!
B [piensa] ¿Y a qué hora comemos?
A [idea] ¡En el kayak!
B [rie] Me das miedo. Vamos.

# A=entusiasta huespedes
A [manos_cara] ¡Vi una raya así de grande!
B [no_me_digas] ¿Dónde?
A [senala_alla] ¡Ahí, casi en la orilla! ¡Voló!
B [sorpresa] ¿Las rayas vuelan?
A [asi_fue] ¡Esta sí!

# A=entusiasta manana
A [saluda_dos] ¡Buenos días! ¡Ya caminé la playa dos veces!
B [bosteza] Yo apenas encontré mis sandalias.
A [ven_aca] ¡Vamos por la tercera!

# B=entusiasta
A [explica] Dicen que en la noche hay música en la playa.
B [aplaude] ¡Yo llevo las palmas!
A [rie] Y las ganas, por lo que veo.
B [baila_poquito] Esas nunca las guardo.

# A=entusiasta B=cansado
A [ven_aca] ¡Ándale, que se nos va el día!
B [se_talla_ojos] Que se vaya. Mañana hay otro.
A [no_se] ¿Y si hoy es el bueno?
B [suspira] …Dame cinco minutos.

# A=entusiasta B=sereno
A [enumera] Primero snorkel, luego tenis, luego baile.
B [respira_hondo] ¿Y a qué hora no hacemos nada?
A [piensa] De cuatro a cuatro y diez.
B [asiente] Ahí nos vemos.

# A=entusiasta equipo
A [idea] ¿Y si ponemos flores hasta en las escaleras?
B [asi_de_grande] Son noventa escalones.
A [victoria] ¡Noventa flores!
B [rie] Voy por la canasta.

# A=sereno huespedes
A [respira_hondo] Llevo una hora sin ver el teléfono.
B [no_me_digas] ¿Y qué se siente?
A [siente_brisa] Como cuando se apaga un ruido que ya ni oías.

# A=sereno
A [siente_brisa] Escucha.
B [ladea] No oigo nada.
A [asiente] Exacto.

# B=sereno huespedes
A [desespera] No sé si ir a la alberca o a la playa.
B [respira_hondo] Quédate aquí un ratito. La respuesta llega sola.
A [asiente] …Playa.
B [asiente] ¿Ves?

# B=sereno servicio
A [reverencia] ¿Se le ofrece algo?
B [siente_brisa] Nada. Ya está todo.
A [asiente] Entonces le dejo el silencio.
B [namaste] El mejor servicio que me han dado.

# A=sereno pareja tarde
A [brazo_hombro] No digas nada.
B [asiente_poco] …
A [suspira] Así. Así está bien.

# A=formal huespedes
A [ve_reloj] La cena es a las ocho. Sugiero salir siete cincuenta.
B [rie] Está a dos minutos caminando.
A [se_acomoda_manga] Entonces siete cincuenta y ocho.

# A=formal
A [reverencia] Permítame presentarme: {A}.
B [da_la_mano] {B}. Y háblame de tú, por favor.
A [mano_pecho] Con mucho gusto… lo voy a intentar.

# A=formal equipo
A [toma_nota] Las copas van a dos dedos del plato.
B [poquito] ¿Dos dedos míos o tuyos?
A [piensa] …Traigamos una regla.

# B=formal huespedes
A [ven_aca] ¡Métete al agua!
B [ve_reloj] Acabo de comer hace una hora con cuarenta.
A [carcajada] ¿Lo mediste?
B [se_acomoda_manga] Naturalmente.

# B=formal A=bromista
A [saludo_militar] ¡Permiso para sentarme!
B [asiente] Concedido.
A [rie] ¿Siempre eres así?
B [te_cuento] Los domingos me quito el reloj.

# A=curioso huespedes
A [se_asoma] ¿Ya viste que las palmeras de aquí se inclinan todas para el mismo lado?
B [mira_alla] No me había fijado.
A [explica] Es el viento. Le están haciendo caso desde hace años.

# A=curioso servicio
B [palmas_arriba] Oye, una pregunta.
A [explica] Dime. Yo también tengo varias.
B [rie] ¿Tú? ¿A mí?
A [idea] ¿De dónde eres? ¿Y cómo es allá cuando llueve?

# A=curioso
A [senala_alla] ¿Quién vivirá en esa casa de arriba?
B [no_se] Ni idea.
A [piensa] Tiene dos hamacas y una sola taza. Aquí hay historia.
B [rie] Deberías ser detective.

# B=curioso huespedes
A [explica] Yo soy {A.oficio}.
B [se_inclina] ¿Y eso cómo se hace? Cuéntame desde el principio.
A [rie] ¿Desde el principio, principio?
B [asiente] Desde que tenías siete años.

# A=curioso playa
A [en_cuclillas] Mira: huellitas de cangrejo.
B [se_asoma] ¿Para dónde van?
A [senala_alla] De lado. Siempre van de lado y siempre llegan.

# A=curioso noche
A [mira_arriba] ¿Sabías que la luz de esa estrella salió antes de que naciéramos?
B [no_me_digas] ¿Y apenas va llegando?
A [asiente] Y nosotros aquí, puntuales.

# B=reservado huespedes
A [saluda] ¡Hola! ¿Primera vez en la isla?
B [asiente_poco] Sí.
A [explica] ¿Y qué te ha gustado más?
B [mira_piso] …El silencio de la mañana.
A [asiente] Qué bonita respuesta.

# A=reservado
A [se_soba_brazo] No soy de hablar mucho.
B [asiente] No pasa nada. Yo tampoco.
A [asiente_poco] …
B [asiente_poco] …
A [rie] Qué buena plática.

# A=reservado B=alegre
B [saluda_dos] ¡Qué gusto verte!
A [asiente_poco] Igualmente.
B [ladea] ¿Todo bien?
A [mano_pecho] Todo muy bien. Así se me nota.

# B=reservado pareja
A [ladea] Estás muy callado hoy.
B [mano_corazon] Es que estoy contento.
A [abraza] Ah, bueno. Entonces cállate más.

# A=reservado equipo
A [susurra] Te dejé un café en la barra.
B [se_enternece] ¿Para mí?
A [mira_piso] Te vi bostezar.

# A=cansado huespedes
A [bosteza] Vine a descansar y ya me cansé de descansar.
B [rie] ¿Eso se puede?
A [se_estira] Con disciplina, todo se puede.

# A=cansado
A [se_talla_ojos] ¿Qué día es hoy?
B [piensa] Martes. O jueves.
A [suspira] Perfecto. Que nadie nos diga.

# A=cansado equipo
A [estira_cuello] Ya sentí el turno en los hombros.
B [toca_hombro] Vete a sentar. Yo cubro el pasillo.
A [mano_pecho] Mañana te cubro yo.

# B=cansado manana
A [saluda] ¡Buenos días!
B [bosteza] Todavía no estoy seguro.
A [rie] Te traigo un café.
B [namaste] Ahora sí: buenos días.

# B=cansado A=alegre
A [baila_poquito] ¡Vamos a bailar!
B [se_talla_ojos] Baila tú. Yo te aplaudo sentado.
A [ven_aca] ¡Una nada más!
B [suspira] Una. Y lenta.

# A=nostálgico huespedes
A [mira_alla] Mi abuelo me enseñó a nadar en una playa así.
B [se_inclina] ¿Y se parecía a ésta?
A [suspira] El olor es idéntico.
B [toca_hombro] Entonces algo de él anda por aquí.

# A=nostálgico
A [ve_celular] Le mandé una foto del mar a mi hermana.
B [ladea] ¿Y qué te dijo?
A [rie] Que la próxima venga con ella.
B [asiente] Pues ya tienes plan.

# A=nostálgico noche
A [mira_arriba] Antes, en mi pueblo, así se veían las estrellas.
B [asiente] ¿Y ahora?
A [mas_o_menos] Ahora hay que venir hasta acá para saludarlas.

# B=nostálgico pareja
A [senala_alla] ¿Te acuerdas de aquel viaje, el del coche que no prendía?
B [rie] El mejor de todos.
A [incredulo] ¡Dormimos en una gasolinera!
B [mano_corazon] Por eso.

# A=nostálgico equipo
A [explica] Cuando llegué, este jardín no me llegaba ni a la rodilla.
B [mira_arriba] Y ahora mira nada más.
A [suspira] Uno también crece, aunque se note menos.

# A=alegre huespedes
A [tararea] Traigo una canción pegada desde ayer.
B [ladea] ¿Cuál?
A [baila_poquito] No me sé la letra. Sólo la parte de bailar.
B [rie] Es la mejor parte.

# A=alegre
A [saluda_dos] ¡Mira quién anda por aquí!
B [saluda] ¡Qué coincidencia!
A [rie] Es una isla. Coincidencia sería no vernos.

# A=alegre servicio
A [saluda] ¡Qué bien le quedó el sombrero!
B [rie] No traigo sombrero.
A [idea] ¡Por eso! Imagínese con uno.

# B=alegre huespedes
A [suspira] Se me perdió un arete.
B [mira_piso] ¡Lo buscamos! Yo soy de buena suerte.
A [ladea] ¿Y si no aparece?
B [victoria] Entonces inauguras la moda de traer uno.

# A=alegre playa
A [aplaude] ¡El agua está deliciosa!
B [poquito] ¿No está fría?
A [asi_fue] Los primeros tres segundos. Luego, la gloria.

# A=alegre mesa
A [brinda_todos] ¡Por los que estamos y por el postre que viene!
B [brinda] ¡Por el postre!
A [rie] Qué rápido escogiste.

# A=apasionado huespedes
A [mano_corazon] Yo no vine a ver la isla. Vine a sentirla.
B [rie] ¿Y qué tal se siente?
A [siente_brisa] Como cuando te sale bien una canción.

# A=apasionado mesa
A [beso_chef] ¡Esta salsa! ¡Esta salsa merece un aplauso!
B [aplaude] Ya, ya lo aplaudí.
A [palmas_arriba] ¡Más fuerte! ¡Que oiga la cocina!

# A=apasionado pareja
A [mano_corazon] Si volviera a nacer, te volvería a buscar.
B [ladea] ¿Y si no me encuentras?
A [senala_alla] Vengo aquí y te espero. Tú siempre acabas en el mar.

# B=apasionado huespedes
A [mas_o_menos] A mí el atardecer, pues… bonito.
B [manos_cara] ¿¡Bonito!? ¡Es distinto todos los días y es gratis!
A [rie] Bueno, bueno. Precioso.
B [asiente] Así ya nos entendemos.

# A=apasionado equipo
A [recalca] Una cama bien tendida es un abrazo.
B [ladea] Nunca lo había pensado así.
A [mano_pecho] Por eso las tuyas quedan bien: las haces con cariño.

# A=apasionado B=formal
A [explica_ambas] ¡Hay que decir lo que uno siente!
B [se_acomoda_manga] Siento… que está muy agradable la temperatura.
A [carcajada] ¡Por algo se empieza!

# A=soñador B=curioso
A [mira_alla] ¿Y si del otro lado del mar hay alguien viendo para acá?
B [idea] ¡Le hacemos señas!
A [saluda_lejos] ¡Hola!
B [saluda_lejos] …¿Crees que contestó?
A [suspira] Estoy seguro.

# A=bromista B=formal mesa
A [susurra] ¿Cuál de los tres tenedores es para rascarse?
B [rie_tapado] El de en medio. Pero sólo en cenas de gala.
A [incredulo] ¡Hiciste un chiste!
B [shh] No lo divulgues.

# A=gruñón B=alegre
B [palmas_arriba] ¿Qué es lo que más te gusta de aquí?
A [resopla] Que no hay tráfico.
B [ladea] ¿Y lo segundo?
A [mira_alla] …Todo lo demás.

# A=cansado B=cansado
A [bosteza] ¿Vamos a la alberca?
B [bosteza] Vamos.
A [suspira] …
B [suspira] …Al rato.

# A=curioso B=reservado
A [se_inclina] ¿Qué lees?
B [mano_pecho] Una de detectives.
A [piensa] ¿Y ya sabes quién fue?
B [shh] El que menos habla. Siempre.

# A=entusiasta B=gruñón
A [foto_celular] ¡Foto! ¡Júntense!
B [resopla] Otra foto.
A [ven_aca] ¡La última!
B [mas_o_menos] Eso dijiste hace veinte fotos.

# A=nostálgico B=soñador tarde
A [suspira] Se acaba el día.
B [siente_brisa] No se acaba: se va a dormir.
A [asiente] Me gusta más así.
`;
