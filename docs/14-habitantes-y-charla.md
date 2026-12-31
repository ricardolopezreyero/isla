<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 14 · Los habitantes y cómo se platica con ellos

En la isla viven, trabajan y vacacionan **1,450 personas**: 870 visitantes y 580 del equipo. Cada una tiene nombre, oficio, historia, carácter, ánimo de hoy, gustos, forma de hablar y avatar. Si el visitante se acerca, puede platicar con cualquiera **por escrito o de viva voz**; la plática sale en un chat dentro del mundo.

- Verlos a todos: **`/habitantes`** (búsqueda por nombre, oficio, ciudad o gusto; filtros por ánimo y carácter). «Ir a platicar» abre el mundo junto a esa persona (`/mundo/?habla=<id>`).
- En el mundo: al acercarse aparece su nombre y **«Hablar con …»** (tecla E, clic o toque). `Enter` o `T` regresan al cuadro de texto; `Esc` termina.

## 1. El censo (`web/mundo/datos/personas.json`)

Lo genera `python3 herramientas/estudio/personas.py` (determinista: misma semilla, mismas personas). **870 visitantes** y **580 del equipo de la isla**, un servicio de gran hotel: 3 personas fijas por villa (mayordomo o mayordoma, camarista y chef o jardinero: 240), pisos del hotel 73, comedor 55, recepción 46 (incluye a quienes reciben en la llegada), jardines 29, playa 28, cocina 26, bar 21, spa 19, náutico 18, seguridad 12, mantenimiento 8 y salud 5. El equipo viste siempre el uniforme de «Isla La Encantada» (el tono dice el área). La mitad de los visitantes y la mitad del equipo son hombres (`HOMBRES = 0.5` en el script): 725 mujeres y 725 hombres.

| Campo | Qué es |
|---|---|
| `id`, `nombre`, `apellidos`, `sexo`, `edad`, `origen`, `ciudad`, `pais` | Quién es. No hay dos nombres completos iguales. |
| `rol` | `visitante` o `equipo` (el equipo trae además `zona`, `anios` en la isla y `dato`: algo útil que suele decirle al visitante). |
| `oficio`, `trabajo`, `anecdota`, `viaje`, `sueno`, `compania` | Su historia, contada por otro (para el directorio y para el modelo de lenguaje). `viaje1`, `sueno1`, `animo1`: lo mismo dicho por él o ella. |
| `caracter` + `alegria`, `entusiasmo`, `sociable`, `humor`, `formal` (0–1) | Doce caracteres (entusiasta, alegre, sereno, curioso, bromista, soñador, reservado, formal, nostálgico, cansado, gruñón de buen corazón, apasionado). |
| `animo` | Cómo anda **hoy** y por qué: hay quien está radiante y quien perdió una maleta. |
| `gustos`, `antojo` (un platillo de la carta), `bebida`, `rincon` | De qué habla y qué pide. |
| `habla`, `muletillas`, `voz {tono, ritmo}` | Cómo suena. |
| `avatar {camisa, abajo, talla}` | Los colores de su ropa y su estatura (el equipo lleva además `uniforme`, `vivo` y, si atiende una villa, `villa`). No hay dos visitantes vestidos igual, y ningún color se parece a la piel (`_de_piel`). El cuerpo no va aquí: lo reparte la isla al abrir. |

En el mundo andan a la vez unas **190 personas** (140 o 70 en calidad media o baja); quiénes de los visitantes salen cambia con el día y la hora. **El equipo no cuenta contra ese tope**: `capa_gente.js` reparte unos 460 puestos fijos (la puerta de cada villa, pasillos de las alas, lobby, restaurante, alberca, club de playa, spa, marina, jardines, miradores…) y cada puesto lo ocupa alguien del área que le toca. Los cuerpos se crean sólo cuando el visitante se acerca (hasta 3 por cuadro), así que 600 personas colocadas no pesan mientras no se ven.

**Llegada.** Quien entra por primera vez aparece en `LUGARES[0]` (`llegada`: la terraza de la alberca viendo al poniente) y a tres pasos lo espera un anfitrión o anfitriona de llegada que lo saluda por su nombre. El nombre de pila y el cuerpo elegido vienen de la portada (`web/index.html`: sesión de la casa → avatar → entrar) y viven sólo en el navegador (`isla-charla.v`, `isla-yo`). `/mundo/` manda a la portada a quien aún no eligió avatar.

> **De dónde salen los cuerpos.** Todos los hace el Avatar (avatar.capitaltorreon.com) y la isla los lee al abrir de su carpeta `isla/2/` (`gente/generador.js`; el 2 es el formato: si cambia, se publica en otra carpeta y nadie se queda sin gente). Los de antes (`p01…p36`) están en `archivo/gente/cuerpos_p01_p36`. Los hombres (`h1`…) traen su propio cuerpo y su propio modo de andar (`cuerpo_h.glb`, `comun_h.json`); la isla escoge por el sexo de la ficha. Las `v6…` (M1, M2…) y de H101 en adelante salen de retratos inventados, cada quien con su peinado (hay cien de mujer y cien de hombre), su iris dibujado aparte y una de cuatro figuras (`cuerpo_b.glb`, `_c`, `_d`); todas son de visita. De la 5.1 a la 5.50 y de H1 a H50 también son de visita y se pueden elegir en la portada (`?yo=v56`, `?yo=h7`); de la 5.51 a la 5.100 y de H51 a H100 trabajan aquí y llevan uniforme. **Como son cientos, no se bajan todas:** cada día salen a caminar unas distintas (`paquetesDeHoy()`; cuántos paquetes, en `NIVELES` de `multitud.js`), las mismas para todos los que entren ese día; si un visitante trae una que hoy no salió, se baja sólo la suya (`invitada()`). El catálogo de la portada y el de Ajustes las enseñan todas, con filtros por cabello (`cabello` y `largo` de cada ficha). Hay más gente que cuerpos, así que se repiten, pero `repartidas()` manda a cada gemela lo más lejos posible y todas van de otro color: entre más se publiquen allá, menos se repiten, sin tocar la isla. Todas comparten el mismo cuerpo, que se baja una vez; de cada una sólo se bajan su cabeza y su pelo. Sus archivos no se guardan aquí (licencia de MetaHuman). Si aquel sitio no contesta después de tres intentos, la isla abre sin gente.
>
> **Fina.** De uno mismo y de quien se tiene enfrente se dibuja el pelo cabello por cabello (hasta 18 mil por persona; 4,500 en celular), con ojos y piel de cerca. Se hace en el aparato a partir de la completa: no se baja nada más (`gente/pelo_fino.js`).
>
> **Completa y ligera.** Cada una existe en dos versiones con los mismos huesos y los mismos 52 gestos: la completa (80 mil triángulos) y la ligera (22 mil). `gente/multitud.js` escoge sola: con poca gente alrededor salen todas completas; en el gentío, ligeras, menos con quien platicas y quien está a dos pasos; y si vas corriendo, ligeras todas. La ligera junta piezas para dibujarse de una vez: toda la ropa es una sola (`_ZONA.y` dice qué es cada parte y `molde_gente.js` la pinta) y los ojos y dientes van con la cara. Cuántas es «poca», y todos los topes, en `NIVELES`. De lejos, una figura de 2,600 o de 1,000. Lo revisa `node herramientas/pruebas/gentio.cjs`.
>
> **Cuerpo completo.** Es el formato de todas: 82 huesos (los 22 de siempre, con el mismo nombre, más dedos, ojos, mandíbula, torsión de brazos y piernas, columna y cuello) y los 52 gestos de cara. Los 22 los mueven los mismos clips, poses y gestos que a todos; lo demás lo mueve `gente/fino.js`, sólo de cerca: la mano toma la forma de lo que hace o lleva (`MANOS`, `CUANDO`, `EN_MANO`), los ojos giran, la mandíbula abre y al hablar los labios forman sílabas (`BOCA`). Los gestos van en una malla aparte, sólo de la cara, para no cargar con ellos el pelo ni el cuerpo. De lejos son una figura ligera de 22 huesos, como todos. Para verlas antes de publicarlas: `AVATAR_DIR=<carpeta> node herramientas/pruebas/retratos.cjs …` (sirve con cualquier prueba; `AVATAR_DIR=caido` hace como que aquel sitio no contesta).

## 2. El algoritmo de naturalidad (`web/mundo/js/gente/naturalidad.js`)

Es lógica pura, compartida por el navegador y el Worker. En cada turno: `lee()` entiende lo que dijo el visitante → `decide()` elige el **acto** (saludar, platicar, aceptar, invitar, la cuenta…) y actualiza la memoria de la plática → se redacta la respuesta.

1. **Espejo** · contesta del tamaño de lo que le dijeron: una o dos frases.
2. **Turno** · una idea por turno y a lo mucho una pregunta; nunca interroga.
3. **Eco** · retoma algo concreto de lo que dijo el visitante.
4. **Memoria** · recuerda el nombre y lo ya contado; en la siguiente visita lo reconoce («¡Ricardo! Qué gusto verte otra vez»). Todo lo platicado queda guardado y cerrado, por avatar, y vuelve a salir al abrir la plática ([docs/20](20-visitantes-chat-y-controles.md)).
5. **Carácter** · la energía, el humor y el ánimo de hoy tiñen cada respuesta.
6. **Iniciativa** · cada dos o tres turnos cuenta algo propio.
7. **Ritmo** · tarda lo que tardaría una persona en decirlo (menos de segundo y medio).
8. **Invitación** · si lo invitan a un lugar, **acepta**. Si nadie invita y ya hay confianza, **invita él**, una sola vez y sin insistir (antes los sociables, después los reservados).
9. **La cuenta** · si él invitó, ofrece pagar («Yo invité, yo pago»). Si el visitante dice que paga: **«Yo, 50%, si te parece.»** Si el visitante insiste: **«Te lo agradezco mucho.»** Estas dos frases salen siempre tal cual.
10. **Honestidad** · si le preguntan en serio si es una persona real, dice que es un habitante virtual de La Encantada.

Los sociables saludan al pasar y abren la plática; los reservados esperan a que los saluden. Quien camina se detiene y voltea; quien está sentado gira la cabeza.

«Ir juntos» sienta al visitante y a su acompañante en la misma mesa (restaurante o bar de la playa) o los lleva al mirador, la alberca, el spa, la marina o la playa. La cuenta es **simulada** (precios fijos por platillo + 15 % de servicio, en pesos); al cerrarse se emite el evento `isla:cuenta` con quién pagó y cuánto, que es donde después se conecta un cobro real.

## 3. Quién redacta las frases

| Vía | Cuándo | Costo |
|---|---|---|
| **Motor local** (el propio algoritmo) | Siempre disponible; contesta al instante, sin red. | Nada |
| **Modelo de lenguaje** (`POST /api/charla`, `src/charla.js`) | Cuando el Worker tiene el secreto `ANTHROPIC_API_KEY`. El acto lo sigue decidiendo el algoritmo; el modelo sólo lo dice con la voz de esa persona. Llega en flujo, palabra por palabra. | Por uso (ver abajo) |

Si el modelo no contesta (sin llave, tope alcanzado, falla), el mundo sigue con el motor local sin que se note.

**Encenderlo** (en la Mac, desde la raíz del repo; la llave se teclea ahí, nunca en un chat ni en el repo):

**Antes de poner la llave, cambia el aviso de privacidad** ([docs/20](20-visitantes-chat-y-controles.md), sección 7): hoy promete que lo que se les escribe a los habitantes no va a ninguna empresa de inteligencia artificial.

```bash
npx wrangler d1 migrations apply isla --remote     # crea la tabla de topes (una vez)
npx wrangler secret put ANTHROPIC_API_KEY          # pega la llave de la Consola de Claude (platform.claude.com)
```

**Modelo** (`MODELO_CHARLA` en `wrangler.jsonc`) — un turno son unos 1,200 tokens de entrada y 60 de salida:

| Modelo | Carácter | Costo aproximado |
|---|---|---|
| `claude-opus-5-6` (el que está puesto) | El más fino para matices y humor; tarda más en empezar a contestar. Requiere retención de datos de 30 días en la cuenta. | ≈ 1 centavo de dólar por turno (incluye lo que piensa antes de contestar) |
| `claude-haiku-5-5` | El más rápido; suficiente para frases de una línea. | ≈ 0.015 centavos de dólar por turno |

**Topes** (`CHARLA_TOPE_DIA`, `CHARLA_TOPE_VISITANTE`): 4,000 turnos al día en total y 250 por visitante; pasado el tope contesta el motor local. Sólo la página de la isla puede llamar al servicio. Lo que escribe el visitante se trata como dato: el guion sale del censo y el acto de una lista cerrada.

## 4. La voz

- **Los habitantes contestan por escrito** y mueven la boca al hacerlo. Antes hablaban con ElevenLabs; se quitó a pedido de Ricardo porque gastaba y hacía lento el mundo. Está completa en `archivo/voz`.
- **El visitante puede dictar:** el botón del micrófono usa el reconocimiento de voz del navegador (Chrome, Edge, Safari); lo que se dice se transcribe y se envía solo.
- La plática **entre visitantes** es otra cosa, privada y con audio: [docs/20](20-visitantes-chat-y-controles.md).

## 4b. Ir con alguien

- **Invitar:** «¿me quieres acompañar al otro lado de la isla?», «ven conmigo», o con los botones. Cada quien decide (`seAnima` en `naturalidad.js`) según su carácter, su ánimo, la confianza que ya hay, la hora y si está trabajando. Si dice que no, explica por qué, a veces propone otro lugar, y la plática sigue.
- **Te invitan:** quien ya platicó un rato contigo, y de vez en cuando alguien que va pasando, con «Sí, vamos» y «Ahorita no».
- **Caminar:** quien guía va un paso adelante por las calles (`rutas.js` busca el camino) y tú caminas a su lado sin tocar nada, así puedes escribir o hablar. Si mueves las flechas, mandas tú; si te quedas atrás, te espera. A lo lejos se puede ir en carrito y caminar sólo el final. Si nadie habla en un rato, comenta algo.
- **Entre ellos:** cerca de ti, dos habitantes que están juntos platican; a veces uno invita al otro y, si acepta, se van juntos (`capa_entre_ellos.js`). No gasta voz ni modelo.

## 5. Cambiar cosas

| Quiero… | Toco… |
|---|---|
| Otros nombres, oficios, historias o proporciones | `herramientas/estudio/personas.py` y volver a generar |
| Cómo deciden o qué dicen sin modelo | `web/mundo/js/gente/naturalidad.js` (`decide`, `local`) |
| El guion que recibe el modelo | `GUION_COMUN`, `guion()`, `apunte()` en el mismo archivo |
| El chat, el micrófono, la tarjeta de la cuenta | `web/mundo/js/gente/capa_charla.js` y el bloque «Charla» de `web/mundo/mundo.css` |
| A dónde se puede invitar y cómo se dice | `CITAS` y `PASEOS` en `naturalidad.js` |
| Quién dice que sí y quién que no | `seAnima()` en `naturalidad.js` |
| Paso, distancia y espera al caminar juntos | constantes de `web/mundo/js/gente/compania.js` |
| Cada cuánto alguien te invita | `tPropuesta` en `capa_charla.js` |
| De qué hablan entre ellos | `platicas.js` y `platicas_caracter.js` (sección 7) |
| Quién sale al mundo y con qué cuerpo | `reparte()` en `web/mundo/js/gente/capa_gente.js` |
| Modelo o topes | `wrangler.jsonc` |

Probar sin teclado, desde la consola: `mundo.capas.charla.abre(448)`, `.di('hola')`, `.vamos()`, `.cierra()`. `?cerebro=local` fuerza el motor local; `?gente=<número>` fija quiénes salen.

## 6. Molde (cómo se ve la gente)

> Lo que sigue sobre `gente.py`, `escultura.py`, `rostro.py` y `prendas.py` explica cómo se hicieron los cuerpos de antes, ya archivados. Hoy la cara y el cuerpo se hacen en el Avatar; de esta sección sólo sigue vigente `molde_gente.js` (piel, tela, uniforme y placa al dibujar).

Todo lo que hace que una persona se vea como se ve sale de dos archivos, y de ningún retoque a mano:

| Dónde | Qué decide |
|---|---|
| `herramientas/estudio/gente.py` | Lo que queda **horneado** en cada `web/mundo/modelos/gente/pXX.glb`: malla, texturas, uniforme, anteojos, `gente.json` y `CREDITOS.md` |
| `web/mundo/js/gente/molde_gente.js` | Lo que se calcula **al dibujar**: piel, ojos, pelo, tela, bordado, placa con nombre, cristales (`preparaModelo` una vez por GLB, `vistePersona` por persona, `moldea` para un cuerpo suelto) |

Cambiar el molde cambia a todos a la vez. Para regenerar: `python herramientas/estudio/gente.py` (todo) o `--solo p03,p02` (unos cuantos); `GENTE_SALIDA=/otra/carpeta` construye fuera del sitio para comparar antes de instalar. La vuelta completa tarda unos 9 minutos con `--a-la-vez 4`; después hay que rehacer los retratos con `node herramientas/estudio/minis.cjs`.

### La mejor versión de cada quien: tres archivos, tres tablas

| Quiero cambiar… | Archivo | Tabla |
|---|---|---|
| La **forma** de la cara: pómulo, quijada, mentón, nariz, labios (en milímetros) | `estudio/escultura.py` | `CARA` |
| Los **músculos**: abdomen, pecho, espalda, brazo, muslo, pantorrilla, glúteo | `estudio/escultura.py` | `CUERPO` |
| Las **cejas**, la luz y la sombra que marcan la cara, el tamaño del iris | `estudio/rostro.py` | `CEJA`, `CONTORNO`, `IRIS` |
| Cómo se **corta o se suma ropa** (top, short, camisa abierta, torso) | `estudio/prendas.py` | cada función dice qué hace |

Hay tres tipos de persona y todos salen de esas tablas: **`ella`**, **`suave`** (hombre de rasgos finos y músculo discreto) y **`marcado`** (quijada, ceja y abdomen más fuertes). Un cambio en la tabla cambia a todos los de ese tipo.

Lo que hace en cada cuerpo, en orden: **redondea** la malla (cráneo, hombros y piernas sin esquinas), **empareja** los dos lados de la cara (deja 14 % de la asimetría original: con 100 % parejo parecen muñecos), **esculpe** facciones y músculo, **graba** el detalle fino (cuadritos, surcos) en el relieve, completo en la piel e insinuado bajo la tela, y le da a la **cara** casi el doble de puntos de textura por lado sin que el archivo pese más por eso.

Para **una sola persona**, en su ficha de `PERSONAS`:

| Opción | Qué hace |
|---|---|
| `tipo="suave"` / `"marcado"` | Qué tan fuerte es la cara y el cuerpo |
| `musculo=1.2` · `cine=0.5` | Más o menos músculo · cuánto se insinúa bajo la ropa |
| `simetria=0.86` | 0 = como venía, 1 = espejo perfecto |
| `corta=0.292` | Top corto: a qué altura se corta la prenda de arriba |
| `short=…` · `sube=…` | Largo del short · cuánto sube la pretina |
| `abierta=…` | Camisa abierta, con interior y abdomen de verdad debajo |
| `playa=True` | Va en traje de baño: **sólo** sale junto a albercas, arena y club de playa (lo cumple `juntoAlAgua` en `capa_gente.js`) |
| `manga=0.35` | Cuánta holgura conserva la manga (menos = más ceñida) |
| `quita_uv=[…]` · `solape=…` | Quita un pedazo del avatar original (un broche) · cuánto baja la cara sobre el cuello |

**Tres vistas que delatan lo que de pie no se nota:** `sentado` y `cintura` (la pretina se abre, falta pierna dentro del short) y `escote` (raya donde se unen cuello y cuerpo). Van con `retratos.cjs` después de cualquier cambio de ropa o de piel.

**La vuelta completa:** `$PY herramientas/estudio/gente.py --a-la-vez 4` (unos 9 minutos; cada persona en su proceso) → `python3 herramientas/estudio/multitud.py` → `node herramientas/estudio/minis.cjs`. **Para ver antes de instalar:** `GENTE_SALIDA=/otra/carpeta $PY … --solo p03` y `GENTE_SALIDA=/otra/carpeta node herramientas/pruebas/retratos.cjs <carpeta> p03 cara,torso,cuerpo`: el mismo motor, luz y material del mundo.

### La costura (`compone` en `gente.py`): cada persona se arma con piezas de varios cuerpos

Los avatares de Rocketbox de un mismo sexo comparten esqueleto, malla base de la cabeza y desplegado UV, así que se pueden combinar. En la ficha: `fuente` (cara y pelo), `arriba` (prenda, brazos y escote), `abajo` (pantalón y zapato), `pies` (pierna desnuda y sandalia). Las claves cortas (`"A17"`, `"P02"`, `"B04"`) las traduce `FUENTE_DE`.

1. **Cuello.** La cara de uno se une al cuello del otro por coordenada UV; el cuello sube unos milímetros por debajo de la cara y todo se lleva al tono de la cabeza. `corta_fino` recorta escotes y tirantes justo sobre la línea pintada y parte las caras vecinas para que no se abran rendijas al moverse.
2. **Faldas y vestidos** (`falda`): tela hecha aquí, con pretina, pliegues y dobladillo con grueso. `MAXI` llega al tobillo y `MIDI` a media pantorrilla (el uniforme de ellas). Sigue a los muslos y a las pantorrillas, así que camina, se sienta y se recuesta con la persona. Debajo hay pierna de verdad con sandalia: ya no existe la bota pintada de piel.
3. **Pantalón** (`plancha`): la pierna de mezclilla se alisa y queda recta y ajustada (`ancho` y `tobillo`: 0.86 / 0.80 ellos, 0.92 / 0.84 ellas). La bastilla no se cierra más que el zapato que cubre, y la caña del zapato se mete donde tocaría la tela.
   **Entalle** (`entalla`): la prenda de arriba se compara, altura por altura y ángulo por ángulo, con el cuerpo atlético base y sólo conserva una parte de lo que le sobra (casi nada en la cintura, más en la cadera); las mangas, igual, alrededor del hueso del brazo. En la ficha, `entalle=False` lo apaga y `holgado` (1 = normal) lo afloja. El generador imprime la cintura antes y después.
4. **Lino** (`plano={'sup': 0..1, 'inf': 0..1}`): borra costuras, bolsas y estampados de la textura vieja; la arruga suave la pone `molde_gente.js` (`AJUSTES.arruga`).
   **Costuras** (`_pespuntes`): salen de la malla misma. Donde la tela se acaba hay dobladillo con su puntada a 2 cm; donde sigue en otra isla del desplegado hay costura (hombro, costado, manga). Van en el color y en el relieve. `pespuntes=False` las quita. La puntada del ruedo de las faldas la dibuja el molde.
5. **Postura** (`relaja`): el clip «quieto» ahora es `idle_breathe_02` (10 s) con el peso en una pierna, hombros caídos y brazos sueltos. Los pies no se mueven del piso.
6. **Final** (`acaba`): sombra propia por vértice, normales y dirección de mechón del pelo, y se quitan las caras que nunca se ven.

Otras claves de la ficha: `iris` (color de ojos), `pelo_color`, `tono`, `zapato`, `sin_tatuaje`, `sin_collar`, `cejas`, `barba3`.

### La receta de belleza (`embellece` y `embellece_cara` en `gente.py`)

La dirección es «de portada» para **personas originales**: no se imita la cara de nadie ni se usan nombres de personas reales. Las cantidades viven en la tabla `BELLEZA` (por sexo), cada persona recibe ±15 % de variación propia (semilla = su id) y una ficha puede corregirlas con `bella={...}` o apagarlas con `bella=False`.

1. **Rostro (malla).** Los huesos faciales de Rocketbox sirven de máscara (sus pesos) y de punto de referencia (su posición); la deformación se hace en reposo, antes de insignias, zonas, anteojos y animación.
   - Párpado superior girado sobre el globo (16.5° ellas, 13.5° ellos) e inferior apenas arriba: tapa 1–2 mm del iris y quita la mirada de susto.
   - Ojo 7.5 % más grande y canto externo +1 mm (ellas).
   - Nariz 12 % (ellas) / 5 % (ellos) más angosta en alas y punta.
   - Labios hacia adelante (el inferior casi el doble que el superior) y comisuras apenas arriba. La media sonrisa ya no se empuja a mano: es `EXPRESION`, una mezcla de los gestos capturados de Rocketbox (sonrisa, mejilla, ceja interior y entrecejo suelto) que queda como cara de reposo; `expresion={...}` la corrige por persona (p06, p07, p10, p13, p16, p26, p33 y p36 la llevan más marcada).
   - Ellas: quijada y mejilla baja 7.5 % más finas, cuello 5 % más fino. Ellos: mentón 1 mm al frente y quijada 4.5 % más fina, para que no se vea cuadrada. Pómulo marcado en ambos.
2. **Figura (malla y esqueleto).** Cabeza 4.5 / 3.5 % más chica, piernas 4.5 / 3.5 % más largas (se estiran igual la malla y los huesos, por eso las animaciones y la validación de pisada siguen cuadrando), cintura 8.5 / 6 % más angosta.
3. **Piel (textura).** `_empareja` quita la banda media de la textura (manchas, ojeras, lunares de 1–15 mm) y deja el poro fino y el modelado grande; `liso=0.55` en la ficha alisa además las líneas de expresión de las caras que se veían mayores. Luz pintada en pómulo, puente de la nariz, arco de cupido y bajo el ojo. El brillo real lo pone el molde: rugosidad mínima 0.40 en toda la piel y 0.27 sólo donde el canal B de `cabeza_mr` lo marca (labios).
4. **Maquillaje (textura, sólo ellas).** Cuatro paletas según la claridad de la piel (`MAQUILLAJES`: clara, media, canela, oscura): sombra champaña/bronce sobre el párpado, delineado difuminado en el borde superior de la cuenca (más grueso hacia afuera), pestañas en hebras, rubor durazno y labio rosado. Si la textura ya traía carmín fuerte se rebaja a rosa natural. `maquillaje=False` o un número (0..1) en la ficha lo apaga o lo gradúa.
5. **Cejas y barba.** Las cejas reciben pelitos en diagonal en lugar de mancha (`cejas=0.8` las dibuja cuando casi no existen). Ellos, con `barba3=True` (o 0..1), llevan barba de tres días: zona de bigote, mentón y quijada con borde difuminado, moteada, que además entra a la máscara de pelo para que brille como pelo y no como piel.
6. **Pelo.** Los bordes casi transparentes toman el color del pelo vecino, y el cuero cabelludo pintado, el de las tarjetas. Al dibujar van dos pasadas: una con corte alfa y `alphaToCoverage`, cuyo corte se compensa según el nivel de mipmap para que la melena no se adelgace de lejos, y otra fina, transparente, sólo a menos de 9 m (`AJUSTES.pelo.suave`), que suaviza las puntas. El brillo corre a lo largo del mechón (atributo `_HEBRA`).
7. **Ropa.** La tela se limpia de manchas grandes; en los vestidos del personal blusa y falda se igualan a la misma claridad para leerse como una sola pieza.
   La cabeza (que baja hasta el escote) y el cuerpo usan texturas distintas: `_cose_cuello` mide la diferencia de tono en la costura y la reparte por el cuello, para que no quede un «babero» más claro.
8. **Selección.** Las 36 fichas (`PERSONAS`) conservan sus ids `p01…p36`, el esqueleto y los clips; los cuerpos que no daban la talla (sacos, sudaderas, gorra, caras mayores) se cambiaron por variantes de los mejores (`tono`, `pelo_color`, ropa, anteojos, barba).

### Gestos y mirada

Cada GLB trae seis gestos en la cara (morph targets dispersos, unos 14 kB por persona): `parpadeo`, `sonrisa`, `cejas`, `boca`, `mira_x` y `mira_y`. Los cuatro primeros son mezclas de las claves ARKit de Rocketbox (`GESTOS` en `gente.py`, de los archivos `*_facial.fbx`); los de la mirada giran el globo del ojo 12°. `vistePersona` los echa a andar sola (`avivaCara`): parpadeo cada pocos segundos, saltitos de ojos y, a menos de 5.5 m y de frente, contacto visual a ratos con un poco más de sonrisa. A más de 12 m se apaga. Quien no se dibuja no cuesta nada. Se ajusta en `AJUSTES.gesto`.

Para pedir un gesto desde otro archivo:

```js
import { gesto } from './molde_gente.js';
gesto(obj, { habla: true });      // mueve la boca mientras habla
gesto(obj, { habla: false, sonrisa: 0.8 });
gesto(obj, { sonrisa: null });    // vuelve a su vida normal
```

### Personal

Ellas, vestido de una pieza con cinturón del tono «vivo»; ellos, camisa y pantalón. Todos llevan el bordado «IE · ISLA · LA ENCANTADA» sobre el pecho izquierdo y una placa a la derecha. El nombre de la placa y los colores por área se ponen al vestir:

```js
vistePersona(obj, { ficha, nombre: 'Valeria', camisa: UNIFORMES.spa.prenda, abajo: UNIFORMES.spa.abajo, vivo: UNIFORMES.spa.vivo });
```

`UNIFORMES` (en `molde_gente.js`, copiada en `gente.json → uniformes`) trae la paleta sugerida por zona del censo.

### Qué no hace todavía

- Los peinados son los de Rocketbox: tarjetas de pelo gruesas y pocas. Muy de cerca (menos de medio metro) se notan los planos y alguna punta cortada; no hay rizos nuevos ni trenzas.
- La cara sigue en 1024 px. Hay boca que abre, pero no dientes ni lengua: adentro hay un fondo oscuro, y `habla` mueve sílabas al azar, no las del texto. Falta que la charla llame a `gesto`.
- La falda sigue a los huesos; no es tela simulada, y al sentarse el vestido corto se levanta como una pieza.
- Las 36 personas salen de 33 cabezas distintas: p11 y p23, p07 y p33, y p24 y p26 comparten rasgos con otra tez, otro pelo u otra ropa.
- El siguiente salto (piel escaneada, pelo de hebras) pide otra base de cuerpos, no más retoque de ésta.

## 7. La vida de la gente: qué hacen, cómo se mueven y de qué platican

Nadie está quieto. Cada persona trae un carácter y un ánimo que se le notan en el cuerpo, platica con las manos, cambia de postura, voltea, se levanta y se junta con otros a hacer cosas. Todo esto corre en el navegador, sin voz ni modelo de por medio, y sólo para quien está a menos de 45 metros.

| Archivo (`web/mundo/js/gente/`) | De qué se encarga |
|---|---|
| `gestos.js` | Los gestos, uno por renglón: por dónde pasa la mano, qué hace la cabeza, qué objeto lleva |
| `caracter.js` | Las 12 maneras de ser y cómo se notan: paso, brazos, hombros, barbilla, qué tanto sonríe, sus manías |
| `movimiento.js` | Pausas al caminar, esquivar y ceder el paso, vueltas cortas de quien está parado, posturas al sentarse |
| `vida.js` | Qué hace cada quien en sus ratos: según su oficio, sus gustos, la hora y su carácter |
| `platicas.js` · `platicas_caracter.js` · `platicas_servicio.js` | Los guiones de lo que platican entre ellos |
| `actividades.js` | Los juegos y cosas que hacen juntos |
| `juntos.js` | Lo que el visitante hace con ellos: brindar, bailar, una foto… |
| `utileria.js` | Lo que traen en las manos o usan: copas, cartas, guitarra, pelota |

### Las 12 maneras de ser

Alegre, entusiasta, bromista, sereno, formal, curioso, reservado, cansado, soñador, nostálgico, gruñón y apasionado. Cada una cambia el largo del paso, cuánto se mueven los brazos y la cadera, la postura, la rapidez y el tamaño de los gestos, cuánto miran a los ojos, qué tan seguido cambian de posición y sus manías. El ánimo del día sube o baja todo eso. Casi la mitad de las veces que alguien hace algo solo, le sale una de sus manías.

### Los gestos, por familia

- **Al hablar:** explica, explica con las dos manos, encoge los hombros, no sabe, mano al pecho, señala allá o atrás, «tú», cuenta con los dedos, «así de grande», poquito, recalca, da vueltas a la idea, más o menos, «te cuento», para nada, idea, ven acá, alto ahí, shh, promesa, así fue, olas, susurra.
- **Al oír:** asiente, niega, ladea la cabeza, ríe, carcajada, ríe tapándose, sorpresa, piensa, se enternece, «no me digas», incrédulo, se inclina a oír, se echa atrás, aplaude.
- **Al saludar y quererse:** saluda, saluda de lejos o con las dos manos, reverencia, namasté, manda un beso, pase usted, da la mano, choca la mano o el puño, abraza, brazo al hombro, de la mano, corazón, mano al corazón, saludo militar.
- **Manías y descansos:** se acomoda el pelo, la manga o el cuello, se rasca la nuca, se tapa del sol, ve el reloj, se estira, bosteza, se talla los ojos, se limpia los lentes, se seca la frente, se soba el brazo, se sacude la ropa o la arena, se amarra la sandalia, revisa sus bolsas, tamborilea, se ve las uñas, tararea, chifla, baila poquito, suspira, resopla, se desespera, huele una flor, siente la brisa.
- **Con algo en las manos:** copa, vaso, café, comida, teléfono, cámara, libro, binoculares, libreta, charola, regadera, tijeras de podar, escoba, red de alberca, radio, coctelera, guitarra, pincel, malvavisco, maleta, toallas, cartas, fichas de dominó.
- **Juego, baile y yoga:** recibe, coloca y remata el balón, lanza y atrapa el disco, celebra, «ni modo», salsa, cumbia, palmas, pareja, DJ y ocho posturas de yoga.

La hora también cuenta: temprano se estiran y bostezan, a mediodía se abanican y se tapan del sol, al atardecer sacan fotos y voltean al mar, de noche miran las estrellas. Los bostezos, las risas y los aplausos se contagian al de junto.

### Lo que hacen juntos

Dónde y a qué hora: la lista `actividades` de `data/mundo.json` (después, `python3 herramientas/mundo.py actividades`). Alrededor de cada una no nace ninguna planta (`claro`, en metros).

| Qué | Cómo se juega |
|---|---|
| Voleibol de playa | Dos contra dos, con recepción, colocación, remate y marcador que cantan |
| Disco volador | Se lo lanzan; a veces se cae |
| Ajedrez gigante | Una partida famosa completa, cargando cada pieza, con mirones |
| Dominó y cartas | Cada quien piensa su jugada y pone su ficha |
| Guitarra y trío | Tocan y cantan; la guitarra se oye de verdad |
| Picnic, castillo de arena, conchas, pintura, atardecer, foto de grupo, estirarse, cata, salsa, telescopio | Cada uno con sus cosas, sus gestos y sus pláticas |

Para verlos todos a la vez, a cualquier hora: `/mundo/?juega=todo` (o `?juega=voli,ajedrez`).

### Lo que tú haces con ellos

En la plática salen botones, y también se puede decir: brindar, bailar, chocarla, choque de puños, foto, abrazo, cantar, un chiste, un secreto, estirarse, respirar, ver las estrellas, ver el mar, aplauso, «te quiero», «posa para mí». Contesta cada quien según su carácter; algunas piden haber platicado antes. Si está sentado y hay lugar, se levanta.

### Agregar algo

| Quiero… | Toco | Corro |
|---|---|---|
| Un gesto | un renglón en `gestos.js` | `gestos.cjs <carpeta> <nombre>` (lo fotografía) |
| Una plática | `platicas.js`; si depende de la manera de ser, `platicas_caracter.js`; si es del equipo, `platicas_servicio.js` | `platicas.mjs` |
| Mover un juego o cambiarle la hora | `actividades` en `data/mundo.json` | `mundo.py actividades` y `convive.cjs` |
| Un juego nuevo | un renglón en `JUEGOS` de `actividades.js` | `convive.cjs <carpeta>` |
| Algo que hacer con el visitante | un renglón en `juntos.js` | `platica.cjs` |
| Cómo se nota un carácter | `CARACTERES` en `caracter.js` | `convive.cjs` |
