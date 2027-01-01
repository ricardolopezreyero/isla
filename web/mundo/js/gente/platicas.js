// RLR · Isla La Encantada — Ricardo López Reyero
// De qué platica la gente entre sí. Cada plática se escribe como un guion y aquí mismo se le pone cuándo queda bien.
//   # condiciones        todas tienen que cumplirse:
//                          lugar    playa · alberca · mesa · calle · spa · marina · mirador · jardin · lobby
//                          hora     manana · tarde · noche · dia (cuando no es de noche)
//                          quiénes  pareja · equipo (los dos trabajan aquí) · servicio (A trabaja aquí, B es huésped) · huespedes · tres
//                          oficio   limpieza · actividades (como servicio, pero sólo si A trabaja en eso)
//                          juego    voli · disco · ajedrez · domino · guitarra · picnic · pintura · foto · estrellas · cata · yoga · baile · castillo · conchas · atardecer
//                          manera   A=bromista · B=gruñón (están en platicas_caracter.js)
//   A [gesto] texto      quién habla, qué hace al decirlo (opcional; los nombres son los de gestos.js) y qué dice
// Se llena con la vida de cada quien: {A} su nombre · {B.bebida} {B.antojo} {B.gusto} {B.gusto2} {B.rincon} {B.oficio} {B.ciudad} {B.sueno} · {A:cansado/cansada} según sea él o ella.
// Se revisan todas (gestos que existan, huecos que se llenen) con:  node herramientas/pruebas/platicas.mjs
import { encanta } from './naturalidad.js';
import { GUION_CARACTER } from './platicas_caracter.js';
import { GUION_SERVICIO } from './platicas_servicio.js';

const GUION = `
# mesa
A [palmas_arriba] ¿Ya probaste algo rico?
B [enumera] {B.antojo}. Pídelo, de veras.
A [mano_pecho] Yo ando con antojo de {A.antojo}.
B [pulgar_arriba] Pedimos los dos y compartimos.

# huespedes
A [tu] ¿Y tú a qué te dedicas?
B [explica] Soy {B.oficio}.
A [no_me_digas] ¿En serio? Yo soy {A.oficio}.
B [rie] Pues entre los dos armamos algo.

# huespedes
A [palmas_arriba] ¿Cuál es tu lugar favorito de la isla?
B [senala_alla] Me quedo con {B.rincon}.
A [asiente] Tienes buen ojo.

# mesa huespedes
A [trae_vaso] Tomé {A.bebida} y me cambió el día.
B [mas_o_menos] Yo soy más de {B.bebida!}.
A [brinda] Pues salud.
B [brinda] ¡Salud!

# huespedes
A [mano_pecho] A mí me {A.gusto+}.
B [ladea] ¿En serio? A mí me {B.gusto+}.
A [explica_ambas] Hay que hacer las dos cosas antes de irnos.

# huespedes manana
A [palmas_arriba] ¿Cómo dormiste?
B [respira_hondo] Con el puro sonido del mar.
A [asiente] Es que aquí se descansa distinto.

# pareja calle
A [senala_alla] ¿Te acuerdas de la primera vez que vimos el volcán?
B [rie] Ibas tan {B:distraído/distraída} que casi te caes.
A [para_nada] ¡No me caí! Me agaché a ver una flor.
B [carcajada] Sí, claro. Una flor.

# pareja
A [mano_pecho] Gracias por traerme.
B [se_enternece] Si la idea fue tuya.
A [ladea] Pero tú hiciste las maletas.

# pareja tarde
A [senala_alla] Mira nada más ese cielo.
B [mira_arriba] No le tomes foto. Mejor velo conmigo.
A [asiente] Tienes razón.

# pareja noche
A [mira_arriba] ¿Y si nos quedamos un día más?
B [piensa] ¿Y el trabajo?
A [no_se] El trabajo no tiene este mar.
B [rie] Mañana hablo con recepción.

# pareja calle
A [recalca] Prometiste que hoy sí caminábamos hasta la marina.
B [mano_pecho] Y aquí voy, ¿no?
A [ve_reloj] A este paso llegamos para la cena.

# pareja manana
A [bosteza] ¿Qué hora es?
B [ve_reloj] Hora de desayunar.
A [pulgar_arriba] Entonces ya desperté.

# playa dia
A [senala_alla] ¿Ya te metiste al agua?
B [asi_de_grande] ¡Está tibia! Vi un pez de este tamaño.
A [mas_o_menos] Ajá, de ese tamaño.
B [poquito] Bueno… así.

# playa dia
A [se_abanica] Me puse bloqueador tres veces.
B [tu] ¿Y la espalda?
A [sorpresa] …La espalda.
B [carcajada] Mañana vas a parecer langosta.

# playa dia huespedes
A [te_cuento] Dicen que en la bahía hay tortugas.
B [sorpresa] ¿De veras?
A [recalca] Muy temprano, cuando no hay ruido.
B [pulgar_arriba] Mañana me despiertas.

# playa
A [respira_hondo] Escucha.
B [ladea] No oigo nada.
A [asiente] Exacto. Nada más el mar.

# playa huespedes
A [palmas_arriba] ¿Tú vives cerca del mar?
B [niega] En {B.ciudad}. Ni de lejos.
A [no_me_digas] Entonces aprovecha hasta el último minuto.
B [mano_pecho] Eso hago. Hasta soñé con olas.

# alberca dia
A [senala_alla] ¿Alberca o mar?
B [piensa] Alberca en la mañana, mar en la tarde.
A [aplaude] Eso es tener un plan de vida.

# alberca
A [te_cuento] El de la barra hace un trago que no está en la carta.
B [sorpresa] ¿Cómo se pide?
A [no_se] Le dices: «sorpréndeme».
B [frota] Ahorita vengo.

# alberca huespedes
A [explica] Vine a leer tres libros.
B [palmas_arriba] ¿Y cuántos llevas?
A [poquito] Media página.
B [carcajada] Vas muy bien.

# calle huespedes
A [senala_atras] ¿De dónde vienes?
B [senala_atras] De {B.rincon}. Se me fue la tarde.
A [asiente] Aquí las horas duran distinto.

# calle dia
A [mira_arriba] ¿Oíste ese pájaro?
B [mira_arriba] ¿Cuál? Son como veinte.
A [senala_alla] El que parece que se está riendo.
B [rie] De nosotros, seguro.

# calle huespedes
A [da_vueltas] Llevo dos vueltas buscando el spa.
B [senala_alla] Es para allá, siguiendo el camino.
A [reverencia] Me salvaste.
B [rie] A mí me pasó ayer.

# calle noche
A [mira_arriba] ¿Habías visto tantas estrellas?
B [niega] En {B.ciudad} se ven cuatro, y una es avión.
A [carcajada] ¡Igual que en mi casa!

# calle manana
A [respira_hondo] Huele a tierra mojada.
B [asiente] Y a café. Vente, es por aquí.
A [pulgar_arriba] Te sigo.

# jardin dia
A [senala_alla] ¿Cómo se llama esa flor?
B [no_se] Ni idea, pero quiero una en mi casa.
A [niega] Se te muere en una semana.
B [mano_pecho] Las plantas me quieren mucho, eh.

# spa
A [estira_cuello] Me acaban de dar un masaje.
B [ladea] ¿Y qué tal?
A [se_enternece] Creo que me quedé sin huesos.
B [ve_reloj] Voy en diez minutos. Ya quiero.

# spa manana
A [se_estira] Hoy aguanté el árbol casi un minuto.
B [aplaude] ¡Eso! Yo me caí dos veces.
A [mas_o_menos] Bueno, me detuve de la pared.
B [rie] También se vale.

# marina
A [senala_alla] Ese velero es una belleza.
B [asiente] Dan ganas de irse sin avisar.
A [te_cuento] Mañana sale uno a las nueve.
B [frota] Yo llevo el café.

# marina huespedes
A [palmas_arriba] ¿Tú te mareas en el barco?
B [para_nada] Para nada.
A [ladea] ¿Seguro?
B [poquito] Tantito. Pero me aguanto.

# mirador
A [senala_alla] Desde aquí se ve toda la isla.
B [sorpresa] Y pensar que esto era fuego.
A [asi_de_grande] Una montaña que salió del mar.
B [respira_hondo] Se siente uno chiquito.

# mirador huespedes
A [se_abanica] Subí caminando.
B [aplaude] ¡Qué valiente! Yo vine en carrito.
A [recalca] De bajada voy contigo.

# lobby
A [palmas_arriba] ¿Vas llegando o ya te vas?
B [celebra_poco] ¡Llegando!
A [mano_pecho] Qué envidia. Te falta lo mejor.

# lobby huespedes
A [mira_arriba] ¿Ya viste el techo?
B [mira_arriba] Llevo cinco minutos viéndolo.
A [rie] Yo por eso choqué con una maceta.

# lobby huespedes
A [enumera] Hoy: desayuno, playa, siesta y masaje.
B [ladea] ¿Y mañana?
A [enumera] Lo mismo, pero en otro orden.
B [aplaude] Eso es saber vivir.

# mesa noche
A [brinda_todos] Por este viaje.
B [brinda_todos] Y por el que sigue.
A [ladea] ¿Ya hay otro?
B [no_se] Siempre hay otro.

# mesa
A [come] Tienes que probar esto.
B [piensa] Mmm… ¿qué trae?
A [no_se] No sé, pero pide dos.
B [carcajada] Ya pedí tres.

# mesa huespedes
A [te_cuento] La receta de la salsa no la sueltan.
B [recalca] Yo le pregunté al chef.
A [sorpresa] ¿Y?
B [no_se] Me dijo: «amor». Y se fue.

# mesa noche huespedes
A [explica] Lo de que me {A.gusto+} tiene su historia.
B [ladea] A ver, cuéntamela.
A [da_vueltas] Es larga.
B [palmas_arriba] Es de noche y hay postre. Tenemos tiempo.

# mesa manana
A [toma_cafe] El primer café del día no se platica.
B [asiente_poco] …
A [respira_hondo] Ya. Buenos días.
B [rie] Buenos días.

# mesa pareja noche
A [tu] Te ves muy bien hoy.
B [se_enternece] Es la luz de las velas.
A [niega] No es la luz.

# mesa pareja
A [come] ¿Me das una probadita?
B [recalca] Dijiste que no tenías hambre.
A [mano_pecho] No tenía. Hasta que te sirvieron.
B [rie] Siempre haces lo mismo.

# mesa tres
A [enumera] A ver: ¿quién pidió postre?
B [mano_pecho] Yo no.
C [para_nada] Yo tampoco.
A [palmas_arriba] ¿Entonces por qué hay tres cucharas?

# mesa tres noche
A [brinda_todos] ¡Por los que vinieron!
B [brinda_todos] ¡Y por los que no quisieron!
C [brinda_todos] ¡Más para nosotros!

# tres huespedes
A [palmas_arriba] ¿Mañana qué hacemos?
B [senala_alla] Playa.
C [senala_atras] Selva.
A [no_se] Perfecto. Las dos, y a dormir.

# tres huespedes
A [te_cuento] ¿Saben quién canta bien aquí?
B [tu] ¿Tú?
C [carcajada] ¡Eso quiero verlo!
A [mano_pecho] Ríanse. Hoy en la fogata los callo.

# huespedes
A [mano_pecho] {A.sueno}.
B [asiente] Te entiendo perfecto.
A [respira_hondo] Por eso vine.

# huespedes
A [ve_celular] Me llegaron cuarenta correos.
B [para_nada] No los abras.
A [asiente] No los abrí.
B [aplaude] Así se hace.

# huespedes
A [palmas_arriba] ¿Tú sabes nadar bien?
B [mas_o_menos] Floto con mucha dignidad.
A [carcajada] Con eso basta.

# huespedes
A [ladea] ¿Eres de {B.ciudad}, verdad?
B [sorpresa] ¿Cómo supiste?
A [te_cuento] Lo dijiste ayer. Como seis veces.
B [rie] Es que la extraño poquito.

# huespedes
A [explica] De niño quería ser astronauta.
B [ladea] ¿Y qué pasó?
A [no_se] Me mareo en el elevador.
B [carcajada] Mejor aquí abajo.

# huespedes tarde
A [senala_alla] En un rato se mete el sol.
B [ve_reloj] Tenemos como media hora.
A [recalca] Corre por algo de tomar, yo aparto lugar.

# huespedes noche
A [bosteza] Ya me voy a dormir.
B [ladea] Eso dijiste hace una hora.
A [no_se] Es que se pone bueno.

# huespedes
A [mano_pecho] En mi casa todo es {A.gusto2}.
B [no_me_digas] ¡No me digas! Tengo un primo igual.
A [rie] Todos tienen un primo igual.

# huespedes noche
A [te_cuento] Hoy vi brillar el mar.
B [sorpresa] ¿Brillar cómo?
A [explica_ambas] Azul, cada vez que movía la mano.
B [frota] Llévame ahorita.

# servicio
A [reverencia] ¿Todo bien, {B}?
B [pulgar_arriba] Todo perfecto, gracias.
A [mano_pecho] Aquí ando, para lo que se ofrezca.

# servicio mesa
A [toma_nota] ¿Le traigo {B.bebida}, como ayer?
B [sorpresa] ¡Te acordaste!
A [mano_pecho] De eso se trata.

# servicio dia
A [senala_alla] Si le gusta caminar, vaya por ese sendero.
B [ladea] ¿Y qué hay?
A [te_cuento] Sombra, pájaros y casi nadie.
B [pulgar_arriba] Me convenciste.

# servicio playa dia
A [explica] Hoy el mar está tranquilo hasta las boyas.
B [asiente] ¿Y más allá?
A [para_nada] Más allá, nada más con chaleco.
B [pulgar_arriba] Entendido.

# servicio
B [palmas_arriba] ¿Tú vives aquí todo el año?
A [mano_pecho] Todo el año.
B [no_me_digas] ¿Y no te cansas del mar?
A [niega] ¿Usted se cansa de respirar?

# servicio mesa noche
A [pase_usted] Hoy el chef recomienda {B.antojo}.
B [frota] No se diga más.
A [asiente] Dos minutos y está en su mesa.

# servicio lobby
A [pase_usted] Bienvenido a la isla.
B [mira_arriba] Qué lugar…
A [asiente] Todos hacen esa cara. Nunca me canso de verla.

# equipo
A [ve_reloj] ¿A qué hora sales?
B [enumera] A las seis. ¿Y tú?
A [pulgar_arriba] Igual. ¿Un partido en la playa?
B [frota] Pero ahora sí jugamos en serio.

# equipo
A [te_cuento] El de la suite pidió su almohada de siempre.
B [ladea] ¿La de plumas?
A [asiente] Ya está en su cama.
B [aplaude] Eres un relojito.

# equipo manana
A [toma_nota] Hoy llegan catorce.
B [respira_hondo] Entonces, sonrisa y zapatos cómodos.
A [rie] Sobre todo los zapatos.

# equipo
A [estira_cuello] Caminé como diez kilómetros.
B [mano_pecho] Yo, doce. Y falta la tarde.
A [pulgar_arriba] Pero con esta vista.

# equipo mesa
A [recalca] Mesa cuatro celebra aniversario.
B [asiente] Ya le avisé al chef.
A [te_cuento] Que no se enteren.
B [asiente_poco] Ni una palabra.

# equipo jardin
A [senala_alla] Esa bugambilia ya agarró fuerza.
B [mano_pecho] Le platico todas las mañanas.
A [ladea] ¿Y te contesta?
B [senala_alla] Mírala.

# equipo noche
A [mira_arriba] Turno tranquilo.
B [para_nada] No lo digas, que se compone.
A [carcajada] Ya lo dije.

# voli
A [pulgar_arriba] ¡Buena esa!
B [rie] ¡Fue de suerte!
A [recalca] La suerte también cuenta.

# voli
A [palmas_arriba] ¿Eso fue adentro?
B [para_nada] ¡Afuera, por mucho!
A [poquito] Por esto.
B [rie] Repetimos.

# disco dia
A [saluda_lejos] ¡Va larga!
B [pulgar_arriba] ¡Mándala!

# ajedrez
A [piensa] Si muevo el caballo, me quedo sin dama.
B [no_se] Eso lo sabes tú.
A [recalca] Me quedo sin dama… y gano.

# ajedrez huespedes
A [te_cuento] Están repitiendo una partida famosa.
B [ladea] ¿Cuál?
A [asi_de_grande] La Inmortal, de 1851. Regala casi todo y gana.
B [sorpresa] Qué nervios.

# domino
A [pone_ficha] Cerrado a cincos.
B [sorpresa] ¿Otra vez?
A [no_se] Yo no reparto, nada más juego.
B [recalca] La próxima te toca con la de blancas.

# domino
A [piensa_jugada] Mmm…
B [ve_reloj] Se hace de noche, {A}.
A [recalca] El dominó es de paciencia.
B [carcajada] Y de pasar.

# domino tres
A [pone_ficha] ¡Y con ésta, dominé!
B [ni_modo_poco] No puede ser.
C [aplaude] ¡Eso, {A}!
B [recalca] La revancha. Ahorita mismo.

# guitarra
A [palmas_arriba] ¿Cuál se saben todos?
B [mano_pecho] Una de amor.
A [rie] Todas son de amor.

# guitarra noche
A [te_cuento] Esta la compuse yo.
B [sorpresa] ¿De veras?
A [poquito] Bueno, el final.

# guitarra
B [aplaude] ¡Otra!
A [mano_pecho] Me sé tres.
B [no_se] Repite, nadie se va a dar cuenta.

# picnic
A [tu] ¿Trajiste el pan?
B [sorpresa] ¿No lo traías tú?
A [senala_atras] …
B [carcajada] Fruta y queso, entonces. Mejor.

# picnic pareja
A [brinda] Por los planes que salen solos.
B [brinda] Y por ti, que sí trajiste las copas.

# pintura
A [ladea] ¿Eso es el mar?
B [mas_o_menos] Va a ser el mar.
A [asiente] El azul te quedó igualito.
B [mano_pecho] El azul lo puso él. Yo nada más copio.

# pintura
A [palmas_arriba] ¿Cómo sabes cuándo ya está?
B [piensa] Cuando me da miedo echarlo a perder.
A [asiente] Entonces ya está.

# foto tres
A [enumera] A la de tres: uno, dos…
B [para_nada] ¡Espera, cerré los ojos!
C [rie] Siempre cierras los ojos.
A [pulgar_arriba] Va otra. ¡Todos juntos!

# foto
A [tu] Más pegaditos, que no caben.
B [rie] ¿Así?
A [pulgar_arriba] ¡Ésa! Quedó preciosa.

# estrellas
A [senala_alla] Esa que no parpadea es un planeta.
B [mira_arriba] ¿Cómo sabes?
A [explica] Las estrellas tiemblan. Los planetas no.
B [sorpresa] Toda la vida sin saberlo.

# estrellas
A [tu] Asómate, está enfocado.
B [no_me_digas] ¡Se ven los cráteres!
A [asiente] Y ni siquiera es noche de luna llena.

# cata
A [explica] Primero se huele, sin prisa.
B [piensa] Huele a… ¿madera?
A [aplaude] ¡Muy bien! Y a cereza.
B [poquito] Yo iba a decir cereza.

# cata tres
A [enumera] Vista, nariz y boca. En ese orden.
B [bebe] Yo ya voy en la boca.
C [carcajada] ¡Siempre se adelanta!

# yoga manana
A [respira_hondo] Inhalen… y suelten los hombros.
B [respira_hondo] …
A [asiente] Eso. El mar ya está haciendo la mitad del trabajo.

# baile noche
A [palmas_arriba] ¿Bailas?
B [mas_o_menos] Tengo dos pies izquierdos.
A [frota] Yo dos derechos. Hacemos pareja.

# baile noche
A [da_vueltas] ¡Vuelta!
B [carcajada] ¡Avísame antes!

# castillo dia
A [recalca] Falta la torre de atrás.
B [senala_alla] Y un foso, por si sube la marea.
A [asiente] Va a subir la marea.
B [no_se] Por eso el foso.

# castillo dia
A [palmas_arriba] ¿Cuántos cuartos tiene?
B [piensa] Ochocientos. Como el hotel.
A [carcajada] Entonces nos falta arena.

# conchas dia
A [poquito] Encontré una así, casi transparente.
B [se_enternece] Guárdala. O déjala, para que la encuentre otro.
A [asiente] La dejo.

# atardecer tarde
A [senala_alla] Ahí va… ahí va…
B [asiente_poco] No parpadees.
A [respira_hondo] Se fue.
B [aplaude] Mañana hay otra función.

# atardecer tarde pareja
A [mano_pecho] ¿Pediste un deseo?
B [ladea] Eso es con las estrellas.
A [no_se] Yo por si acaso.
`;

// ── Se lee una vez ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
/** Otros nombres para gestos que ya existen. */
const APODOS = { frota: 'se_frota_manos', celebra_poco: 'pulgar_arriba', ni_modo_poco: 'no_se' };
export const PLATICAS = (GUION.trim() + '\n\n' + GUION_CARACTER.trim() + '\n\n' + GUION_SERVICIO.trim()).split(/\n\s*\n/).map((bloque, id) => {
  const [cabeza, ...renglones] = bloque.trim().split('\n');
  const lineas = renglones.map(l => { const m = /^([ABC]) (?:\[([\w:]+)\] )?(.+)$/.exec(l); if (!m) throw new Error('Plática mal escrita: ' + l); return { q: m[1].charCodeAt(0) - 65, gesto: m[2] ? APODOS[m[2]] || m[2] : null, texto: m[3] }; });
  return { id, pide: cabeza.replace(/^#\s*/, '').split(/\s+/), lineas };
});
const OFICIO = { limpieza: /camarista|ama de llaves|lavander|limpi|moz[oa]/, actividades: /gu[ií]a|instruct|entrenador|bi[oó]log|acu[aá]tic|deport/ };
const JUEGOS = new Set(['voli', 'disco', 'ajedrez', 'domino', 'guitarra', 'picnic', 'pintura', 'foto', 'estrellas', 'cata', 'yoga', 'baile', 'castillo', 'conchas', 'atardecer']);

const minus = t => t[0].toLowerCase() + t.slice(1), sinUn = t => t.replace(/^(un|una|unos|unas|el|la|los|las) /, '');
const DE = {      // cómo se dice cada dato dentro de una frase
  bebida: p => p.bebida, 'bebida!': p => sinUn(p.bebida), antojo: p => minus(p.antojo), rincon: p => p.rincon, oficio: p => p.oficio, ciudad: p => p.ciudad || p.origen,
  gusto: p => p.gustos[0], 'gusto+': p => encanta(p.gustos[0]), gusto2: p => p.gustos[1], sueno: p => (p.sueno1 || p.sueno).replace(/\.$/, ''),
};
/** Pone en el texto los nombres y la vida de quienes hablan. */
export function llena(texto, personas) {
  const t = texto.replace(/\{([ABC])(?:\.([\w+!-]+)|:([^/}]+)\/([^}]+))?\}/g, (_, q, dato, m, f) => { const p = personas[q.charCodeAt(0) - 65]; return dato ? DE[dato](p) : m ? (p.sexo === 'f' ? f : m) : p.nombre; });
  return t.replace(/^([¿¡]?)(\p{Ll})/u, (_, a, b) => a + b.toUpperCase());
}
/**
 * Escoge una plática para esas personas. `aqui`: { lugar, hora, juego, pareja } · `vez`: cambia cada vez, para no repetir.
 * Devuelve [{ q, gesto, texto }…] ya con sus nombres y lo suyo, o null.
 */
export function platicaPara(personas, aqui, vez) {
  const h = aqui.hora, noche = h >= 19.2 || h < 5, eq = personas.map(p => p.rol === 'equipo'), n = personas.length;
  const es = (q, como) => (personas[q]?.caracter || '').slice(0, 4) === como.slice(0, 4);
  const cumple = c => c[1] === '=' ? es(c.charCodeAt(0) - 65, c.slice(2)) : c === aqui.lugar || c === aqui.juego || (c === 'noche' ? noche : c === 'dia' ? !noche : c === 'manana' ? h >= 5 && h < 12 : c === 'tarde' ? h >= 16 && h < 19.8
    : c === 'pareja' ? !!aqui.pareja : c === 'equipo' ? eq[0] && eq[1] : c === 'servicio' ? eq[0] && !eq[1] : OFICIO[c] ? eq[0] && !eq[1] && OFICIO[c].test(personas[0].oficio.toLowerCase()) : c === 'huespedes' ? !eq[0] && !eq[1] : c === 'tres' ? n >= 3 : false);
  let buenas = PLATICAS.filter(p => p.pide.every(cumple)); if (!buenas.length) return null;
  const delOficio = buenas.filter(p => OFICIO[p.pide[0]]); if (delOficio.length) buenas = delOficio;
  const suyas = buenas.filter(p => p.pide.some(c => JUEGOS.has(c))), suModo = buenas.filter(p => p.pide.some(c => c[1] === '='));
  const de = suyas.length && vez % 4 ? suyas : suModo.length && vez % 2 ? suModo : buenas;                    // quien está jugando habla casi siempre del juego; y la mitad de las veces se le nota su manera de ser
  const p = de[(Math.imul(vez + 1, 0x9E3779B1) >>> 12) % de.length];                                         // revuelto: brincando de 5 en 5 había pláticas a las que nunca les tocaba
  return p.lineas.map(l => ({ q: l.q, gesto: l.gesto, texto: llena(l.texto, personas) }));
}

// ── Qué hacen las manos con lo que uno va diciendo (para cuando se platica con el visitante) ─────────────────────────────────────────
const SEÑAS = [
  [/\b(jaja|chiste|risa|broma)/i, ['rie', 'carcajada']], [/\bsalud\b|brind/i, ['brinda_todos']], [/\b(hola|buen[oa]s (d[ií]as|tardes|noches)|bienvenid)/i, ['saluda', 'reverencia']], [/\b(adi[oó]s|nos vemos|hasta (luego|pronto)|cu[ií]date)/i, ['saluda', 'manda_beso']],
  [/no (s[eé]|tengo idea)|qui[eé]n sabe/i, ['no_se']], [/te cuento|entre nosotros|un secreto|f[ií]jate/i, ['te_cuento']], [/derecho|hacia|por ah[ií]|all[aá]|all[ií]|camino a|sendero|queda (cerca|lejos)/i, ['senala_alla']],
  [/enorme|grand[ií]sim|gigante|inmens|kil[oó]metro/i, ['asi_de_grande']], [/poquito|tantito|chiquit|un ratito|cerquita/i, ['poquito']], [/primero.*(luego|despu[eé]s)|\b(dos|tres|cuatro) (cosas|veces|d[ií]as)/i, ['enumera']],
  [/m[aá]s o menos|depende|a veces|quiz[aá]/i, ['mas_o_menos']], [/\b(nunca|jam[aá]s|para nada|ni loc)/i, ['para_nada']], [/gracias|me encanta|mi (familia|hij|mam[aá]|pap[aá]|espos|casa)|coraz[oó]n|extra[nñ]o/i, ['mano_pecho', 'se_enternece']],
  [/^(s[ií]|claro|va|por supuesto|con gusto|perfecto|listo|[oó]rale)\b/i, ['pulgar_arriba', 'asiente']], [/pase|adelante|por aqu[ií]/i, ['pase_usted']], [/recuerd|cuando era|hace (a[nñ]os|tiempo)|ayer/i, ['senala_atras', 'da_vueltas']], [/\?\s*$/, ['palmas_arriba', 'tu', 'ladea']],
];
const SUELTOS = ['explica', 'explica_ambas', 'recalca', 'da_vueltas', 'explica', 'mano_pecho'];
/** El gesto que va con una frase. `vez` hace que dos frases iguales no se muevan igual. */
export function gestoDe(texto, vez = 0) { for (const [re, g] of SEÑAS) if (re.test(texto)) return g[vez % g.length]; return SUELTOS[(texto.length + vez) % SUELTOS.length]; }
