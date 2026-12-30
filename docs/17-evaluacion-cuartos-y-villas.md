# 17 · Evaluación y mejora de cuartos y villas

Recorrido con capturas de `habitacion`, `habitacion_b`, `ala`, `suite`, `suite_ala`, `suite_ala_e`, `villa`, `villa_b`, `villa_c` y `horizonte`, de día (11 h) y de noche (21 h). El documento 15 evaluó qué objetos faltaban; éste evalúa **qué se veía falso** y lo corrige.

Estado: **H** hecho y visto en captura · **P** parcial, o hecho sin verificarlo del todo · **N** pendiente.

## 1. Por espacio

| Espacio | Qué se veía falso | Qué faltaba | Qué se hizo |
| --- | --- | --- | --- |
| Recámara del hotel | Todo beige de día y naranja de noche; cortinón gris tapando el mar; edredón rígido | Visillo, ventilador, contactos, celosía | Luz neutra, visillo corrido, ropa de cama nueva, ventilador, celosía |
| Baño del hotel | Desagüe como caja lisa, piso plano, metales sin reflejo | Agua | Regadera y lavabos que funcionan, piso a cuatro aguas, coladera ranurada |
| Suite | Línea negra punteada en el cajillo; mancha quemada en el plafón | Ventiladores, contactos, celosías | Cajillo cerrado, luz a media altura, visillos |
| Villa, planta baja | Cortinas chicas sin visillo, sofá sin costuras, lámparas de ratán pixeladas | Visillos y ventilador | Visillos de hasta 2.3 m, vivos cosidos, tejido nuevo |
| Villa, planta alta | Muro quemado junto al buró, agua de tina fija | Agua, ventilador | Lámpara separada del muro, tina que se llena y se vacía |
| Horizonte, anfitrión | Un salón vacío de 9 × 14 m con dos sillones | Estar, vigas, tapete, lámpara, consolas | Sala frente al mar, vigas de teca, lambrín en la cabecera |
| Horizonte, baño | Muros blancos enormes | Piedra, diván, tapetes, lámpara | Muro de laja, losa de mármol, diván, canasta de ratán |
| Horizonte, alas | **Cuartos azules**: el cielo atravesaba las losas | Declarar sus techos | Tres niveles por ala declarados en `techos.js` |

## 2. Los detalles, de más a menos notorio

### Luz y color

| # | Detalle | Estado |
| --- | --- | --- |
| 1 | Muros durazno de día: rebote interior neutro | H |
| 2 | Blancos amarillentos en plafón, porcelana y sábanas | H |
| 3 | Noche naranja: lámparas a unos 3000 K con el ojo adaptado | H |
| 4 | Caras negras de noche (costado del colchón, sofá): luz rebotada en `techos.js` | H |
| 5 | Mancha quemada en el plafón: la luz indirecta baja a media altura | H |
| 6 | Suites de las alas de Horizonte, azules por falta de techo declarado | H |
| 7 | Exposición de cuarto blanco: medio diafragma más claro bajo techo | H |
| 8 | Metales opacos bajo techo: ahora reflejan plafón, piso y ventanal | H |
| 9 | Fondo de los baños oscuro a mediodía | H |
| 10 | Volumen de las cosas de día: la cara hacia el ventanal es más clara | H |
| 11 | Rendija negra punteada en el cajillo | H |
| 12 | Baño de luz degradado que sale del cajillo | H |
| 13 | Concha de luz de los focos sobre el muro | H |
| 14 | Resplandor de lámpara en la cabecera | H |
| 15 | Pantallas de lino que se encienden desde adentro, con vivos y araña | H |
| 16 | Muro quemado junto al buró de la villa | P |
| 17 | Mezclas de luz en calidad baja: tina y cajillo encandilaban | H |
| 18 | Rebote de luz calculado de verdad | N |

### Agua

| # | Detalle | Estado |
| --- | --- | --- |
| 19 | Regadera que abre y cierra con clic, toque o tecla E | H |
| 20 | Un hilo por boquilla, que se rompe en gotas | H |
| 21 | Caída balística con variación de velocidad y dirección | H |
| 22 | Al abrir, el frente del agua baja; al cerrar, lo último termina de caer | H |
| 23 | Gotas como lentes: un lado oscuro y otro encendido | H |
| 24 | Salpicadura que brinca del piso | H |
| 25 | Anillos donde pega cada gota | H |
| 26 | Película mojada que oscurece y abrillanta el piso | H |
| 27 | Corriente visible hacia la coladera, siguiendo la pendiente | H |
| 28 | Remolino donde se va | H |
| 29 | Destellos del foco del plafón sobre las ondas | H |
| 30 | Azulejo mojado con hilos que escurren | H |
| 31 | Gotas pegadas y gotas que bajan por el cristal | H |
| 32 | Cristal ligeramente empañado | H |
| 33 | Vapor leve (no en calidad baja) | H |
| 34 | Goteo del plato un rato después de cerrar | P |
| 35 | Piso que se seca por manchas; el último charco queda en la parte baja | H |
| 36 | Muros y cristales que se secan más despacio | H |
| 37 | Regadera de jardín de la villa, sobre listones de teca | H |
| 38 | Lavabo: chorro que se adelgaza y tiembla | H |
| 39 | Resalto circular donde el chorro pega en la porcelana | H |
| 40 | Charco con onda y remolino en la contra | H |
| 41 | Tina que se vacía con hundimiento y remolino | H |
| 42 | Tina que se llena y se cierra sola al llegar arriba | H |
| 43 | Nivel de la tina que sigue la forma del vaso | H |
| 44 | Sonido propio de regadera, llave, llenado y desagüe, en su lugar | P |
| 45 | Coladera modelada: marco, ranuras y vacío | H |
| 46 | Piso de la regadera a cuatro aguas | H |
| 47 | Sardinel, sello de silicón y canto verde del cristal | H |
| 48 | Desagüe, rebosadero, manerales y manguera de la tina | H |
| 49 | Contra de resorte en los ovalines | H |
| 50 | Ovalines y tina con orilla redonda, no poligonal | H |
| 51 | Sólo cuesta abierta y cerca: las mallas se crean y se desechan | H |
| 52 | Descarga del sanitario y teleducha con agua | N |

### Cortinas

| # | Detalle | Estado |
| --- | --- | --- |
| 53 | Cortinón opaco que tapaba el mar: ahora es visillo | H |
| 54 | Visillo translúcido, más denso en los dobleces | H |
| 55 | Onda francesa real, con peso | H |
| 56 | Dobladillo abajo | H |
| 57 | Riel con tapas y un carrito por onda | H |
| 58 | Varilla para correrla | H |
| 59 | Blackout recogido a los lados | H |
| 60 | Brisa que mece la tela desde abajo | P |
| 61 | Visillos en villa y en la suite del anfitrión | H |
| 62 | Abrir y cerrar las cortinas con un clic | N |

### Cama y tapicería

| # | Detalle | Estado |
| --- | --- | --- |
| 63 | Edredón con cuerpo, hinchado entre costuras | H |
| 64 | Arrugas que nacen en las orillas y mueren hacia adentro | H |
| 65 | Caída irregular a los lados y a los pies | H |
| 66 | Orilla metida: la tela tiene grueso | H |
| 67 | Vivo cosido en la orilla del edredón | H |
| 68 | Sábana vuelta con labio y doble vainica bordada | H |
| 69 | Arrugas finas del lino en un mapa propio (`lino_cama`) | H |
| 70 | Almohadas hundidas con pliegues en las esquinas | H |
| 71 | Vivos y monograma en almohadas | H |
| 72 | Manta al pie que ya no atraviesa el edredón | H |
| 73 | Flecos de la manta que caen por fuera | H |
| 74 | Canto del colchón con vivo | H |
| 75 | Sofá con vivos en asientos y brazos | H |
| 76 | Sillones de madera con costura | N |
| 77 | Bata con pliegues finos y rizo visible | N |

### Pisos, muros y maderas

| # | Detalle | Estado |
| --- | --- | --- |
| 78 | Mármol con juntas entre losas | H |
| 79 | Veta que cambia en cada losa | H |
| 80 | Vetas más finas y claras | H |
| 81 | Duela con tablas de tono distinto, sin repetición | H |
| 82 | Azulejo con diferencia pieza por pieza | H |
| 83 | Boquilla marcada en regadera | H |
| 84 | Reflejo suave del piso | H |
| 85 | Tapete con pelo y grueso | H |
| 86 | Flecos del tapete | H |
| 87 | Tejido de ratán con varas por arriba y por abajo | H |
| 88 | Vigas de teca en la suite del anfitrión | H |
| 89 | Lambrín en la cabecera del anfitrión | H |
| 90 | Laja y mármol en el baño del anfitrión | H |
| 91 | Golpes, huellas y desgaste de uso | N |

### Clima perfecto

| # | Detalle | Estado |
| --- | --- | --- |
| 92 | Sin aparatos de aire a la vista: el clima es central, callado y escondido, como apoyo a la brisa ([docs/19](19-servicios-de-la-isla.md)) | H |
| 93 | Ventilador de tres aspas de teca | H |
| 94 | Gira despacio, 18 vueltas por minuto, cada uno en su fase | P |
| 95 | Ventiladores en hotel, suite, villa y Horizonte | H |
| 96 | Sólo se dibujan los 4 a 8 más cercanos | H |
| 97 | Celosía de teca sobre las puertas | H |
| 98 | Apagar el ventilador desde el muro | N |

### Lo pequeño

| # | Detalle | Estado |
| --- | --- | --- |
| 99 | Contactos dobles en burós, tele y escritorio | H |
| 100 | Cordón de las lámparas, por detrás del buró | P |
| 101 | Bisagras con pernos en puertas y tapa del sanitario | P |
| 102 | Guardapolvo bajo la puerta | P |
| 103 | Silicón entre cubierta y salpicadero | H |
| 104 | Bisagras y jaladera del cristal | H |
| 105 | Base, cadena y foco en las lámparas | H |
| 106 | Sala frente al mar en la suite del anfitrión | H |
| 107 | Consolas, puffs, lámpara de pie y plantas del anfitrión | H |
| 108 | Diván, tapetes y canasta de ratán en su baño | H |
| 109 | Sin extintores ni alarmas | H |
| 110 | Cajones y puertas de clóset que abran | N |

## 3. Cómo funciona

- `web/mundo/js/edificios/capa_agua.js`: una clase por mueble. Las anclas `regadera`, `lavabo` y `tina` traen las medidas desde `kit.py`, así que el agua cae donde está el plato y se va por donde está la coladera, también en los cuartos en espejo. Para guiones y pruebas: `mundo.capas.agua.llave('regadera', true)`.
- `web/mundo/js/edificios/capa_brisa.js`: siembra el modelo `ventilador` en las anclas `ventilador`.
- `techos.js`: `ponRebote` (lo llama `capa_luces.js`) rellena sombras; el campo `gira` permite declarar volúmenes girados.
- Sin revelado (calidad baja), las mezclas se compensan con `#ifdef TONE_MAPPING`, que sólo existe al dibujar directo a la pantalla.

## 4. Lo que costó

| Modelo | Triángulos de cerca, antes → después | Peso, antes → después |
| --- | --- | --- |
| `ala` | 8 198 → 12 166 | 779 → 923 KB |
| `suite` | 10 270 → 15 034 | 677 → 865 KB |
| `villa` (cada una) | 11 298 → 20 836, más 16 254 → 17 414 de detalle fino | 1 598 → 1 973 KB |
| `horizonte` | 12 600 → 27 054, más 59 434 → 65 254 de detalle fino | 4 275 → 5 004 KB |

## 5. Lo que todavía no es real

- Todo se midió sin tarjeta gráfica: falta ver la fluidez en computadoras y celulares.
- El sonido del agua carga y se dispara, pero nadie lo ha escuchado todavía.
- El movimiento (brisa, ventilador, agua) se revisó en cuadros sueltos, no en video.
- La bata y los sillones de madera siguen lisos de cerca.
