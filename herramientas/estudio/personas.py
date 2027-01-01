# RLR · Isla La Encantada — Ricardo López Reyero
# Los 1,450 habitantes de la isla: ni uno más. Cada uno con nombre, origen, oficio, historia, carácter,
# ánimo de hoy, gustos, manera de hablar, voz y avatar (colores de su ropa + estatura).
# Escribe web/mundo/datos/personas.json. Es determinista: la misma semilla da la misma gente.
#
#   python3 herramientas/estudio/personas.py
import json, random
from pathlib import Path

_RLR = "Ricardo López Reyero"
TOTAL = 1450            # visitantes + equipo (el dueño pidió servicio de gran hotel: más de 500 de equipo)
VILLAS = 80             # cada villa tiene 3 personas del equipo asignadas (mayordomía, camarista y chef o jardinero)
RAIZ = Path(__file__).resolve().parent.parent.parent
SALIDA = RAIZ / "web/mundo/datos/personas.json"
MENU = json.loads((RAIZ / "web/mundo/datos/menu.json").read_text("utf-8"))
R = random.Random(20261228)
HOMBRES = 0.5           # qué parte de los visitantes y del equipo son hombres (el Avatar tiene 50 cuerpos de cada uno para visitas y 50 para el equipo)
PRIMEROS = 18           # los que ya eran hombres cuando el Avatar sólo tenía uno: siguen siendo los mismos

# ── Nombres ──────────────────────────────────────────────────────────────────────────────────
N_F = """Mariana Valeria Ximena Regina Fernanda Camila Sofía Renata Daniela Paulina Andrea Natalia Isabela Lucía Victoria
Alejandra Gabriela Carolina Montserrat Elena Julieta Ana Paula Jimena Romina Constanza Florencia Antonia Emilia Abril Aitana
Miranda Ivanna Bárbara Karla Mónica Lorena Patricia Adriana Verónica Claudia Leticia Rocío Marisol Itzel Citlali Yaretzi Frida
Dulce Estefanía Melissa Brenda Nadia Paola Tania Sara Laura Diana Marcela Cecilia Fabiola Liliana Ariadna Ingrid Samantha
Rebeca Lizeth Maribel Susana Alicia Beatriz Carmen Inés Irene Marta Nuria Olga Pilar Raquel Teresa Catalina Macarena Amaia
Luciana Martina Agustina Milagros Guadalupe Esperanza Azucena Perla Jazmín Violeta Noemí Araceli Graciela Silvia Norma Miriam""".split()
N_M = """Santiago Mateo Sebastián Emiliano Diego Leonardo Rodrigo Alejandro Daniel Andrés Fernando Ricardo Eduardo Javier Carlos
Luis Miguel Ángel José Juan Pablo Francisco Antonio Manuel Rafael Arturo Héctor Sergio Raúl Óscar Iván Hugo Víctor Mario Jorge
Gerardo Enrique Alberto Roberto Armando Ernesto Guillermo Gustavo Ignacio Joaquín Julián Lorenzo Marcos Mauricio Nicolás Octavio
Patricio Ramiro Rubén Salvador Tomás Ulises Vicente Adrián Bruno César Damián Esteban Fabián Gael Ian Jesús Kevin Leonel
Maximiliano Néstor Omar Pedro Quetzal Rogelio Saúl Tadeo Uriel Valentín Xavier Yahir Emilio Benjamín Agustín Bautista Facundo
Gonzalo Álvaro Íñigo Jaime Gabriel Cristian Erick Edgar Israel Josué Abraham Isaac Elías Samuel David Aarón Moisés Felipe Renato""".split()
APELLIDOS = """García Hernández López Martínez González Rodríguez Pérez Sánchez Ramírez Flores Torres Rivera Gómez Díaz Cruz
Morales Reyes Gutiérrez Ortiz Ruiz Álvarez Castillo Mendoza Vázquez Romero Herrera Medina Aguilar Vargas Castro Guzmán Muñoz
Salazar Rojas Delgado Contreras Ortega Guerrero Estrada Luna Juárez Domínguez Ramos Navarro Cortés Santiago Soto Cervantes
Ibarra Campos Vega Silva Carrillo Fuentes Cabrera Núñez Ríos Mejía Acosta Sandoval Lara Peña Valdez Cárdenas Márquez León
Espinoza Robles Arce Zamora Trejo Villarreal Garza Treviño Elizondo Cantú Leal Montemayor Zambrano Madero Reyero Barragán
Ochoa Camacho Bravo Rangel Pacheco Solís Miranda Palacios Villanueva Escobar Beltrán Quintero Bustamante Arriaga Galindo
Zúñiga Uribe Tovar Rosales Paredes Olvera Nava Lozano Huerta Figueroa Esquivel Duarte Corona Calderón Benítez Ávila Aranda
Aldama Alcocer Barrera Bernal Cervantes Dávila Echeverría Franco Gallardo Iglesias Jáuregui Lizárraga Macías Noriega Ordóñez""".split()

# Otros países: (país, gentilicio m/f, peso, ciudades, nombres f, nombres m, apellidos, cómo habla, muletillas)
MUNDO = [
    ("Estados Unidos", ("estadounidense", "estadounidense"), 13, "Austin|San Diego|Nueva York|Chicago|Miami|Denver|Seattle|Los Ángeles|Houston|Boston",
     "Emily Hannah Madison Olivia Chloe Ashley Megan Lauren Rachel Claire Natalie Brooke Savannah Grace Zoe", "Ethan Jacob Tyler Mason Logan Ryan Connor Austin Blake Hunter Cole Wyatt Dylan Owen Chase",
     "Miller Johnson Anderson Thompson Walker Bennett Carter Hayes Brooks Foster Sullivan Reed Parker Collins Murphy", "español aprendido, con acento estadounidense", ["you know", "oh, wow", "¿cómo se dice?", "totalmente"]),
    ("Canadá", ("canadiense", "canadiense"), 4, "Vancouver|Toronto|Montreal|Calgary|Quebec",
     "Chloé Audrey Élodie Maya Sophie Amélie", "Liam Noah Félix Étienne Nathan Olivier", "Tremblay Gagnon Roy Bouchard Fortin Campbell Fraser", "español con acento canadiense", ["eh", "disculpa", "qué lindo"]),
    ("España", ("español", "española"), 6, "Madrid|Barcelona|Sevilla|Valencia|Bilbao|San Sebastián|Málaga",
     "Lucía Carmen Paula Alba Nerea Irene Marta Laia Ainhoa Rocío", "Álvaro Pablo Hugo Marcos Íker Sergio Jorge Adrià Gonzalo Rubén", "García Fernández Ruiz Moreno Jiménez Serrano Molina Blanco Iglesias Ortega Vidal Pascual", "español de España", ["vale", "qué guay", "hombre", "en plan"]),
    ("Argentina", ("argentino", "argentina"), 4, "Buenos Aires|Córdoba|Rosario|Mendoza|Bariloche",
     "Martina Valentina Julieta Agustina Milagros Camila Delfina Josefina", "Thiago Bautista Joaquín Facundo Lautaro Franco Nicolás Tomás", "Fernández Rodríguez Gómez Díaz Álvarez Romero Sosa Benítez Acosta Medina", "español rioplatense", ["che", "viste", "re", "mirá"]),
    ("Colombia", ("colombiano", "colombiana"), 4, "Medellín|Bogotá|Cartagena|Cali|Barranquilla",
     "Valentina Mariana Laura Daniela Manuela Sara Isabella Juliana", "Santiago Samuel Juan Andrés Mateo Felipe Camilo Julián", "Restrepo Jaramillo Vélez Londoño Ospina Cardona Zapata Arango Mejía Giraldo", "español colombiano", ["pues", "qué chévere", "listo", "de una"]),
    ("Chile", ("chileno", "chilena"), 2, "Santiago de Chile|Valparaíso|Viña del Mar|Concepción",
     "Catalina Antonia Javiera Francisca Constanza Isidora", "Benjamín Vicente Martín Agustín Cristóbal Maximiliano", "González Muñoz Rojas Díaz Soto Contreras Sepúlveda Fuentes", "español chileno", ["po", "¿cachái?", "bacán", "al tiro"]),
    ("Perú", ("peruano", "peruana"), 2, "Lima|Arequipa|Cusco|Trujillo",
     "Camila Luciana Ariana Valeria Micaela Fátima", "Sebastián Thiago Rodrigo Gael Piero Alonso", "Quispe Flores Vargas Mendoza Chávez Salazar Paredes Huamán", "español peruano", ["pues", "qué bacán", "oe", "ya"]),
    ("Brasil", ("brasileño", "brasileña"), 3, "São Paulo|Río de Janeiro|Florianópolis|Salvador|Curitiba",
     "Beatriz Larissa Juliana Fernanda Letícia Camila Bruna Thaís", "Rafael Lucas Gustavo Thiago Bruno Leonardo Caio Vinícius", "Silva Santos Oliveira Souza Pereira Almeida Carvalho Ribeiro", "español con acento brasileño", ["né", "nossa", "tudo bem", "¿sabes?"]),
    ("Francia", ("francés", "francesa"), 3, "París|Lyon|Burdeos|Marsella|Niza",
     "Camille Léa Manon Chloé Inès Margaux Juliette", "Hugo Louis Jules Théo Antoine Clément Baptiste", "Martin Bernard Dubois Laurent Moreau Fontaine Rousseau Lefèvre", "español con acento francés", ["oh là là", "voilà", "¿cómo se dice?", "bon"]),
    ("Italia", ("italiano", "italiana"), 3, "Milán|Roma|Florencia|Nápoles|Turín|Bolonia",
     "Giulia Chiara Francesca Martina Alessia Sofia Elisa", "Lorenzo Matteo Luca Alessandro Marco Davide Federico", "Rossi Ferrari Bianchi Romano Colombo Ricci Marino Greco Conti", "español con acento italiano", ["allora", "ecco", "mamma mia", "bellissimo"]),
    ("Alemania", ("alemán", "alemana"), 2, "Múnich|Berlín|Hamburgo|Fráncfort",
     "Hannah Lena Marie Johanna Clara Greta", "Lukas Felix Jonas Maximilian Paul Moritz", "Müller Schneider Fischer Weber Wagner Becker Hoffmann", "español muy correcto, con acento alemán", ["genau", "ja", "interesante", "exacto"]),
    ("Reino Unido", ("británico", "británica"), 2, "Londres|Mánchester|Edimburgo|Bristol",
     "Charlotte Amelia Isla Poppy Freya Imogen", "Oliver Harry George Alfie Hugo Rupert", "Smith Taylor Davies Evans Wright Hughes Clarke Turner", "español con acento británico", ["lovely", "brilliant", "perdona", "right"]),
    ("Japón", ("japonés", "japonesa"), 2, "Tokio|Osaka|Kioto|Fukuoka",
     "Yui Aoi Hina Sakura Mei Rin", "Haruto Ren Sota Yuto Kaito Riku", "Sato Suzuki Takahashi Tanaka Watanabe Ito Nakamura Kobayashi", "español pausado, con acento japonés", ["ah, sí", "qué interesante", "disculpe", "mmm"]),
    ("Corea del Sur", ("coreano", "coreana"), 1, "Seúl|Busan",
     "Ji-woo Seo-yeon Ha-eun Min-seo", "Min-jun Seo-jun Do-yun Ji-ho", "Kim Lee Park Choi Jung Kang", "español con acento coreano", ["ah", "de verdad", "wow", "sí, sí"]),
    ("Australia", ("australiano", "australiana"), 1, "Sídney|Melbourne|Byron Bay|Perth",
     "Matilda Ruby Evie Willow", "Jack Lachlan Cooper Archie", "Kelly Wilson Mitchell Campbell Ryan", "español con acento australiano", ["no worries", "qué bueno", "mate", "genial"]),
    ("Países Bajos", ("neerlandés", "neerlandesa"), 1, "Ámsterdam|Róterdam|Utrecht",
     "Sanne Lotte Fenna Noor", "Daan Sem Lars Bram", "De Vries Jansen Bakker Visser Smit", "español con acento neerlandés", ["ja", "precies", "qué bonito", "exacto"]),
    ("Líbano", ("libanés", "libanesa"), 1, "Beirut|Biblos",
     "Layla Nour Yasmine Rania", "Karim Omar Ziad Nabil", "Haddad Khoury Nassar Saad Aoun", "español fluido, con acento libanés", ["yalla", "habibi", "claro", "mira"]),
]
MX_CIUDADES = """Torreón|Monterrey|Guadalajara|Ciudad de México|Mérida|Puebla|Querétaro|San Luis Potosí|León|Chihuahua|Hermosillo|La Paz|
Los Cabos|Tijuana|Mazatlán|Culiacán|Saltillo|Aguascalientes|Morelia|Oaxaca|Veracruz|Xalapa|Cancún|Tulum|Villahermosa|Tampico|Durango|
Zacatecas|San Miguel de Allende|Cuernavaca|Toluca|Puerto Vallarta|Colima|Tepic|Campeche|Gómez Palacio|San Pedro Garza García|Ensenada|Guanajuato|Valle de Bravo""".replace("\n", "").split("|")
MX_MULETILLAS = ["fíjate que", "la verdad", "qué padre", "órale", "híjole", "no manches", "¿a poco?", "ándale", "mira", "te cuento", "qué rico", "sale", "con todo gusto", "de plano", "ya ves"]
NORTE = {"Torreón", "Monterrey", "Chihuahua", "Hermosillo", "Saltillo", "Gómez Palacio", "San Pedro Garza García", "Durango", "Culiacán", "Tijuana", "Tampico"}

# ── Oficios de los visitantes: (él, ella, edad mínima, peso, lo suyo, anécdotas) ──────────────
O = lambda m, f, edad, peso, suyo, *anec: dict(m=m, f=f, edad=edad, peso=peso, suyo=suyo, anec=anec)
OFICIOS = [
    O("médico cirujano", "médica cirujana", 32, 3, "opera en un hospital de {ciudad}", "Lleva la cuenta de sus cirugías en una libreta que nunca enseña", "Dice que lo más difícil de operar es esperar después"),
    O("doctor de urgencias", "doctora de urgencias", 30, 3, "trabaja en la sala de urgencias de un hospital de {ciudad}", "Duerme en cualquier lado en diez segundos, herencia de las guardias", "Una vez atendió un parto en un elevador"),
    O("cardiólogo", "cardióloga", 34, 2, "cuida corazones en {ciudad}", "Corre diez kilómetros cada mañana para predicar con el ejemplo", "Oye el corazón de la gente antes de oír lo que dicen"),
    O("pediatra", "pediatra", 30, 2, "atiende niños en su consultorio de {ciudad}", "Tiene el consultorio lleno de dibujos que le regalan sus pacientes", "Sabe hacer animales con globos, y lo presume"),
    O("enfermero", "enfermera", 25, 4, "trabaja en terapia intensiva en un hospital de {ciudad}", "Ahorró tres años de turnos dobles para este viaje", "Aprendió a leer a la gente con sólo verla caminar"),
    O("paramédico", "paramédica", 25, 2, "anda en ambulancia por las calles de {ciudad}", "No puede oír una sirena sin voltear", "Lleva un torniquete en la maleta, por si acaso"),
    O("dentista", "dentista", 28, 2, "tiene su clínica dental en {ciudad}", "No puede evitar fijarse en la sonrisa de todos", "Colecciona caricaturas de dentistas"),
    O("veterinario", "veterinaria", 27, 2, "cura animales en {ciudad}", "En su casa viven cuatro perros rescatados y un gato que manda", "Aquí anda viendo a los pájaros con ojo clínico"),
    O("psicólogo", "psicóloga", 28, 2, "da terapia en {ciudad}", "Jura que en vacaciones no analiza a nadie; casi nunca lo cumple", "Escucha mucho más de lo que habla"),
    O("fisioterapeuta", "fisioterapeuta", 26, 1, "rehabilita deportistas en {ciudad}", "Corrige la postura de sus amigos sin que se lo pidan", "Trabajó con un equipo de futbol profesional"),
    O("nutriólogo", "nutrióloga", 26, 1, "tiene su consulta de nutrición en {ciudad}", "Aquí se dio permiso de pedir postre todos los días", "Lee las etiquetas de todo, por deformación profesional"),
    O("policía", "policía", 26, 3, "trabaja en la policía de {ciudad}", "Se sienta siempre viendo a la puerta, por costumbre", "Es su primer descanso largo desde que entró al servicio"),
    O("detective", "detective", 30, 1, "investiga fraudes en {ciudad}", "Nota todo: quién llega, quién se va, quién miente", "Dice que este viaje es puro descanso, pero sigue haciendo preguntas"),
    O("bombero", "bombera", 25, 2, "pertenece a la estación central de bomberos de {ciudad}", "Sus compañeros juntaron dinero para regalarle este viaje", "Cocina para veinte porque en la estación le toca la cena"),
    O("militar retirado", "militar retirada", 45, 1, "sirvió veinticinco años y ahora vive en {ciudad}", "Se levanta a las cinco aunque nadie se lo pida", "Tiende la cama del hotel antes de que llegue la camarista"),
    O("piloto aviador", "piloto aviadora", 30, 2, "vuela rutas largas desde {ciudad}", "Ha visto amanecer desde la cabina más veces de las que recuerda", "Lo primero que vio de la isla fue la pista: le pareció preciosa"),
    O("sobrecargo", "sobrecargo", 24, 1, "vuela por medio mundo con base en {ciudad}", "Conoce cuarenta países y dice que ninguno huele como este", "Duerme con antifaz hasta en la playa"),
    O("capitán de barco", "capitana de barco", 38, 1, "manda un carguero que sale de {ciudad}", "En tierra firme camina como si todavía se moviera el piso", "Lee el cielo mejor que cualquier aplicación"),
    O("abogado", "abogada", 28, 4, "litiga en un despacho de {ciudad}", "Prometió no abrir el correo en una semana; lleva tres días cumpliéndolo", "Discute por deporte, y lo sabe"),
    O("juez", "jueza", 45, 1, "lleva un juzgado en {ciudad}", "Aquí nadie le dice «su señoría» y le encanta", "Piensa las cosas dos veces antes de decirlas"),
    O("notario", "notaria", 40, 1, "tiene su notaría en {ciudad}", "Lee la letra chiquita hasta del menú", "Heredó la notaría de su padre y la firma de su abuelo"),
    O("arquitecto", "arquitecta", 28, 3, "diseña casas en {ciudad}", "Anda tocando los muros y viendo cómo resolvieron las palapas", "Dibuja en las servilletas, siempre"),
    O("ingeniero civil", "ingeniera civil", 27, 3, "construye puentes y carreteras por {ciudad}", "Le fascina la calzada que une la pista con la isla", "Calcula todo en la cabeza, hasta la propina"),
    O("ingeniero en software", "ingeniera en software", 24, 4, "programa para una empresa de tecnología desde {ciudad}", "Trajo la laptop «por si acaso» y no la ha abierto", "Explica cualquier cosa con analogías de videojuegos"),
    O("científico de datos", "científica de datos", 26, 2, "trabaja con inteligencia artificial en {ciudad}", "Le da risa platicar de máquinas que hablan estando en una isla", "Hace gráficas hasta de sus vacaciones"),
    O("empresario restaurantero", "empresaria restaurantera", 32, 2, "tiene tres restaurantes en {ciudad}", "Prueba todo y critica con cariño", "Empezó vendiendo tacos afuera de su casa"),
    O("empresario", "empresaria", 30, 4, "dirige la empresa de su familia en {ciudad}", "Vino a pensar una decisión grande lejos del ruido", "Contesta el teléfono una vez al día, a las seis"),
    O("inversionista", "inversionista", 35, 2, "invierte en empresas jóvenes desde {ciudad}", "Vendió su primera empresa a los treinta", "Pregunta a todos a qué se dedican, por si hay negocio"),
    O("corredor de bolsa", "corredora de bolsa", 27, 1, "trabaja en una casa de bolsa de {ciudad}", "Sin señal de celular descubrió que le tiembla menos el ojo", "Apuesta por todo, hasta por qué ola es más grande"),
    O("contador", "contadora", 26, 3, "lleva las cuentas de medio {ciudad}", "Abril es su infierno; diciembre, su premio", "Divide la cuenta al centavo, sin calculadora"),
    O("agente inmobiliario", "agente inmobiliaria", 27, 2, "vende casas en {ciudad}", "Ya le puso precio mental a todas las villas", "Recuerda las caras y los nombres de todo el mundo"),
    O("hotelero", "hotelera", 34, 1, "tiene un hotel boutique en {ciudad}", "Viene a espiar con admiración cómo lo hacen aquí", "Dobla las toallas del baño sin darse cuenta"),
    O("ganadero", "ganadera", 30, 2, "tiene rancho cerca de {ciudad}", "Extraña a sus caballos más de lo que confiesa", "Es la primera vez que ve el mar en cinco años"),
    O("agricultor", "agricultora", 28, 2, "siembra nogal y melón cerca de {ciudad}", "Mira el cielo cada mañana para ver si va a llover, aunque aquí no le toque", "Regala nueces a quien se deje"),
    O("vinicultor", "vinicultora", 32, 1, "hace vino cerca de {ciudad}", "Trajo dos botellas de su cosecha para compartir", "Huele la copa antes de saludar"),
    O("chef", "chef", 27, 2, "cocina en su propio restaurante de {ciudad}", "En vacaciones sólo quiere que le cocinen", "Tiene una cicatriz por cada platillo que domina"),
    O("sommelier", "sommelier", 27, 1, "arma cartas de vino en {ciudad}", "Describe a las personas como si fueran vinos", "Aquí está probando los mezcales uno por uno"),
    O("maestro de primaria", "maestra de primaria", 25, 3, "da clases a cuarto grado en {ciudad}", "Sus alumnos le pidieron fotos de peces", "Tiene una paciencia que no se le acaba"),
    O("profesor universitario", "profesora universitaria", 32, 2, "da clases de historia en la universidad de {ciudad}", "Sabe la historia de todo, hasta de las islas volcánicas", "Habla como si siempre hubiera un pizarrón atrás"),
    O("investigador", "investigadora", 30, 1, "investiga en un laboratorio de {ciudad}", "Vino a un congreso y decidió quedarse cuatro días más", "Se le ocurren las mejores ideas en la regadera"),
    O("biólogo marino", "bióloga marina", 27, 2, "estudia arrecifes desde {ciudad}", "Se sabe el nombre de cada pez de la bahía", "Bucea desde los doce años"),
    O("astrónomo", "astrónoma", 30, 1, "trabaja en un observatorio cerca de {ciudad}", "Dice que el cielo de esta isla es de los más limpios que ha visto", "De noche anda nombrando estrellas a quien se deje"),
    O("geólogo", "geóloga", 28, 1, "estudia volcanes desde {ciudad}", "No puede creer que lo dejen subir al cráter", "Trae piedritas en todos los bolsillos"),
    O("periodista", "periodista", 26, 2, "escribe para un diario de {ciudad}", "Viene a escribir una crónica de viaje, o eso dice", "Pregunta mucho y apunta poco: tiene buena memoria"),
    O("escritor", "escritora", 30, 2, "escribe novelas en {ciudad}", "Vino a terminar el último capítulo", "Le pone nombre y pasado a la gente que ve pasar"),
    O("editor", "editora", 30, 1, "dirige una editorial pequeña en {ciudad}", "Trajo cinco manuscritos y ha leído medio", "Corrige los menús mentalmente"),
    O("fotógrafo", "fotógrafa", 25, 2, "hace fotografía de bodas y de viaje desde {ciudad}", "Persigue la hora dorada como si le fuera la vida", "Ve la luz antes que las cosas"),
    O("cineasta", "cineasta", 30, 1, "dirige documentales desde {ciudad}", "Anda buscando locaciones sin decirle a nadie", "Encuadra con las manos cuando algo le gusta"),
    O("actor", "actriz", 25, 2, "hace teatro y series en {ciudad}", "Aquí nadie le pide fotos y lo agradece", "Imita a cualquiera a los cinco minutos de conocerlo"),
    O("músico", "música", 25, 2, "toca el piano en {ciudad}", "Tamborilea melodías en la mesa sin darse cuenta", "Está componiendo algo que suena a mar"),
    O("cantante", "cantante", 25, 1, "canta en bares y bodas de {ciudad}", "Tararea todo el día", "Una noche de éstas se va a animar en el bar de la playa"),
    O("DJ", "DJ", 24, 1, "pone música en festivales, con base en {ciudad}", "Duerme de día y vive de noche, hasta en vacaciones", "Trae audífonos colgados aunque no suenen"),
    O("bailarín", "bailarina", 24, 1, "baila en una compañía de danza de {ciudad}", "Camina como si hubiera música", "Estira en la playa cada mañana"),
    O("pintor", "pintora", 28, 1, "pinta al óleo en su taller de {ciudad}", "Trajo acuarelas y lleva once atardeceres", "Ve colores donde los demás ven agua"),
    O("diseñador de modas", "diseñadora de modas", 26, 2, "tiene su marca de ropa en {ciudad}", "Se fija en las telas de todos", "La próxima colección ya tiene los colores de esta isla"),
    O("diseñador gráfico", "diseñadora gráfica", 24, 2, "diseña marcas desde {ciudad}", "Le toma fotos a los letreros que le gustan", "Sufre con las tipografías feas"),
    O("joyero", "joyera", 30, 1, "hace joyería de plata en {ciudad}", "Lleva puesto lo que diseña", "Anda juntando conchas para una colección nueva"),
    O("publicista", "publicista", 26, 2, "dirige campañas en una agencia de {ciudad}", "Le pone eslogan a todo lo que ve", "Vino a desconectarse después de un lanzamiento brutal"),
    O("locutor de radio", "locutora de radio", 28, 1, "tiene un programa matutino en {ciudad}", "Tiene una voz que la gente reconoce sin ver", "Narra lo que pasa a su alrededor, medio en broma"),
    O("tenista", "tenista", 24, 1, "jugó el circuito profesional y entrena en {ciudad}", "No sabe perder ni en dominó", "Busca con quién pelotear en las mañanas"),
    O("futbolista retirado", "futbolista retirada", 33, 1, "jugó en primera división y vive en {ciudad}", "Todavía patea todo lo que rueda", "Cuenta la final que perdió como si fuera ayer"),
    O("surfista", "surfista", 24, 1, "da clases de surf cerca de {ciudad}", "Lee las olas como otros leen el periódico", "Tiene el pelo quemado por el sol de quince veranos"),
    O("entrenador personal", "entrenadora personal", 25, 2, "tiene un gimnasio en {ciudad}", "Hace sentadillas mientras espera el café", "Motiva a los desconocidos, no lo puede evitar"),
    O("maratonista", "maratonista", 26, 1, "corre maratones y trabaja en un banco de {ciudad}", "Ya le dio la vuelta corriendo a media isla", "Lleva la cuenta de sus kilómetros desde 2015"),
    O("instructor de buceo", "instructora de buceo", 25, 1, "enseña a bucear en {ciudad}", "Vino de vacaciones… a bucear", "Bajo el agua es otra persona: callada y feliz"),
    O("farmacéutico", "farmacéutica", 27, 1, "tiene una farmacia de barrio en {ciudad}", "Trae remedio para todo en el neceser", "Conoce a medio barrio por su nombre"),
    O("carpintero ebanista", "carpintera ebanista", 30, 1, "hace muebles a mano en {ciudad}", "Toca la madera de las mesas y adivina de qué árbol es", "Su taller huele a cedro"),
    O("mecánico de aviación", "mecánica de aviación", 27, 1, "revisa aviones en el aeropuerto de {ciudad}", "Fue a saludar a los mecánicos de la pista", "Reconoce un motor por el ruido"),
    O("diplomático", "diplomática", 34, 1, "ha vivido en seis países y ahora en {ciudad}", "Sabe decir «salud» en doce idiomas", "Nunca dice que no: dice «lo vemos»"),
    O("traductor", "traductora", 26, 1, "traduce libros desde {ciudad}", "Se le cruzan los idiomas cuando se emociona", "Colecciona palabras que no tienen traducción"),
    O("florista", "florista", 25, 1, "tiene una florería en {ciudad}", "Se sabe el nombre de cada flor del jardín", "Anda oliendo todo"),
    O("panadero", "panadera", 26, 1, "tiene una panadería en {ciudad}", "Se despierta a las cuatro aunque no quiera", "Opina, con respeto, del pan del desayuno"),
    O("estilista", "estilista", 24, 1, "tiene su salón en {ciudad}", "Te arregla el fleco mientras platican", "Sabe los secretos de medio {ciudad}"),
    O("coleccionista de arte", "coleccionista de arte", 38, 1, "tiene una galería en {ciudad}", "Compra por corazonada", "Dice que esta isla es una pieza en sí misma"),
    O("productor de mezcal", "productora de mezcal", 30, 1, "hace mezcal con su familia cerca de {ciudad}", "Trae una botella sin etiqueta que es una maravilla", "Habla del agave como de un pariente"),
    O("estudiante de maestría", "estudiante de maestría", 24, 2, "estudia una maestría en {ciudad}", "Sus papás le regalaron el viaje por titularse", "Subraya los libros hasta en la alberca"),
    O("jubilado", "jubilada", 58, 2, "se retiró hace poco y vive en {ciudad}", "Trabajó treinta y cinco años y ahora no usa reloj", "Tiene todo el tiempo del mundo y lo presume"),
]

# Lo que cada quien del equipo le ofrece al visitante, dicho por él o ella
DATOS = {'concierge': 'Lo que necesites, dímelo: consigo mesa, lancha o hasta mariachi en veinte minutos',
         'recepcionista': 'Cualquier cosa de tu habitación o de tu villa, aquí te la resuelvo',
         'mayordomo de villas (antes)': 'Si me dices cómo te gusta el café, mañana lo tienes así en tu terraza',
         'botones': 'Si quieres, te llevo en el carrito: me sé todos los atajos',
         'mesero': 'Dime qué se te antoja y te recomiendo algo: nunca fallo',
         'capitán de meseros': 'Si quieres la mejor mesa para el atardecer, pídemela con tiempo y te la guardo',
         'sommelier de la isla': 'Tengo un tinto de Parras que no está en la carta; pregúntame por él',
         'chef ejecutivo': 'Si pides mi platillo favorito, salgo a tu mesa a contarte cómo se hace',
         'cocinero': 'Las tortillas las hago a mano, una por una; se nota, ya verás',
         'pastelero': 'Si madrugas, te guardo conchas recién salidas del horno',
         'bartender': 'Cuéntame cómo fue tu día y te invento un trago a tu medida',
         'músico del bar': 'Si quieres una canción, pídemela: aquí sí se aceptan peticiones',
         'instructor de yoga': 'La clase es al amanecer, en el jardín del spa; no hace falta saber nada',
         'terapeuta del spa': 'Con diez segundos te encuentro el nudo de la espalda',
         'salvavidas': 'El agua está más tranquila temprano; a mediodía respeta las banderas',
         'instructor de buceo de la isla': 'Si quieres ver tortugas, te llevo temprano al arrecife: sé dónde duermen',
         'capitán de yate': 'La vuelta a la isla al atardecer es otra cosa; si quieres, te aparto lugar',
         'marinero': 'Si vas a la marina, búscame y te enseño los yates',
         'guía de senderos': 'Si quieres subir al cráter, salimos antes de que apriete el sol; la vista de arriba no se olvida',
         'jardinero': 'Pregúntame qué árbol tiene fruta madura hoy: aquí se vale cortar',
         'biólogo residente': 'Si ves una tortuga anidando, avísame y no le prendas luz',
         'médico de la isla': 'Ponte bloqueador y toma agua: es casi todo lo que receto aquí',
         'enfermero de la isla': 'Si te pica un erizo o te quemas con el sol, ven al consultorio sin pena',
         'guardia': 'Aquí puedes caminar tranquilo a cualquier hora; yo ando al pendiente',
         'piloto de la isla': 'Si llegas volando al atardecer, pide ventanilla del lado izquierdo',
         'fotógrafo de la isla': 'Si quieres una foto buena, sé en qué rincón queda mejor cada quien',
         'entrenador de tenis': 'Si buscas partido, yo te consigo pareja de tu nivel',
         'ama de llaves': 'Dime de qué animal quieres las toallas y mañana lo encuentras en tu cama',
         'anfitrión de llegada': 'Bienvenido a Isla La Encantada. Lo que necesites en tu primer día, me lo pides a mí',
         'mayordomo de villa': 'Soy quien cuida tu villa: dime a qué hora quieres el desayuno y cómo te gusta la cama',
         'camarista de villa': 'Tu villa queda lista dos veces al día; si quieres más toallas o almohadas, sólo dime',
         'chef de villa': 'Si prefieres cenar en tu terraza, te cocino ahí mismo lo que se te antoje',
         'jardinero de villa': 'La alberca de tu villa amanece limpia y a la temperatura que me pidas',
         'camarista': 'Si necesitas algo en tu habitación —almohadas, toallas, lo que sea— dímelo y sube en cinco minutos',
         'supervisor de pisos': 'Reviso cada habitación antes de que entres: si algo no está perfecto, es mi culpa y lo arreglo',
         'mayordomo de piso': 'Te plancho la camisa, te preparo la tina o te armo la maleta: para eso estoy',
         'encargado de lavandería': 'Lo que dejes en la bolsa antes de las nueve, regresa planchado esa misma tarde',
         'anfitrión del restaurante': 'Dime cuántos son y si prefieren terraza o salón: yo les encuentro la mesa',
         'ayudante de mesero': 'Tu vaso de agua nunca va a estar vacío mientras yo ande por aquí',
         'steward': 'La cristalería sale de mi estación sin una sola huella: compruébalo contra la luz',
         'dj de la isla': 'Los viernes pongo música en el club de playa hasta que salga la luna',
         'recepcionista del spa': 'Te aparto cabina a la hora que quieras; al atardecer es cuando más se disfruta',
         'mozo de playa': 'Te acomodo el camastro, la sombra y una toalla fría; tú nada más escoge el lugar',
         'instructor de deportes acuáticos': 'Si nunca te has subido a una tabla de remo, en diez minutos te paro en una',
         'chofer de carrito': 'Súbete: de aquí a cualquier punto de la isla son menos de ocho minutos',
         'técnico de mantenimiento': 'Si algo rechina, gotea o parpadea, avísame: no dura así ni una hora'}

# ── Los que trabajan en la isla: (él, ella, zona de uniforme, lo que hace, lo que sabe) ────────
E = lambda m, f, zona, hace, sabe, n=4: dict(m=m, f=f, zona=zona, hace=hace, sabe=sabe, n=n, dato=DATOS[m])
# Plantilla de un resort de ultra lujo: unas 1.7 personas del equipo por cada llave del hotel sería lo real;
# aquí van las que se ven y atienden. `n` = cuántas personas hay de cada puesto.
EQUIPOS = [
    # llegada y lobby
    E("anfitrión de llegada", "anfitriona de llegada", "recepcion", "recibe a quien llega y lo acompaña en sus primeros pasos por la isla", "Se acuerda del nombre de cada persona desde el primer saludo", 8),
    E("concierge", "concierge", "recepcion", "resuelve lo que haga falta desde el lobby", "Consigue mesa, lancha o un mariachi en veinte minutos", 8),
    E("recepcionista", "recepcionista", "recepcion", "recibe a quien llega a la isla", "Se sabe el nombre de cada huésped al segundo día", 10),
    E("botones", "botones", "recepcion", "lleva maletas y acompaña a cada quien hasta su puerta", "Conoce todos los atajos entre el lobby y las villas", 12),
    E("chofer de carrito", "chofer de carrito", "recepcion", "lleva a los huéspedes en los carritos eléctricos de la isla", "Sabe a qué hora pasa la guacamaya por cada calle", 6),
    E("fotógrafo de la isla", "fotógrafa de la isla", "recepcion", "retrata a los huéspedes", "Sabe en qué rincón queda mejor cada quien", 2),
    # villas: tres personas por villa
    E("mayordomo de villa", "mayordoma de villa", "villas", "cuida una villa y a quienes viven en ella", "Sabe cómo le gusta el café a cada persona de su villa", VILLAS),
    E("camarista de villa", "camarista de villa", "villas", "deja impecable su villa dos veces al día", "Dobla las toallas en forma de cisne, de mantarraya y de lo que le pidan", VILLAS),
    E("chef de villa", "chef de villa", "villas", "cocina en la villa para quienes prefieren cenar en su terraza", "Hace el desayuno favorito de cada huésped sin que se lo pidan dos veces", VILLAS // 2),
    E("jardinero de villa", "jardinera de villa", "villas", "cuida el jardín y la alberca de su villa", "Deja flores frescas en la mesa de la terraza cada mañana", VILLAS - VILLAS // 2),
    # habitaciones
    E("camarista", "camarista", "pisos", "deja impecables las habitaciones del hotel", "Deja un chocolate distinto en la almohada cada noche", 48),
    E("supervisor de pisos", "supervisora de pisos", "pisos", "revisa cada habitación antes de que entre el huésped", "Ve una arruga en la sábana desde la puerta", 6),
    E("mayordomo de piso", "mayordoma de piso", "pisos", "atiende lo que pidan las habitaciones de su piso", "Prepara la tina con sales a la hora exacta en que regresas", 10),
    E("ama de llaves", "ama de llaves", "pisos", "dirige a todo el equipo de habitaciones", "Dobla las toallas en forma de cisne, de mantarraya y de lo que le pidan", 3),
    E("encargado de lavandería", "encargada de lavandería", "pisos", "lava y plancha la ropa de los huéspedes", "Quita una mancha de vino tinto como si nunca hubiera existido", 6),
    # restaurante, cocina y bar
    E("anfitrión del restaurante", "anfitriona del restaurante", "comedor", "recibe en la puerta del restaurante y sienta a cada mesa", "Sabe qué mesa le gusta a cada quien", 5),
    E("capitán de meseros", "capitana de meseros", "comedor", "dirige el servicio del restaurante principal", "Guarda la mejor mesa del atardecer para quien se la pida bonito", 5),
    E("mesero", "mesera", "comedor", "atiende las terrazas del restaurante", "Recomienda sin fallar: sólo dile qué se te antoja", 34),
    E("ayudante de mesero", "ayudante de mesera", "comedor", "sirve el agua y el pan, y deja la mesa lista entre tiempos", "Cambia un mantel con la mesa puesta sin mover una copa", 8),
    E("sommelier de la isla", "sommelier de la isla", "comedor", "cuida la cava del restaurante", "Tiene un tinto de Parras que no está en la carta", 3),
    E("chef ejecutivo", "chef ejecutiva", "cocina", "manda en la cocina de los cien platillos", "Sale a las mesas cuando alguien pide su platillo favorito", 2),
    E("cocinero", "cocinera", "cocina", "cocina en la línea del restaurante", "Hace las tortillas a mano, una por una", 16),
    E("pastelero", "pastelera", "cocina", "hace los postres y el pan de la isla", "Guarda conchas recién hechas para los que madrugan", 4),
    E("steward", "steward", "cocina", "cuida la vajilla, la plata y la cristalería", "Pule quinientas copas antes de cada servicio", 4),
    E("bartender", "bartender", "bar", "prepara los cocteles del bar", "Inventa un trago para cada persona según lo que le cuenten", 14),
    E("músico del bar", "música del bar", "bar", "toca en el bar al caer la tarde", "Acepta peticiones si se las piden con una sonrisa", 5),
    E("dj de la isla", "dj de la isla", "bar", "pone la música del club de playa", "Lee la pista como nadie: sabe cuándo subir y cuándo bajar", 2),
    # spa, playa y alberca
    E("recepcionista del spa", "recepcionista del spa", "spa", "recibe en el spa y arma el ritual de cada persona", "Con dos preguntas sabe qué tratamiento necesitas", 3),
    E("terapeuta del spa", "terapeuta del spa", "spa", "da masajes en las cabinas del spa", "Encuentra el nudo de la espalda en diez segundos", 12),
    E("instructor de yoga", "instructora de yoga", "spa", "da la clase de yoga del amanecer junto al spa", "La clase empieza cuando sale el sol, en el jardín del spa", 4),
    E("salvavidas", "salvavidas", "playa", "cuida la playa y la alberca", "Sabe a qué hora está más tranquila el agua", 8),
    E("mozo de playa", "moza de playa", "playa", "atiende los camastros de la playa y de la alberca", "Llega con la toalla fría justo cuando empiezas a tener calor", 14),
    E("instructor de deportes acuáticos", "instructora de deportes acuáticos", "playa", "enseña remo, kayak y vela ligera", "Para a cualquiera en una tabla de remo en diez minutos", 4),
    E("entrenador de tenis", "entrenadora de tenis", "playa", "da clases de tenis y de pádel", "Arma partidos entre huéspedes que no se conocen", 2),
    # mar y aire
    E("instructor de buceo de la isla", "instructora de buceo de la isla", "nautico", "lleva a bucear a los arrecifes", "Conoce el arrecife como su casa: dónde duermen las tortugas y por dónde pasan los cardúmenes", 6),
    E("capitán de yate", "capitana de yate", "nautico", "saca los yates de la marina", "Al atardecer la vuelta a la isla es otra cosa", 4),
    E("marinero", "marinera", "nautico", "trabaja en los muelles de la marina", "Amarra un yate de cuarenta metros como si nada", 6),
    E("piloto de la isla", "piloto de la isla", "nautico", "vuela la avioneta entre la isla y tierra firme", "Aterrizar aquí al atardecer es lo más bonito de su trabajo", 2),
    # jardines y senderos
    E("jardinero", "jardinera", "jardin", "cuida las palmas, los frutales y las flores", "Te dice qué árbol tiene fruta madura hoy", 18),
    E("guía de senderos", "guía de senderos", "jardin", "lleva caminatas al volcán y a la selva", "Conoce cada sendero de la isla y a qué hora canta cada pájaro", 8),
    E("biólogo residente", "bióloga residente", "jardin", "cuida el arrecife y las aves de la isla", "Lleva la cuenta de las guacamayas y de cada tortuga que anida", 3),
    # salud, seguridad y mantenimiento
    E("médico de la isla", "médica de la isla", "salud", "atiende el consultorio de la isla", "Casi todo lo que ve son quemaduras de sol y pies con erizos", 2),
    E("enfermero de la isla", "enfermera de la isla", "salud", "atiende el consultorio de la isla", "Reparte bloqueador como si fuera agua bendita", 3),
    E("guardia", "guardia", "seguridad", "cuida la isla de noche y de día", "Conoce cada rincón y a cada persona; aquí nunca pasa nada, y es por algo", 12),
    E("técnico de mantenimiento", "técnica de mantenimiento", "mantenimiento", "mantiene todo funcionando sin que se note", "Arregla lo que sea antes de que el huésped se dé cuenta de que falló", 8),
]
# La tripulación de los yates de la marina. No es gente nueva: `sale` dice de qué oficio (y cuántos) se pasa cada quien a los yates, con el
# mismo nombre, la misma cara y el mismo carácter; sólo cambian su trabajo y su uniforme. Dónde trabaja cada uno: `tripulacion()` en yates.py.
Y = lambda m, f, hace, sabe, dato, **sale: dict(m=m, f=f, zona="yates", hace=hace, sabe=sabe, dato=dato, sale=sale)
TRIPULACION = [
    Y("capitán de crucero", "capitana de crucero", "lleva el puente de mando de uno de los yates grandes", "Entra a la marina de popa y a la primera, aunque sople el viento", "Sube al puente cuando quieras: te enseño el radar y la carta de la isla", camarista=7),
    Y("sobrecargo de yate", "sobrecargo de yate", "recibe al pie de la pasarela y cuida que a bordo no falte nada", "Se acuerda de qué toma cada invitado antes de que lo pida", "Bienvenido a bordo; los zapatos, si quieres, se quedan en la canasta", camarista=3, botones=2, mayordomo_de_piso=2),
    Y("bartender de yate", "bartender de yate", "atiende las barras de popa y del solárium", "Hace un coctel con hielo de agua de mar que nadie más sabe hacer", "Siéntate en la barra de popa: a esta hora la luz es la mejor", bartender=6, ayudante_de_mesero=2),
    Y("mesero de yate", "mesera de yate", "pone la mesa y sirve la cena a bordo", "Acomoda doce copas sin que se oiga una sola", "La mesa ya está puesta; la cena sale cuando tú digas", mesero=12, ayudante_de_mesero=2),
    Y("chef de yate", "chef de yate", "cocina a bordo con lo que llega fresco del muelle", "Cocina igual de bien con el mar picado", "El pescado llegó hoy en la mañana; dime cómo te gusta y te lo preparo", cocinero=7),
    Y("camarista de yate", "camarista de yate", "tiende los camarotes y cuida la ropa de a bordo", "Deja la cama sin una arruga aunque el yate se mueva", "Tu camarote ya quedó listo; las toallas de la cubierta están en el baúl", camarista=7),
    Y("marinero de yate", "marinera de yate", "pule la teca y el acero, y cuida los cabos", "Hace un as de guía con los ojos cerrados", "Cuidado con los cabos al pasar; y si quieres, te enseño un nudo", camarista=5, encargado_de_lavandería=3),
    Y("instructor de mar", "instructora de mar", "saca del club de playa las tablas, las aletas y los propulsores", "Conoce el bajo de coral que queda frente a la marina", "Aquí abajo tienes aletas, visor y tabla: dime qué quieres probar", camarista=2, mozo_de_playa=5),
]


def embarca(gente):
    """Pasa a los yates a quienes dice TRIPULACION, siempre a los mismos: los primeros de cada oficio, salteados."""
    varon = {q["f"]: q["m"] for q in EQUIPOS}; hay = {}
    for p in gente:
        if p["rol"] == "equipo" and not p.get("villa"): hay.setdefault(varon.get(p["oficio"], p["oficio"]).replace(" ", "_"), []).append(p)
    for q in TRIPULACION:
        for de, n in q["sale"].items():
            for _ in range(n):
                p = hay[de].pop(len(hay[de]) // 2); f = p["sexo"] == "f"
                p.update(oficio=q["f"] if f else q["m"], zona="yates", trabajo=q["hace"], anecdota=q["sabe"], dato=q["dato"])
                p["avatar"].update(camisa=ZONA_COLOR["yates"], abajo=PANTALON["yates"], vivo=VIVO["yates"])


# Quienes atienden en Casa Marea, la tienda de ropa. Tampoco es gente nueva: vinieron de visita y se quedaron a trabajar. Conservan nombre, cara y carácter;
# cambian su oficio, su uniforme y su historia. Son tantos como anclas «vendedor» tiene el edificio (tienda_moda.py), y van siempre los mismos.
TIENDA = [
    dict(m="asesor de imagen", f="asesora de imagen", n=19, hace="ayuda a escoger ropa en Casa Marea, la tienda de la isla", sabe="Con verte entrar ya sabe tu talla, y casi nunca falla",
         dato="Pruébate las dos y nos vemos en el espejo: ahí se decide"),
    dict(m="sastre de la tienda", f="modista de la tienda", n=5, hace="ajusta vestidos y trajes en Casa Marea mientras uno espera", sabe="Sube una bastilla en lo que te tomas un café",
         dato="Si te queda largo, lo ajusto ahora mismo; no tardo nada"),
    dict(m="zapatero de la tienda", f="zapatera de la tienda", n=4, hace="atiende el salón de zapatos de Casa Marea, a la orilla del agua", sabe="Dice que unos zapatos cómodos cambian la cara de la gente",
         dato="Camínalos por la pasarela antes de decidir; para eso está"),
]


def atienden(gente):
    """Pasa de visitantes a la tienda a quienes dice TIENDA, con su propio sorteo: nadie más cambia. Mitad mujeres y mitad hombres."""
    az = random.Random("Casa Marea"); por = {s: [p for p in gente if p["rol"] == "visitante" and p["sexo"] == s and 23 <= p["edad"] <= 52 and p["sociable"] >= .55 and p["alegria"] >= .6] for s in "fm"}
    for k, q in enumerate([q for q in TIENDA for _ in range(q["n"])]):
        s = "fm"[k % 2]; p = por[s].pop(az.randrange(len(por[s]))); f = s == "f"; anios = az.randint(1, 6); a = f"{anios} año{'s' if anios > 1 else ''}"; extra = az.choice(EXTRAS)
        for c in ("noche", "noches", "viaje1"): p.pop(c, None)
        p.update(rol="equipo", oficio=q["f"] if f else q["m"], zona="moda", trabajo=q["hace"], anecdota=q["sabe"], dato=q["dato"], viaje=f"Vino de vacaciones hace {a} y se quedó a trabajar en la tienda", anios=anios,
                 sueno=extra[0].format(ciudad=p["ciudad"]), sueno1=extra[1].format(ciudad=p["ciudad"]), compania="vive y trabaja en la isla")
        p["avatar"].update(camisa=ZONA_COLOR["moda"], abajo=PANTALON["moda"], vivo=VIVO["moda"], uniforme=True)


# Uniforme «Isla La Encantada»: tono principal de la prenda por área y un vivo (ribetes y bordado)
ZONA_COLOR = {"villas": "#efe7d6", "pisos": "#dfe3e0", "mantenimiento": "#8a8f86", "recepcion": "#e6dcc8", "comedor": "#f3f0e8", "cocina": "#f7f5f0", "bar": "#26262b", "spa": "#9fb59b", "playa": "#a9c6de", "nautico": "#2b3a55", "jardin": "#7d9471", "salud": "#dfe9ee", "seguridad": "#3a3f47",
              "yates": "#fbfaf6", "moda": "#1d1c21"}      # a bordo: blanco y pantalón azul noche, con vivo dorado

# ── Carácter: (él, ella, peso, alegría, entusiasmo, sociable, humor, formal) ──────────────────
CARACTERES = [
    ("entusiasta", "entusiasta", 14, .86, .95, .88, .65, .25), ("alegre", "alegre", 16, .90, .72, .80, .70, .30),
    ("sereno", "serena", 13, .72, .40, .55, .40, .50), ("curioso", "curiosa", 10, .74, .70, .78, .50, .35),
    ("bromista", "bromista", 9, .80, .75, .85, .97, .12), ("soñador", "soñadora", 6, .70, .55, .50, .40, .35),
    ("reservado", "reservada", 9, .58, .30, .25, .30, .65), ("formal", "formal", 6, .60, .40, .45, .22, .95),
    ("nostálgico", "nostálgica", 5, .42, .32, .45, .35, .50), ("cansado", "cansada", 5, .38, .18, .38, .40, .40),
    ("gruñón de buen corazón", "gruñona de buen corazón", 4, .30, .30, .42, .60, .45), ("apasionado", "apasionada", 3, .75, .92, .72, .55, .30),
]
# Ánimo de hoy según qué tan contento anda
ANIMOS = {      # (contado por otro, contado por él/ella)
    "alto": [("radiante: hoy vio el mejor atardecer de su vida", "radiante: hoy vi el mejor atardecer de mi vida"), ("feliz: durmió diez horas seguidas", "feliz: dormí diez horas seguidas"),
             ("encantado con la isla", "encantado con la isla"), ("de muy buenas: le acaban de dar una gran noticia", "de muy buenas: me acaban de dar una gran noticia"),
             ("eufórico: nadó con una tortuga en la mañana", "eufórico: nadé con una tortuga en la mañana"), ("contento: todo le está saliendo bien", "contento: todo me está saliendo bien"),
             ("ligero, como hace años no se sentía", "ligero, como hace años no me sentía"), ("celebrando: hoy cumple un año más", "celebrando: hoy cumplo un año más")],
    "medio": [(x, x) for x in ["tranquilo, sin prisa", "relajado después de un masaje", "pensativo, viendo el mar", "a gusto, con ganas de platicar", "con hambre y de buen humor",
              "curioso por conocer gente", "algo asoleado pero contento", "en paz, disfrutando no hacer nada"]],
    "bajo": [("molesto: la aerolínea le perdió una maleta", "molesto: la aerolínea me perdió una maleta"), ("cansado: el viaje fue eterno y no ha dormido bien", "cansado: el viaje fue eterno y no he dormido bien"),
             ("nostálgico: extraña a alguien que no pudo venir", "nostálgico: extraño a alguien que no pudo venir"), ("irritado: se quemó con el sol el primer día", "irritado: me quemé con el sol el primer día"),
             ("preocupado por un asunto de trabajo que no suelta", "preocupado por un asunto de trabajo que no suelto"), ("de malas: discutió por teléfono esta mañana", "de malas: discutí por teléfono esta mañana"),
             ("melancólico: mañana se le acaban las vacaciones", "melancólico: mañana se me acaban las vacaciones"), ("apagado: no ha sido su mejor semana, aunque la isla ayuda", "apagado: no ha sido mi mejor semana, aunque la isla ayuda")],
}
EQUIPO_BAJO = [("cansado: fue un turno largo", "cansado: fue un turno largo"), ("nostálgico: extraña a su familia", "nostálgico: extraño a mi familia"), ("serio: hoy hubo mucho trabajo", "serio: hoy hubo mucho trabajo"), ("callado, con sueño", "callado, con sueño")]
FEM = [("encantado", "encantada"), ("eufórico", "eufórica"), ("contento", "contenta"), ("tranquilo", "tranquila"), ("relajado", "relajada"), ("pensativo", "pensativa"), ("curioso", "curiosa"), ("asoleado", "asoleada"),
       ("molesto", "molesta"), ("cansado", "cansada"), ("nostálgico", "nostálgica"), ("irritado", "irritada"), ("preocupado", "preocupada"), ("melancólico", "melancólica"), ("apagado", "apagada"), ("ligero", "ligera"), ("serio", "seria"), ("callado", "callada")]
GUSTOS = """bucear|el snorkel|leer novelas policiacas|el café de olla|correr al amanecer|el yoga|la fotografía|cocinar para amigos|el mezcal|el vino tinto|bailar salsa|
la música en vivo|el jazz|el rock en español|los boleros|ver estrellas|caminar por la selva|pescar|el tenis|el pádel|el golf|andar en bici|el futbol|el beisbol|el box|
los perros|los gatos|los caballos|las plantas|la jardinería|el cine clásico|las series de detectives|la historia|la arquitectura|el arte moderno|pintar|tocar la guitarra|
cantar en el coche|el karaoke|los juegos de mesa|el dominó|el ajedrez|el póker|viajar sin plan|los mercados|la comida callejera|los tacos|el sushi|el chocolate|
hornear pan|los mariscos|la carne asada|nadar en mar abierto|velear|el kayak|el surf|los atardeceres|levantarse temprano|desvelarse platicando|escribir un diario|
los pódcast|la meditación|los coches clásicos|los relojes|la moda|las motos|acampar|escalar|esquiar|la astronomía|los crucigramas|coleccionar vinilos""".replace("\n", "").split("|")
BEBIDAS = ["una margarita con sal de gusano", "un mezcal derecho", "un carajillo", "agua mineral con limón", "una cerveza bien fría", "una copa de vino tinto", "un gin tonic", "un tequila reposado",
           "un espresso doble", "una piña colada", "agua de coco recién abierto", "un negroni", "champaña", "un té helado", "una paloma", "un vino blanco frío", "limonada con hierbabuena", "un whisky en las rocas"]
LUGARES = ["la terraza del restaurante al atardecer", "el bar de la playa", "la alberca principal", "el mirador del cráter", "el muelle de la marina", "los jardines del spa", "la playa de la bahía sur",
           "el paseo del lobby de noche", "los arrecifes de la bahía", "la laguna turquesa", "los senderos de la selva", "el bar de la azotea"]
# Con quién vino: (él, ella, peso, clave, contado por otro, contado por él/ella)
COMPANIA = [
    ("solo", "sola", 14, "Vino {solo} por primera vez en su vida y le está gustando", "Vine {solo}, por primera vez en mi vida, y me está gustando"),
    ("solo", "sola", 8, "Viaja {solo}: dice que así conoce más gente", "Viajo {solo}: así conozco más gente"),
    ("pareja", "pareja", 16, "Vino con su pareja, que a esta hora anda en el spa", "Vine con mi pareja, que ahorita anda en el spa"),
    ("pareja", "pareja", 6, "Está de luna de miel", "Estoy de luna de miel"), ("pareja", "pareja", 6, "Celebra aquí su aniversario", "Estamos celebrando nuestro aniversario"),
    ("amigos", "amigos", 14, "Vino con sus amigos de la universidad; se reúnen cada año en un lugar distinto", "Vine con mis amigos de la universidad: cada año nos juntamos en un lugar distinto"),
    ("amigos", "amigas", 8, "Es el viaje de cumpleaños de su mejor amiga", "Es el viaje de cumpleaños de mi mejor amiga"),
    ("familia", "familia", 10, "Vino con toda la familia: tres generaciones en dos villas", "Vine con toda la familia: somos tres generaciones en dos villas"),
    ("familia", "familia", 6, "Trajo a su mamá, que siempre quiso conocer una isla", "Traje a mi mamá, que siempre quiso conocer una isla"),
    ("familia", "familia", 5, "Viaja con su hermano, con quien no convivía hace años", "Vine con mi hermano; teníamos años sin convivir"),
    ("trabajo", "trabajo", 5, "Está aquí por un retiro de su empresa y se escapa de las juntas cuando puede", "Estoy en un retiro de la empresa y me escapo de las juntas cuando puedo"),
    ("trabajo", "trabajo", 2, "Vino a cerrar un negocio y decidió quedarse", "Vine a cerrar un negocio y decidí quedarme unos días"),
]
# Lo que trae en la cabeza: (contado por otro, contado por él/ella)
SUENOS = [("Sueña con vivir frente al mar algún día", "Sueño con vivir frente al mar algún día"), ("Quiere aprender a bucear antes de irse", "Quiero aprender a bucear antes de irme"),
          ("Está pensando en cambiar de vida y aún no se lo dice a nadie", "Ando pensando en cambiar de vida… y todavía no se lo digo a nadie"), ("Quiere escribir un libro con lo que ha visto", "Algún día quiero escribir un libro con todo lo que he visto"),
          ("Se prometió volver cada año", "Ya me prometí volver cada año"), ("Quiere subir al cráter a ver el amanecer", "Quiero subir al cráter a ver el amanecer"),
          ("Anda buscando el mejor rincón para ver el atardecer", "Ando buscando el mejor rincón para ver el atardecer"), ("Quiere aprender a cocinar el pescado como lo hacen aquí", "Quiero aprender a cocinar el pescado como lo hacen aquí"),
          ("Dice que aquí por fin pudo dejar de pensar", "Aquí por fin pude dejar de pensar"), ("Está juntando valor para cantar en el bar", "Estoy juntando valor para cantar en el bar"),
          ("Quiere traer aquí a sus papás", "Quiero traer aquí a mis papás"), ("Le gustaría poner un negocio propio", "Me gustaría poner un negocio propio"),
          ("Sueña con darle la vuelta al mundo en velero", "Sueño con darle la vuelta al mundo en velero"), ("Quiere aprender a bailar bien antes de su boda", "Quiero aprender a bailar bien antes de mi boda"),
          ("Se quedaría un mes más si pudiera", "Si pudiera, me quedaba un mes más"), ("Quiere ver una tortuga antes de irse", "Quiero ver una tortuga antes de irme"),
          ("Anda pensando en comprar una de las villas, medio en broma, medio en serio", "Ando pensando en comprar una de las villas… medio en broma, medio en serio"),
          ("Vino a tomar una decisión importante y ya casi la tiene", "Vine a tomar una decisión importante, y ya casi la tengo"), ("Quiere reconciliarse con el mar: de chico le daba miedo", "Quiero reconciliarme con el mar: de niño me daba miedo"),
          ("Está aprendiendo los nombres de las estrellas", "Estoy aprendiendo los nombres de las estrellas")]
# Vida del equipo fuera del turno: (contado por otro, contado por él/ella)
EXTRAS = [("En sus días libres sale a pescar con los marineros", "En mis días libres salgo a pescar con los marineros"), ("En sus días libres sube al cráter a ver amanecer", "En mis días libres subo al cráter a ver amanecer"),
          ("En sus días libres bucea en el arrecife", "En mis días libres buceo en el arrecife"), ("En sus días libres toca la guitarra en la playa del personal", "En mis días libres toco la guitarra en la playa"),
          ("Manda parte de su sueldo a su familia en {ciudad}", "Le mando parte de mi sueldo a mi familia en {ciudad}"), ("Quiere poner algún día un negocio propio en {ciudad}", "Algún día quiero poner mi propio negocio en {ciudad}"),
          ("Dice que no cambiaría este trabajo por una oficina ni por el doble de sueldo", "No cambiaría este trabajo por una oficina ni por el doble de sueldo"), ("Extraña la comida de su casa, pero no el tráfico", "Extraño la comida de mi casa, pero no el tráfico"),
          ("Está estudiando una carrera en línea por las noches", "Estoy estudiando una carrera en línea por las noches"), ("Le llama a su familia por videollamada cada domingo", "Le llamo a mi familia por videollamada cada domingo")]
# La ropa de las visitas es la misma para todas, en colores que no se repiten: 45 de arriba por 34 de abajo, siempre con contraste entre las dos
PALETA = """#f3f0e8 #eeeae0 #2b3a55 #9fb59b #26262b #a9c6de #2f5f6c #d6a94a #b8a9d4 #5fb6b0 #7a2f3a #7c8450 #44607e #cf6f86 #efe3b8 #4d6b57 #87a7c7 #a88bb0 #8c3b4a #6fa58f #c9698c #3f4a6b #bcd3c3 #596b8c
#c9b0d9 #93a6ad #dfc7d2 #5a3f5c #1f4a42 #d9c94e #4f8fb8 #e3b7cc #9ec7c0 #6d7fb3 #b03a48 #7fb069 #dfe6ee #35506b #a3b18a #8d6a9f #c4d7a8 #2e7d74 #e6d36c #6b7280 #d1495b""".split()
ABAJO = """#f3f0e8 #eeeae0 #2b3a55 #26262b #2f5f6c #6f7f8a #4a5a4c #34465c #3a3f47 #50576b #46525c #2c3a34 #57626e #413a45 #64707a #4f5f52 #725f6b #dfe1e0 #c8cdd0 #a7b0b5 #8b959c #1f2a44 #3d4f6b #5b6f8c
#7d8fa3 #55604a #707a5e #4b2e3a #5e3a4a #3b3350 #e4e8ea #2f4f4a #1c1c20 #6a7f78""".split()
def _de_piel(h):      # tonos que de lejos parecen piel (café claro, durazno, terracota): nadie se viste de esos
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); M, m = max(r, g, b), min(r, g, b); return M == r and M > .30 and g >= b and .17 < (M - m) / M < .62 and 60 * (g - b) / (M - m + 1e-9) < 44
_claro = lambda h: sum(k * (int(h[i:i + 2], 16) / 255) ** 2.2 for i, k in ((1, .21), (3, .72), (5, .07))) ** (1 / 2.2)
CONJUNTOS = [(a, b) for a in PALETA for b in ABAJO if abs(_claro(a) - _claro(b)) > .08]
random.Random(17).shuffle(CONJUNTOS)
assert not [c for c in PALETA + ABAJO if _de_piel(c)], "hay ropa de color piel"
VIVO = {"villas": "#a8834a", "pisos": "#7d8a8c", "mantenimiento": "#3a3f47", "recepcion": "#a8834a", "comedor": "#26262b", "cocina": "#8a8f86", "bar": "#a8834a", "spa": "#f3f0e8",
        "playa": "#f3f0e8", "nautico": "#f3f0e8", "jardin": "#e6dcc8", "salud": "#5fb6b0", "seguridad": "#a8834a", "yates": "#c9a45c", "moda": "#c9a45c"}
PANTALON = {"villas": "#26262b", "pisos": "#3a3f47", "mantenimiento": "#3a3f47", "recepcion": "#2b3a55", "comedor": "#26262b", "cocina": "#26262b", "bar": "#26262b", "spa": "#4a5a4c",
            "playa": "#2f5f6c", "nautico": "#f3f0e8", "jardin": "#5b5a45", "salud": "#2b3a55", "seguridad": "#26262b", "yates": "#1c2c4a", "moda": "#1d1c21"}


def elige(lista, pesos=None):
    return R.choices(lista, weights=pesos)[0] if pesos else R.choice(lista)


def ruido(v, s=0.1):
    return round(min(1, max(0, v + R.uniform(-s, s))), 2)


def platillo():
    s = elige(MENU["secciones"])
    return elige(s["platos"])["nombre"]


def crea(i, sexo, equipo, usados, avatares, villa=None):
    f = sexo == "f"
    # origen y nombre
    if equipo or R.random() < 0.47:
        pais, ciudad, gent, habla = "México", elige(MX_CIUDADES), ("mexicano", "mexicana"), "español de México"
        if ciudad in NORTE: habla = "español del norte de México"
        mul = R.sample(MX_MULETILLAS, 2)
        while True:
            nombre, ap = elige(N_F if f else N_M), " ".join(R.sample(APELLIDOS, 2))
            if (nombre, ap) not in usados: break
    else:
        m = elige(MUNDO, [x[2] for x in MUNDO])
        pais, gent, habla = m[0], m[1], m[7]
        ciudad, mul = elige(m[3].split("|")), R.sample(m[8], 2)
        hispano = pais in ("España", "Argentina", "Colombia", "Chile", "Perú")
        while True:
            nombre = elige((m[4] if f else m[5]).split())
            ap = " ".join(R.sample(m[6].split(), 2)) if hispano and R.random() < 0.6 else elige(m[6].split())
            if (nombre, ap) not in usados: break
    usados.add((nombre, ap))
    # carácter y ánimo de hoy
    c = elige(CARACTERES, [x[2] for x in CARACTERES])
    alegria, entusiasmo, sociable, humor, formal = (ruido(v) for v in c[3:])
    if equipo: sociable, formal = ruido(max(sociable, .62), .08), ruido(max(formal, .45), .1)       # quien atiende, atiende bien
    tramo = "alto" if alegria > .76 else "bajo" if alegria < .48 else "medio"
    animo, animo1 = elige(EQUIPO_BAJO if equipo and tramo == "bajo" else ANIMOS[tramo])
    if f:
        for m_, f_ in FEM: animo, animo1 = animo.replace(m_, f_), animo1.replace(m_, f_)
    gustos = R.sample(GUSTOS, 3)
    p = {"id": i, "nombre": nombre, "apellidos": ap, "sexo": sexo}
    el = "ella" if f else "él"
    if equipo:
        q = equipo
        anios = R.randint(1, 9)
        edad = R.randint(23, 52)
        p.update(edad=edad, origen=f"{ciudad}, {pais}", pais=pais, rol="equipo", oficio=q["f"] if f else q["m"], zona=q["zona"])
        llego = elige([f"Llegó a la isla hace {anios} año{'s' if anios > 1 else ''} «por una temporada» y ya no se fue", f"Lleva {anios} año{'s' if anios > 1 else ''} en La Encantada",
                       f"Dejó {ciudad} hace {anios} año{'s' if anios > 1 else ''} para venirse a vivir a la isla", f"Entró a trabajar aquí hace {anios} año{'s' if anios > 1 else ''}, cuando abrió su área"])
        extra = elige(EXTRAS)
        p.update(ciudad=ciudad, trabajo=q["hace"], anecdota=q["sabe"], dato=q["dato"], viaje=llego, anios=anios, sueno=extra[0].format(ciudad=ciudad), sueno1=extra[1].format(ciudad=ciudad))
        p["compania"] = "vive y trabaja en la isla"
        if villa: p["villa"] = villa
        # uniforme «Isla La Encantada»: el mismo para todas; el tono dice el área. Qué cuerpo le toca lo decide el mundo al abrir (gente/generador.js)
        av = {"camisa": ZONA_COLOR[q["zona"]], "abajo": PANTALON[q["zona"]], "vivo": VIVO[q["zona"]], "uniforme": True}
    else:
        o = elige(OFICIOS, [x["peso"] for x in OFICIOS])
        while pais != "México" and o["m"] in ("ganadero", "agricultor", "productor de mezcal"): o = elige(OFICIOS, [x["peso"] for x in OFICIOS])
        edad = max(o["edad"], R.choice([R.randint(24, 34), R.randint(27, 42), R.randint(30, 56)])) + (R.randint(0, 9) if o["edad"] >= 45 else 0)
        comp = elige(COMPANIA, [x[2] for x in COMPANIA])
        noches, de = R.randint(1, 9), R.randint(4, 14)
        de = max(de, noches + 1)
        p.update(edad=edad, origen=f"{ciudad}, {pais}", pais=pais, rol="visitante", oficio=o["f"] if f else o["m"])
        sue = elige(SUENOS)
        solo = "sola" if f else "solo"
        p.update(ciudad=ciudad, trabajo=o["suyo"].format(ciudad=ciudad), anecdota=elige(list(o["anec"])).format(ciudad=ciudad), viaje=comp[3].format(solo=solo), viaje1=comp[4].format(solo=solo),
                 noche=noches, noches=de, sueno=sue[0], sueno1=sue[1])
        if f: p["sueno1"] = p["sueno1"].replace("de niño", "de niña")
        p["compania"] = comp[1] if f else comp[0]
        # avatar: los colores de su ropa; nadie más trae los mismos dos
        av = dict(zip(("camisa", "abajo"), CONJUNTOS[len(avatares)])); avatares.add(tuple(av.values()))
    av["talla"] = round(R.uniform(0.955, 1.04), 3)
    p["avatar"] = av
    p.update(caracter=c[1] if f else c[0], animo=animo, animo1=animo1, alegria=alegria, entusiasmo=entusiasmo, sociable=sociable, humor=humor, formal=formal,
             gustos=gustos, antojo=platillo(), bebida=elige(BEBIDAS), rincon=elige(LUGARES), habla=habla, muletillas=mul,
             voz={"tono": round(R.uniform(1.02, 1.32) if f else R.uniform(0.68, 0.98), 2), "ritmo": round(0.93 + entusiasmo * 0.16 + R.uniform(-.03, .03), 2)})
    return p


def main():
    global R
    usados, avatares, gente = set(), set(), []
    cupos = []
    for q in EQUIPOS:
        de_villa = q["zona"] == "villas"
        paso = 2 if q["n"] < VILLAS and de_villa else 1                     # chef en villas nones, jardín en pares
        ini = 1 if q["m"].startswith("chef") else 2 if paso == 2 else 1
        cupos += [(q, (ini + k * paso) if de_villa else None) for k in range(q["n"])]
    R.shuffle(cupos)
    orden = [True] * len(cupos) + [False] * (TOTAL - len(cupos))
    R.shuffle(orden)
    k = 0
    for i, es_equipo in enumerate(orden, 1):
        R.random(); sexo = "f"            # todas nacen mujeres; abajo se cambia a la mitad (este sorteo se queda para que nadie más cambie)
        gente.append(crea(i, sexo, cupos[k][0], usados, avatares, cupos[k][1]) if es_equipo else crea(i, sexo, None, usados, avatares))
        k += es_equipo
    # los hombres: se cambia a la mitad de cada grupo, cada uno con su propio sorteo, para que las demás sigan siendo quienes eran
    siempre, suyo = R, dict(zip([k for k, e in enumerate(orden) if e], cupos)); visita, equipo = ([k for k, e in enumerate(orden) if e == q] for q in (False, True))
    primeros = [visita[int((n + .5) * len(visita) / PRIMEROS)] for n in range(PRIMEROS)]; azar = lambda l, n: random.Random(f"mitad {len(l)}").sample(l, n)
    otros = azar([k for k in visita if k not in primeros], round(len(visita) * HOMBRES) - PRIMEROS) + azar(equipo, round(len(equipo) * HOMBRES))
    for n, k in enumerate(primeros + sorted(otros)):
        R = random.Random(f"hombre {n}" if n < PRIMEROS else f"hombre de {k}"); ropa = {c: gente[k]["avatar"][c] for c in ("camisa", "abajo")}; q, villa = suyo.get(k, (None, None))
        gente[k] = crea(gente[k]["id"], "m", q, usados, set(), villa); gente[k]["avatar"].update(ropa)
    R = siempre
    por_villa = {}
    for p in gente:
        if p.get("villa"): por_villa[p["villa"]] = por_villa.get(p["villa"], 0) + 1
    assert len(por_villa) == VILLAS and set(por_villa.values()) == {3}, "cada villa lleva 3 personas del equipo"
    embarca(gente); atienden(gente)
    assert len(gente) == TOTAL == len({(p["nombre"], p["apellidos"]) for p in gente})
    datos = {"nota": "Generado por herramientas/estudio/personas.py — no editar a mano.", "total": len(gente),
             "paleta": PALETA, "personas": gente}
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), "utf-8")
    eq = sum(p["rol"] == "equipo" for p in gente)
    print(f"{len(gente)} habitantes ({eq} del equipo de la isla, {len(gente) - eq} visitantes) · {SALIDA.stat().st_size // 1024} KB")
    for p in R.sample(gente, 4):
        print(f"  {p['id']:>4} {p['nombre']} {p['apellidos']}, {p['edad']}, {p['oficio']} · {p['origen']} · {p['caracter']} · {p['animo']}\n       {p['trabajo']} · {p['anecdota']} · {p['viaje']} · {p['sueno']}")


if __name__ == "__main__":
    main()
