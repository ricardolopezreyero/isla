<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 18 · Guía del proyecto: cómo se hacen las cosas aquí

[← Volver al README](../README.md)

Para pedir un cambio y que salga rápido. Busca tu caso en la sección 2, corre lo que dice y comprueba con la sección 5.

## 1. La idea en cuatro líneas

- **El mundo se describe en datos.** `data/mundo.json` dice qué hay y dónde. Nadie más lo repite.
- **El realismo sale de la luz.** La luz de los interiores se hornea una vez; el sol se calcula en vivo.
- **La velocidad sale de dibujar menos veces.** Mil copias de algo se dibujan de una sola pasada.
- **Un cambio sólo mueve lo que tiene junto.** Mover una villa no despeina la selva del otro lado.

```
data/mundo.json ──► herramientas/mundo.py ──► web/mundo/datos/     terreno, plano, máscaras
arquitectura.py ──► fabrica.py ──► luz.py ──► web/mundo/modelos/   edificios y su luz
                                                    │
                              web/mundo/js/  ◄──────┘              capas que lo dibujan
```

## 2. Qué quiero cambiar

Las rutas de JavaScript son dentro de `web/mundo/js/`; las de Python, dentro de `herramientas/`.

### Mover, poner y quitar

| Quiero… | Toco | Corro |
|---|---|---|
| Mover o girar un edificio | nada | `python3 herramientas/mundo.py mueve lobby 0 20 15` (metros al este, al norte, grados) y luego `… rehaz` |
| Poner o quitar un edificio | una línea de `piezas` en `data/mundo.json` | `python3 herramientas/mundo.py rehaz` |
| Cambiar o agregar un camino | una línea de `caminos` en `data/mundo.json` | `python3 herramientas/mundo.py rehaz` |
| Saber cómo se llama algo | — | `python3 herramientas/mundo.py lista villa` |
| Cambiar la forma de la isla | `estudio/geo.py` | `python3 herramientas/mundo.py rehaz` |
| **Cambiar el relieve** (lomas, barrancas, repisas, lava, dunas; terrazas, canales, cordones y pináculos del mar) | la tabla `AJUSTE` de `estudio/relieve.py`, en metros. Listas: `COLADAS` y `PINACULOS` | `python3 herramientas/mundo.py rehaz` |
| Cómo se junta el relieve con un edificio o un camino | en `AJUSTE`: `talud`, `terraza`, `camino`, `corte` | `python3 herramientas/mundo.py rehaz` |
| Un arco de roca bajo el agua | una línea de `ARCOS` en `suelo/capa_rocas.js` | nada |

`rehaz` tarda unos 10 segundos (la primera vez después de tocar el relieve o `geo.py`, de 1 a 3 minutos: talla la isla con agua y derrumbes, y lo guarda en `herramientas/.cache`). Avisa si algo quedó encimado, si un camino atraviesa un muro o si una pieza cayó al mar.
También avisa si algo flota o queda enterrado, si un yate se queda sin agua y si un camino queda muy parado (más de 20 %), ladeado o con escalón.
El terreno se aplana solo bajo cada pieza y su jardín viaja con ella. El relieve natural se pone al último, entre lo construido: bajo una pieza nunca cambia nada. Un punto de camino escrito `["lobby", 0, -17.5]` está
**amarrado**: si el lobby se mueve, el camino lo sigue. Un punto `[1200, -45]` es fijo.

### Edificios, muebles y objetos

| Quiero… | Toco | Corro |
|---|---|---|
| Cambiar un edificio | su `def` en `estudio/arquitectura.py` | `$PY herramientas/estudio/fabrica.py villa` y `python3 herramientas/estudio/luz.py` |
| **Una azotea** o un patio de máquinas ([plano completo](19-servicios-de-la-isla.md)) | `estudio/azoteas.py`: el diseño de cada techo | `$PY herramientas/estudio/fabrica.py servicio_villa` (no necesita `luz.py`) |
| **Una máquina de servicio o un tubo:** dónde está y a qué se conecta | su `@red` en `estudio/servicios_redes.py` | `python3 herramientas/estudio/servicios.py`, la fábrica de objetos con `--familia maquinas`, y `node herramientas/pruebas/servicios.cjs` |
| Cambiar un mueble | `estudio/kit.py` | lo mismo, con cada edificio que lo use |
| Cambiar o agregar un objeto chico | `objetos/familias/` y `objetos/conjuntos/` ([guía](../herramientas/objetos/LEEME.md)) | `python3 herramientas/objetos/fabrica_objetos.py --familia mesa` |
| **Que algo se pueda usar** (abrir, prender, servir, tocar) | un renglón de `objetos/usos_tabla.js` | `node herramientas/pruebas/usos.cjs <id>` |
| Cómo se mueve lo que se usa · su sonido · lo que trae adentro | `objetos/usos_obras.js` · `sonido/toques.js` · `objetos/conjuntos/usos.py` | la misma; si cambió lo de adentro, antes `python3 herramientas/objetos/fabrica_objetos.py --familia usos` |
| **A qué hora prende y apaga el servicio, y quién va** | un renglón de `gente/rutinas.js` | `node herramientas/pruebas/agua_y_luz.cjs` |
| **Cuánta agua cae, cuánto suena o cuánto vapor hay en cada nivel** | `NIVELES` en `edificios/capa_agua.js` | la misma |
| La forma de regaderas, lavabos, tarjas y tinas · dónde van sus controles | `regadera()`, `ovalin()`, `tarja()`, `tina()` en `estudio/kit.py` | `$PY herramientas/estudio/fabrica.py <edificios>`, `luz.py` y la misma prueba |
| **Agregar un apagador** | `apagador(P, x, y, z, …, zona='…')` de `estudio/kit.py`, en el edificio. Si es área común, su `zona` se agrega a su renglón de `gente/rutinas.js` | lo mismo |
| **Qué hay en un cajón** (o de qué va forrado) | su renglón en `objetos/contenido_cajones.py` | `python3 herramientas/objetos/cajones.py` y `node herramientas/pruebas/usos.cjs cajones` |
| Una cosa nueva para los cajones | su `@pieza` en `objetos/familias/cajon_*.py`, y nombrarla en el renglón del cajón | `python3 herramientas/objetos/fabrica_objetos.py --familia cajon` y la misma prueba. Si trae etiqueta impresa, además `node herramientas/materiales/ktx2.mjs` (la versión de celular) |
| **Una puerta** (hoja, marco, bisagras, chapa) | hoja y medidas: `PUERTAS`, `puerta`, `portada` y `corrediza` en `estudio/kit.py`; herrajes: `objetos/familias/puerta.py` (tallas A–D) | `$PY herramientas/objetos/fabrica_objetos.py --familia puerta`, `$PY herramientas/estudio/fabrica.py` con los edificios que la llevan, `luz.py` y `node herramientas/pruebas/puertas.cjs` (revisa 5 bisagras, 5 pernos y contra; con `fotos <carpeta>` las retrata) |
| **Una cortina, una persiana o un ventanal corredizo** | `cortinaje`, `persiana`, `ventanal` y `mando` (la botonera) en `estudio/kit.py`; dónde van: la función del edificio en `estudio/arquitectura.py`; velocidad y palabras: `objetos/capa_vanos.js` | `$PY herramientas/estudio/fabrica.py <edificio>`, `node herramientas/pruebas/vanos.cjs` y, si cambió cómo se mueven, `vanos.cjs prueba` |
| **Un mueble nuevo con cajones** | dale `clase` a sus `frentes` (o llama `guarda`) en `estudio/kit.py`, y un renglón a esa clase en `objetos/contenido_cajones.py` | `$PY herramientas/estudio/fabrica.py --cajones`, `cajones.py` (avisa cuál quedó sin contenido) y la prueba |
| Lo que dice el aviso, cuánto se abre, los colores del forro | `CAJONES`, al final de `objetos/usos_tabla.js` | la misma prueba |
| **Una bebida: su color, su vaso, su adorno, dónde y a qué hora se sirve** | su renglón en `data/bebidas.json` | `python3 herramientas/objetos/fabrica_objetos.py --familia bebidas` y `node herramientas/pruebas/bebidas.cjs` |
| Cuántos sorbos o mordidas tiene algo, cuánto tarda, cuándo lo recogen | `CLASES`, arriba en `objetos/consumo.js` | `node herramientas/pruebas/bebidas.cjs` |
| Quién atiende y qué se sirve en cada tipo de mesa | `ATIENDE` y `SITIOS`, arriba en `objetos/capa_bebidas.js` | la misma |
| Volver a colgar los cuadros de un edificio | — | `python3 herramientas/arte/muros.py villa` |
| Una escultura nueva | su función y su ficha en la sala que le toque, `arte/salas/` (las herramientas de modelar están en `arte/taller.py`; las 113 primeras, en `arte/esculturas.py`) | `python3 herramientas/arte/esculturas.py <id>` y luego `python3 herramientas/arte/reparto.py` |
| Qué escultura va en qué lugar | `GUSTO`, `LEJOS` y `TEMAS` en `arte/reparto.py` | `python3 herramientas/arte/reparto.py` (respeta lo que ya estaba bien; `revisa` sólo comprueba) |
| De qué se ve hecha una escultura | `MATERIAS` y `ACENTOS` en `objetos/capa_arte.js` | nada; para verlas juntas, `herramientas/arte/vitrina.html?ids=…` |
| Las casas del árbol | `CASAS` en `edificios/capa_casas.js` | nada |
| **Un yate** (forma, cuartos, muebles, colores) | `estudio/yates.py`: medidas en `M41` y `M58`, colores en `FLOTA` | `$PY herramientas/estudio/fabrica.py yate yate_b yate_c yate_insignia`, `python3 herramientas/estudio/luz.py` y `node herramientas/pruebas/yates.cjs` |
| El plafón, la mesa puesta o la pintura de los yates | plafón: `Nave.plafon` (un dibujo por decoración, `estilo`) · mantel: `mantel_lino` en `estudio/kit.py` · servicio de gala: `JUEGOS` en `objetos/familias/yate.py` · pintura y reflejo del agua: `barniz` en `materiales/materiales.js` | fábrica, `luz.py` con los cuatro nombres y, si cambió el servicio, `fabrica_objetos.py --familia yate` |
| **La tienda de ropa Casa Marea** (edificio, muebles, luces, espejos, su puente) | `estudio/tienda_moda.py`: medidas arriba, un piso por función (`_piso0`, el Salón de los Espejos a la orilla del agua … `_piso5`, el Salón de Noche). Dónde va la ropa lo dicen sus anclas `ropa` (tipo `barra`, `repisa`, `mesa`, `cajon`, `maniqui`, con `piso`, `sexo` y a veces `seccion`); además `probador`, `caja`, `vendedor`, `entrada`, `elevador`, `pasarela`, `seccion` (los lugares del mapa de cada piso: `_lugar`) y `directorio` (la placa donde se pinta ese mapa). El piso 0 está bajo el nivel del mar: sus muros no llevan vanos abajo de 0.42 m. Si cambian los muros de afuera, se acomoda su caja en `estudio/luz.py` para que el centro de una celda caiga dentro del muro. El vano de la baranda del muelle está en `estudio/llegada.py` | `$PY herramientas/estudio/fabrica.py tienda_moda`, `python3 herramientas/estudio/luz.py tienda_moda` y `node herramientas/pruebas/tienda.cjs` |
| **Un espejo** (colgado o de pie, en cualquier edificio, casa del árbol o a la intemperie) | `data/mundo.json` → «espejos»: a qué se cuelga (`en`: un tipo de pieza, un id, `casa1`…`casa6` o `mundo`), dónde, hacia dónde ve, medidas, forma (recto, arco, redondo), marco, luz y `pie`. Luego `python3 herramientas/mundo.py espejos`. Dónde cabe uno: `python3 herramientas/estudio/espejos.py yate 0,-8,3 0.8x1.95`; en las casas del árbol, `espejos.cjs busca=casa1@0,3`. La pieza la hace `luz/marcos_espejo.js` | `python3 herramientas/estudio/espejos.py revisa` y `pruebas/espejos.cjs todos` |
| **Cuáles espejos reflejan, cada cuánto y con qué nitidez** | `luz/vigia_espejos.js` decide (cerca, de frente, cuánto llena la pantalla, nada en medio); cuántos a la vez, hasta dónde y cuánta gente entera sale en ellos: `nucleo/ajustes.js` → `espejos`. El reflejo es `luz/espejo.js`; quien se ve en uno se arregla y se mira: `luz/capa_espejos.js` | `pruebas/espejos.cjs gente` y `costo`, en las tres calidades |
| **Una prenda nueva con un corte que ya existe** (otro color, otra tela) | un renglón en `data/ropa.json`, dentro de su corte: `[nombre, tela, estampado, color, segundo, tercero, {V vivos, F forro, M botones, L suela, p precio}]` | `python3 herramientas/ropa/catalogo.py && node herramientas/ropa/fotos.cjs && node herramientas/precios.mjs` · sale sola en la tienda, en su piso |
| **Un corte nuevo** (otra forma) o una costura, bolsa, cuello, botón | su `pon(...)` en `ropa/prendas.py` (medidas y `trazos`); los trazos y lo cosido encima viven en `ropa/borda.py`, el corte de las orillas en `ropa/corte.py`, los zapatos en `ropa/zapatos.py`. Lo que va suelto por fuera (chaqueta, cárdigan, blazer) dice `d["fuera"]`: la altura de su orilla; así no se faja y lo de abajo se recoge (`recogida`, en `gente/ropa.js`) | `python3 herramientas/ropa/cose.py <corte>`, luego catálogo y fotos. **Siempre verlo puesto**: `node herramientas/ropa/mira.cjs foto.png '[{"id":"v56","puesto":{"arriba":"f_entero_laguna"},"x":0}]'`; colgado no se notan el cuello ni la axila |
| **Cómo se mueve una falda** al caminar y al sentarse | `gente/falda.js` (lo hace la tarjeta gráfica, sólo en las faldas). En `data/ropa.json`: `"abre": [dónde, qué tan ancha, cuánto sube de la rodilla]` si trae abertura, `"vuelo": 3` si es de volantes. Lo vigila `faldas.cjs` |
| **Las costuras**: la entrepierna del pantalón, el cuello de la camisa y la solapa del saco | `gente/costura.js`. En `data/ropa.json`: `"cuello": 1` si abraza el cuello (menos si va flojo) y `"solapa": 1` si es saco. Lo vigila `costuras.cjs` |
| **Cómo se acopla la ropa a cada cuerpo** (aquí no hay tallas) | `gente/medida.js`: cada prenda se cortó sobre el cuerpo base y se mueve lo mismo que la piel de quien la trae; `SOBRA` es cuánto puede sobrar en la cintura. Un corte amplio a propósito lleva `"suelto": 1` en `data/ropa.json`. Los brazos se abren para no meterse en la falda: `separaBrazos`, en `gente/pose.js` | `node herramientas/pruebas/ajuste.cjs` |
| **Que el avatar mire a los ojos mientras se viste o se diseña** | `cara.fija` (`gente/molde_gente.js`); la prende la vitrina de `gente/capa_yo.js` | nada |
| Una tela o un estampado | `ropa/telas.py` (dibujo y tamaño en metros); cuánto brilla, `TACTO` y `BRILLO` en `gente/ropa.js` | `python3 herramientas/ropa/telas.py` y fotos |
| **Renovar la tienda**: qué se exhibe en los maniquíes, en qué piso va cada cosa | `EXHIBE` y `pisoDe` en `objetos/capa_tienda.js`; lo demás se reparte solo: toda prenda del catálogo queda en algún mueble | `node herramientas/pruebas/compras.mjs` dice si falta alguna por exhibir |
| El mapa de cada piso y la pasarela | `objetos/tienda_mapa.js` (el dibujo y la hoja), `desfila` en `objetos/capa_tienda.js`; los lugares salen de las anclas `seccion` del edificio | `compras.mjs` toca el mapa, «Llévame a donde está» y la pasarela |
| **Quién atiende en la tienda** y qué ofrece | `TIENDA` en `estudio/personas.py` (oficio, historia, cuántos: los mismos que anclas `vendedor`), `OFRECE` en `gente/capa_gente.js` (lo que dicen en cada piso) | `python3 herramientas/estudio/personas.py` y `node herramientas/pruebas/servicios.cjs` |
| Los grupos del clóset y de la tienda («Noche · gran gala», «Gala de playa»…) | `TIPOS` en `interfaz/vestidor.js` | `compras.mjs` |
| Lo que traen los maniquíes de la tienda | `EXHIBE` en `objetos/capa_tienda.js` | `compras.mjs <carpeta>` |
| **Dónde está cada yate y cómo se llama** | su línea en `data/mundo.json` (`yate_laguna`…); con él se mueven pasarela, cabos y defensas. El letrero lo da `letra` (`NOMBRES` en `objetos/familias/yate.py`) | `python3 herramientas/mundo.py rehaz` y `yates.cjs` |
| Quién trabaja a bordo, dónde y haciendo qué | el lugar y sus gestos: `tripulacion()` en `estudio/yates.py` · nombres y uniforme: `TRIPULACION` en `estudio/personas.py` | fábrica (lo primero) · `personas.py` (lo segundo) |

Si cambian los **muros** de un edificio: fábrica → `luz.py` → `muros.py` → `mundo.py rehaz`, en ese orden.

### Cómo se ve

| Quiero… | Toco | Corro |
|---|---|---|
| Un material en toda la isla | su receta en `materiales/materiales.js` | nada |
| Sol, cielo, niebla y tono según la hora | `luz/cielo.js` | nada |
| **Poner una luz de afuera**, o cambiar cómo son los faroles, velas y antorchas | la lista `luminarias` de su capa, o `K.luminaria` en el edificio; la familia está en `luz/luminarias.js` ([cómo](19-cielo-oscuro.md)) | `node herramientas/pruebas/luces.cjs`: ninguna luz mira al cielo |
| Las nubes: cuántas, altura, tamaño, velocidad, sombra y cuántas a cada hora | la tabla `NUBES` de `luz/nubes.js` (también se mueven en el panel) | fotos a 7, 13, 18 y 22 h |
| Las estrellas y la Vía Láctea · cuántas por equipo | `luz/firmamento.js` · el renglón `estrellas` de `nucleo/ajustes.js` | fotos a las 22 h desde playa, mirador y mar |
| La forma de las nubes · cuánto pesan por equipo | `luz/nubes_glsl.js` · el renglón `nubes` de `nucleo/ajustes.js` | `frio.cjs`, y comparar con `?nubes=0` |
| Los interiores más claros o más oscuros | `HORNO.ajuste` en `luz/horneada.js` | nada |
| El acabado de cámara (halo, grano, contraste) | `luz/revelado.js` y `luz/tono.js` | nada |
| El agua del mar (color, olas, luz bajo el agua) | `mar/mar.js` | nada |
| Una textura escaneada nueva | `materiales/prepara.py` | `python3 herramientas/materiales/prepara.py <id>` y `node herramientas/materiales/ktx2.mjs` |

### El aparato de cada visitante

Al entrar se mide la gráfica una décima de segundo y con eso se escoge la calidad. Después, con la isla ya puesta, se va guardando en el aparato lo que más se usa, para que la siguiente visita casi no baje nada.

| Quiero… | Toco | Corro |
|---|---|---|
| Qué calidad le toca a cada aparato | `nucleo/aparato.js` (`REFERENCIA` es lo medido en la Mac de Ricardo; lo demás es regla de tres) | `aparato.cjs`; con `cuadros` vuelve a medir la referencia |
| Cuánto se guarda (100 MB, y nunca más del 20 % de lo libre) y cuándo se detiene | `nucleo/alacena.js` | `alacena.cjs` |
| Qué se guarda primero | nada a mano: sale de pasear por los lugares del mapa | `ISLA_GPU=1 node herramientas/precarga.cjs frecuentes` |

La huella de cada archivo (`datos/huellas.json`) se escribe sola al publicar: si algo cambió, se baja otra vez. Con datos de celular o con ahorro de datos no se adelanta nada. Lo guardado se ve y se vacía en Ajustes.

### Las nubes

Las nubes no se calculan completas en cada imagen: se dibujan sobre una **bóveda**, un pedacito por imagen, y al terminar la bóveda nueva se funde
con la anterior. Entre una y otra, el viento las sigue corriendo. Así el trabajo va repartido (más nubes sí cuestan más, pero poquito en cada imagen) y no brincan al voltear.

- **Color y hora.** La bóveda guarda cuánta luz recibe cada nube, no su color; el color se pone en vivo según el sol, el cielo y la luna.
- **Sombra y reflejo** salen de las mismas nubes, en dos imágenes chicas: una la leen los materiales y el mar (`sombraNube`), otra el mar (`conNubes`). No hay luces nuevas.
- **La corona del volcán** es aparte: jirones sueltos que rodean la cima (columna «corona» de `NUBES.horas`): pasan de lado con el viento, sólo a ratos, y siempre dejan ver el cráter.
- **De noche el cielo se despeja** (pedido de Ricardo): las nubes se van tras el ocaso y regresan al amanecer; sólo quedan unas cuantas, bajas y lejanas, sobre el mar. Está en la misma tabla.
- **Al abrir** se pinta primero una bóveda chica; la completa la releva en los primeros segundos, sin que se note.
- **Las estrellas** del catálogo están en su lugar, color y brillo verdaderos; el polvo tenue que les da profundidad es sorteado y sigue a la Vía Láctea. Ninguna mide menos de un par de puntos de pantalla: si se hace más chica, hierve al girar.

### Naturaleza, gente y sonido

| Quiero… | Toco | Corro |
|---|---|---|
| Una especie de planta | su receta: `naturaleza/especies.js` (o `flora.js` si es palma, árbol o de las primeras); se arma con las herramientas de `malla.js` | `?vivero=1`, y su nombre bonito en `NOMBRES` de `herramientas/censo.cjs` |
| Una hoja, fronda o flor nueva para las plantas | `herramientas/materiales/flora_hojas.py` | `python3 herramientas/materiales/flora_hojas.py` |
| Cómo se dibujan las plantas (distancias, cambio de detalle) | `naturaleza/enjambre.js` y los radios en `capa_vegetacion.js` | `mide.cjs` y `capas.cjs baja vegetacion` |
| Dónde crece cada cosa | `naturaleza/capa_vegetacion.js` (las listas por ambiente, en `MONTE`) | `vecindad.cjs` |
| **Los frutales**: cuántos y en qué zona | un renglón de `frutales` en `data/mundo.json` (la suma es 594, 99 de cada tipo) | `python3 herramientas/mundo.py frutales` y `frutales.cjs` |
| Los frutales: cuántas frutas, cuánto tardan en volver a salir, la forma de cada árbol y de cada fruta | `naturaleza/frutales.js` ([ficha](#los-frutales)) | `frutales.cjs` |
| Una especie del mar (pez, raya, tortuga, coral, estrella…) | una fila en `mar/especies.js`; si es coral o animal de fondo, también su figura con el mismo nombre en `mar/corales.js` o `mar/invertebrados.js` | nada |
| Dónde hay arrecife, arena o pasto marino, y los grandes cardúmenes | `mar/sitios.js` | `capas.cjs baja arrecife` |
| El Jardín de Coral (especies de otros mares: filas con `mar` en `mar/especies.js`) | qué hay y cuánto: `PLANTEL` en `mar/coleccion.js`, con la figura ahí mismo · dónde y sus peces: `COLECCION` en `mar/sitios.js` | `capas.cjs baja arrecife` |
| Cuánto color se come el agua (el rojo primero) · la arena del fondo | `atenua` y `traga` · `fondoMar`, en `mar/mar.js`: lo usan arena, piedra, coral y peces | fotos en alta, a 1 m y a 15 m |
| Cómo se mueven los peces · cómo se siembra el fondo | `mar/peces.js` · `mar/jardin.js` | `capas.cjs baja arrecife` |
| El pasto · las rocas | `capa_pasto.js` · `suelo/capa_rocas.js` | nada |
| **Una mariposa nueva** | un renglón en `data/mariposas.json`: nombre, sección (`z`), forma del ala (`f`, catálogo en `fauna/alas.py`), tamaño (`mm`), cómo vuela (`v`), tornasol (`iris`) y el dibujo de sus alas (`A` delantera, `T` trasera; `a` y `t`, por debajo). Caben 20 por sección | `python3 herramientas/fauna/mariposas.py <sección> --lamina /ruta` (mirar la lámina) y `fauna.cjs` |
| Cómo vuela cada tipo de mariposa · qué hacen de repente (cruzar, perseguirse, acompañarte, el charco) | `VUELOS` y `pasa` en `naturaleza/mariposas.js` | `fauna.cjs` |
| Dónde empieza y acaba cada sección de mariposas | `ALREDEDOR` en `naturaleza/secciones.js` | `fauna.cjs` |
| **Un ave nueva** (o colibrí, o búho) | su renglón en `data/aves.json` (medidas del cuerpo, alas, cola y vuelo) y su plumaje: una función con el mismo `id` en `fauna/aves.py`; si cruza el cielo, sus horas en `calendario.js`; si canta, su voz en `CANTOS` de `sonido/capa_sonido.js` | `python3 herramientas/fauna/aves.py --lamina /ruta` y `fauna.cjs` |
| **A qué hora vuela cada ave** (el máximo del día es a las 15:33) | `naturaleza/calendario.js`, y nada más ahí | `fauna.cjs` |
| Dónde vive cada búho · cada cuánto ululan | `buhos` en `data/aves.json` (especie, este, norte) y luego `aves.py` · `naturaleza/buhos.js` | `fauna.cjs` |
| Los pajaritos, los colibríes, las luciérnagas | `naturaleza/pajaritos.js` · `colibries.js` · `luciernagas.js` | `fauna.cjs` |
| **Un búho**: su cuerpo · su cara, sus ojos y sus plumas sueltas | `torso`, `cabeza`, `pluma` y `pie` en `data/aves.json`; cómo se arma, `naturaleza/cuerpo_buho.js` · `fauna/caras_buho.py` (se corre con `fauna/aves.py`) | `fauna.cjs` y retratos con `capas.fauna.retrata(…)` |
| Qué parvadas pasan cerca a las 15:33 (distancia y lado) | la segunda tabla de `naturaleza/calendario.js` | `fauna.cjs` (cuenta las que caben en un cuadro) |
| Cómo se articula y se pinta un ave de cerca | `naturaleza/plumas.js` | retratos con `capas.fauna.retrata(…)` |
| Quién vive aquí, su historia y su oficio | `EQUIPOS` en `estudio/personas.py` | `python3 herramientas/estudio/personas.py` |
| Dónde está y qué hace cada quien | `gente/capa_gente.js` | nada |
| Ir caminando con alguien | `gente/compania.js` (caminar juntos) y `gente/rutas.js` (por dónde) | `node herramientas/pruebas/paseos.cjs` y `platica.cjs` |
| Los colores de la ropa de las visitas y del uniforme | `PALETA`, `ABAJO`, `ZONA_COLOR`, `PANTALON`, `VIVO` en `estudio/personas.py`; cuántos se sientan de noche en las fogatas, `EN_FOGATA` en `gente/capa_gente.js` | `python3 herramientas/estudio/personas.py`, luego `node herramientas/pruebas/gentio.cjs` y `convive.cjs` |
| Pláticas entre habitantes | `gente/platicas.js` y `gente/platicas_caracter.js` | `node herramientas/pruebas/platicas.mjs` |
| Un gesto, un carácter, un juego en grupo o algo que hacer con el visitante | [docs/14](14-habitantes-y-charla.md), sección 7 | `convive.cjs` |
| **Cómo pone la mano, los ojos o los labios una persona de cuerpo completo** | `gente/fino.js` (`MANOS`, `CUANDO`, `EN_MANO`, `BOCA`) | `AVATAR_DIR=<carpeta> node herramientas/pruebas/gestos.cjs <carpeta> <gesto> v56,v55` |
| **Agregar personas** (más cuerpos distintos, menos repetidas) | nada aquí: se hacen y se publican en avatar.capitaltorreon.com y salen solas | allá, `fabrica/web/isla_todas.sh` ([docs/14](14-habitantes-y-charla.md), sección 1) |
| **El pelo cabello por cabello, los ojos y la piel de cerca** (uno mismo y quien tiene enfrente) | cómo se hace: `gente/pelo_fino.js`; cuántos cabellos, a cuántas personas y a qué distancia: el renglón `fino` de `nucleo/ajustes.js` | `gente.cjs <carpeta> alta 4 1` (lo compara con los otros cuerpos) y `gentio.cjs`; `?sinfino=1` lo apaga |
| **Cómo se ve la gente de cerca: tono de piel, poro, iris, orilla del pelo** (versión 8 del molde) | tono, poro y ojos: `AJUSTES` y el renglón `fina` de `gente/molde_gente.js`; los pelitos de la frente, la sien y la nuca: `vello` en `gente/pelo_fino.js` (`VELLO`, qué parte de los cabellos son) | `ISLA_GPU=1 AVATAR_DIR=<gente> node herramientas/estudio/cerca.cjs hoja.jpg v72,h457,v51 cara,ojos,perfil` antes y después; con `VE='estudio.cuesta()'` dice cuánto tarda en dibujarse |
| **Las fotos de los avatares en la portada** y el avatar en grande que se gira | luz y encuadre: `web/estudio.js` (los dos salen de ahí) | `ISLA_GPU=1 node herramientas/estudio/minis.cjs` (1 min; se repite si el Avatar estrena personas) |
| **Cuándo sale la versión completa y cuándo la ligera** | `NIVELES` en `gente/multitud.js` | `node herramientas/pruebas/gentio.cjs` |
| Cuántos hombres y cuántas mujeres hay | `HOMBRES` en `estudio/personas.py` (0.5 es la mitad) | lo mismo |
| **Las personas de verdad: cómo se ven, el chat privado, sus topes** | `social/` y `src/plaza.js` ([docs/20](20-visitantes-chat-y-controles.md), sección 8) | `plaza.mjs`, `plaza_ataques.mjs` y `visitantes.mjs` |
| **Cuánta gente junta aguanta, y el plan para un concierto de miles** | `TOPES` en `src/plaza.js`; el plan, en [docs/21](21-modo-funcion.md) | `multitud.mjs` (antes y después) |
| **El aviso de privacidad, los términos o lo que se acepta al entrar** | `web/privacidad/`, `web/terminos/`, la fecha en `nucleo/acuerdo.js` ([docs/20](20-visitantes-chat-y-controles.md), sección 7) | `privacidad.mjs` y `puerta.mjs <carpeta>` |
| La voz de los habitantes | se quitó; está en `archivo/voz` | [docs/14](14-habitantes-y-charla.md), sección 4 |
| Cuerpo o cara de **una** persona | su ficha en el Avatar (`fabrica/personas/`), no aquí | allá |
| Un sonido | `sonido/capa_sonido.js`; el ruido de fondo, `sonido/taller.js` | nada |

### Llegada, textos y rendimiento

**Quién llega de un anuncio** (todo vigilado por `pruebas/de_tiktok.mjs`, `pruebas/recibe.cjs`, `pruebas/primeros.mjs` y `pruebas/pasos.cjs`; el camino completo con tiempos: `pruebas/recorrido.cjs`)
- Qué se le dice a quien viene de cada video, en la portada, en el vuelo y en el muelle: `nucleo/recibe.js`. Cada video lleva su liga, con `utm_content=` y su clave de esa tabla.
- Qué avatares salen primero en la portada: `PRIMEROS`, en `nucleo/primeros.js`. Los demás se acomodan solos sin que queden dos parecidos juntos.
- Qué botones se ven en la primera visita, en la segunda y en la tercera: `nucleo/visitas.js`. Para verlo: `?visita=1`.
- Qué se baja durante el vuelo y no antes de abrir (relieves, cuadros en miniatura, lo de adentro de los yates): `nucleo/despues.js`. Con internet de 12 megas se abre en 15 segundos en vez de 20. Lo vigila `pruebas/despues.cjs`.
- En la portada baja primero el avatar que se está viendo y después la isla (`primeroElla`, en `web/index.html`): juntos, el avatar tardaba 18 segundos con internet de celular.

| Quiero… | Toco |
|---|---|
| Dónde aparece quien entra, o un lugar del mapa | `nucleo/lugares.js` |
| La pantalla de carga: sus palabras y cómo se desvanecen | las palabras en `web/mundo/index.html` (`#isla-va`), lo demás en `interfaz/pantalla.js` (los números salen solos del censo) |
| El vuelo de la primera vez | `interfaz/llegada.js`: `RUTA` por dónde pasa, `MIRA` a dónde ve, `DE` a qué hora empieza |
| El Muelle de Bienvenida | `herramientas/estudio/llegada.py`, y después `python3 herramientas/estudio/fabrica.py muelle_llegada` |
| Poner otro mapa gigante | una pieza de tipo `portal` en `data/mundo.json`, y `python3 herramientas/mundo.py rehaz` |
| Que un mapa lleve a un lugar más | un renglón de `nucleo/lugares.js` (con `al`; si trae `secreto`, no sale en ningún mapa) |
| Cómo se viaja de un lugar a otro | `interfaz/viaje.js` (`mundo.viaja(punto)`: siempre por ahí, nunca moviendo al jugador a mano) |
| Volver a donde uno se quedó | `nucleo/sitio.js` (se guarda en el equipo del visitante, no en el servidor) |
| **Una foto de la galería** (`/galeria`): cuál, desde dónde, a qué hora, su título; en las de personas, su ropa y sus rasgos | su renglón en `data/galeria.json`; luego `ISLA_GPU=1 node herramientas/estudio/galeria.cjs <id>` (con `PRUEBA=<carpeta>` sale chica, para escoger) y `node herramientas/pruebas/galeria.cjs` |
| Cómo se ve la galería: filtros, visor, segundos por foto (`CADA`) | `web/galeria/index.html` |

**Para verlo otra vez como si fuera la primera:** `?llegada=1`. Con `?sitio=0` no recuerda ni guarda el lugar: así corren las fotos y las pruebas.
| Botones, fichas y textos en pantalla | `interfaz/ui.js` y `web/mundo/mundo.css` |
| Teclas | `nucleo/jugador.js` |
| Botones de los controles (PlayStation, Xbox, Nintendo, Wii) | `ACCIONES` en `nucleo/control.js` ([docs/20](20-visitantes-chat-y-controles.md), sección 6) |
| El código QR, la invitación y la foto de la pantalla | `interfaz/comparte.js` ([docs/20](20-visitantes-chat-y-controles.md), sección 5) |
| La hoja de Ajustes | `interfaz/ajustes_hoja.js` (lo que se escoge se guarda con `nucleo/gustos.js`) |
| Que pese menos o se vea mejor por equipo | una celda de `nucleo/ajustes.js` |
| Que un edificio no haga esperar al entrar | nada: `fabrica.py` aparta sus muebles y lo de adentro (`villa.det.glb`, `villa.fino.glb`) y antes de abrir sólo se baja lo que se alcanza a ver desde donde uno aparece |

### Precios, contratar y las cuentas

| Quiero… | Toco | Corro |
|---|---|---|
| **Cambiar un precio** (villa, cuarto, yate, platillo, bebida, spa, experiencia) | su número en `data/precios.json`; es el único lugar | `node herramientas/precios.mjs` y `node herramientas/pruebas/cuentas.mjs` |
| Qué avatares se venden y a cuánto | `avatares` en `data/precios.json`: los rangos de la versión 7 (`mujeres` 7.N, `hombres` H400+N) | `node herramientas/precios.mjs` y `cuentas.mjs` |
| Cambiar el descuento de apertura, su nombre o el tipo de cambio | `descuento` y `usd`, arriba en `data/precios.json` | lo mismo |
| Vender algo nuevo | un renglón en `articulos` de `data/precios.json`, con su `foto` | lo mismo |
| La foto de un platillo o una bebida · de una villa, un ala o un yate | `herramientas/fotos_precios.cjs` · `herramientas/fotos_lugares.cjs` | `node herramientas/fotos_precios.cjs carta c_ramen` · `… lugares villa_12` |
| La hoja de Contratar, la ficha y el recibo | `interfaz/contrata.js` | `contrata.mjs` |
| La facturación y la tarjeta, en Ajustes | `interfaz/facturacion.js` | `contrata.mjs` |
| Las preguntas de Sugerencias y comentarios, o lo que contesta al mandarlas | `nucleo/preguntas.js` (agregar una pregunta también pide su columna: migración nueva) | `comentarios.mjs` |
| A dónde llegan, cuántos correos por hora y por día, el resumen del día 1 | `src/comentarios.js` (sale por el buzón de la casa, enlace `CORREO` en `wrangler.jsonc`) | `comentarios.mjs` |
| Quién puede contratar qué, cuántos lugares a la vez, cuántas compras al día | `TOPE` en `src/cuentas.js` | `cuentas.mjs` |
| El tablero de Ricardo | sección «Cuentas de la isla» de `web/proyecciones/` (lee el `libro`) | `cuentas.mjs` |

**Cómo funciona.** La página nunca decide un precio: manda qué quiere y el precio que vio; el servidor pone el de la lista y, si no coinciden, avisa. Cada compra es un renglón en `compras` (a nombre de la cuenta, no del avatar) y suma en `libro` (por día y por artículo, sin nombres). «Borrar todo lo mío» borra las compras; el libro se queda y siempre cuadra. Lo que ya está servido en las mesas es cortesía; lo que se contrata es lo que se pide.

**El día que se cobre.** Dos lugares: `paga()` en `interfaz/contrata.js` abre la ventana del banco, y `contrata` en `src/cuentas.js` confirma el pago antes de apuntar (hoy contesta `sin-cobro` si el total no es cero). Después se baja `descuento.por` y se pone `cobro: true`, y se quitan de la portada (`web/index.html`) los dos renglones que dicen «Por apertura». Antes hay que cambiar los términos, el aviso y la fecha de `nucleo/acuerdo.js`. Nunca se escribe ni se guarda un número de tarjeta en la isla.

### Las cosas que se usan

Te acercas a algo, lo miras y sale un aviso («Abrir el cajón») con un puntito dorado encima. Se usa con **E**, con clic o con un toque,
y se queda como lo dejaste durante toda la visita. Es un solo sistema: todo entra por `mundo.interacciones`, igual que los asientos y las regaderas.

- **Agregar un uso es copiar un renglón** de `usos_tabla.js`: qué objeto, qué dice el aviso, qué obra lo mueve y qué suena. Todas las copias de ese objeto en la isla responden desde ese momento.
- **No cuesta si nadie usa nada.** Cada cuarto de segundo se pregunta sólo por lo que hay a 3 metros. Al usar algo se saca esa copia de su lote, se arma su pieza suelta (pasa por `estrena`) y se esconde a los 15 metros sin olvidar cómo quedó.
- **Prender y apagar** no agrega luces: `mando` le dice a los materiales que brillan cuánto brillar cerca de un punto, y `capa_luces.js` baja o sube ese foco. Las de afuera van por circuito: `mundo.capas.luminarias.pon(zona, 0…1)`, y `null` las devuelve a la hora ([zonas](19-cielo-oscuro.md)).
- **Lámparas, velas y teles prendidas se recuerdan** (`objetos/usos_memoria.js`), igual que las llaves y los apagadores.
- Si cambian las medidas de un mueble en `estudio/kit.py`, se cambian también en `objetos/conjuntos/usos.py` y en la `caja` de su renglón.

### Cortinas, persianas y ventanales

Cada vano declara un ancla `vano` y cada cuarto **dos** botoneras (`mando`): una junto a la ventana y otra junto a la cama o la entrada. Un botón abre
del todo y el otro cierra del todo; picarle mientras corre lo detiene, y picarle otra vez en el tope lo deja a la mitad. No suenan. Con la tela cerrada el
cuarto queda en penumbra (`TAPA` en `materiales/mando.js`), el cristal cerrado no se atraviesa y un ventanal nunca aprieta a quien va pasando.
Lo que corre tiene que ir en `cortina`, `velo`, `persiana`, `vidrio_corre` o `bronce_corre`: son los únicos materiales que saben moverse, y lo hacen
en el sombreador, sin una sola llamada de dibujo más. Hasta 12 vanos movidos se ven a la vez, los más cercanos.
Para verlos sin cargar la isla: `node herramientas/pruebas/vanos.cjs estudio <carpeta> villa` retrata cada cuarto abierto, con velo, a la mitad, cerrado, su
motor y sus dos botoneras. Y una sola `fabrica.py` a la vez: dos al mismo tiempo se pisan `indice.json` y un cuarto se queda con sus botones de antes.

### Los cajones y lo que guardan

Todos los cajones y puertas de los muebles de la isla se abren (unos 19 mil frentes). Adentro hay cosas que se toman: vienen a la mano, se giran
arrastrando (con el ratón, apretando; con el dedo, tal cual), se lee su ficha, hacen lo suyo con un clic o un toque, y al soltarlas (**E**, el botón
o alejarte dos pasos) regresan solas a su lugar exacto. **No hay bolsa ni forma de llevárselas, a propósito.**

- **Tres tablas y ninguna se escribe a mano dos veces.** El mueble dice dónde está cada frente (`modelos/cajones.json`, sale de `kit.py`); `contenido_cajones.py` dice qué guarda, un renglón por cajón; la fábrica lo acomoda y escribe `modelos/objetos/cajones.json`. Si un mueble cambia de medida, el cajón y su contenido se ajustan solos.
- **El renglón**: `"buro_ella 1": ("vino", "bruma_lavanda crema_manos / novela:jardin|cartas antifaz_seda:champana")` = forro, fila del fondo / fila de enfrente. Con `|` se turnan las variantes, para que dos cuartos vecinos no sean iguales. Las divisiones se ponen solas. La fábrica avisa si algo no cabe, se repite en el mismo cuarto o queda vacío.
- **Cerrados no cuestan nada.** El programa (`cajones.js`, `tesoro.js`) y las tablas bajan al acercarse a un edificio con cajones y cada cosa al abrir el primero que la tenga. Un cajón abierto son cuatro o cinco llamadas: todo lo de adentro sale junto con el material `tesoro` (`objetos/tesoro.js`), que lleva escrito en cada vértice si es seda, plata o piel. La cosa en la mano son una o dos más.
- **El frente pintado** se borra con `recortes` (`materiales/mando.js`) mientras el de verdad está abierto. Hay seis abiertos a la vez: el séptimo cierra solo al más viejo.
- **La gracia de cada cosa** (`gracia` y `parte` en su `@pieza`): la tapa abre, la brújula apunta al norte, el reloj da la hora de la isla, el perfume rocía, la lupa acerca. Las hace `enMano` en `objetos/cajones.js`.

### Lo que se acaba: bebidas y comida («consumo»)

Lo que se toma o se come lleva la cuenta en un solo lugar, `objetos/consumo.js`: cuántas porciones tiene, cuál va, cuándo se acabó, quién se lo lleva y si traen otro. No dibuja nada; quien dibuja sólo lee `queda` (de 1 a 0, baja sin brincos) o `va` (0, 1, 2, 3 mordidas).

| Paso | Se escribe | Pasa |
|---|---|---|
| Se sirve | `c = consumos.abre('mesa4:hamburguesa', { clase: 'comida', que: 'hamburguesa' })` | `c.estado` = `servido`, `c.queda` = 1 |
| Un sorbo o una mordida | `consumos.toma(c)` y `consumos.avanza(dt)` cada cuadro | `c.va` sube de uno en uno; `c.queda` baja continuo |
| Se acaba | solo, al tomar la última porción | `acabado`; en unos segundos alguien lo recoge (`recoge`, `retira`) o se lo lleva el reloj si nadie lo ve |
| Otro igual, u otra cosa | `consumos.pide(c)` o `consumos.pide(c, 'paloma')` | cuando ya se llevaron el vacío llega el nuevo, lleno (`repone`) |
| La gente de lejos | `aSuPaso(quién, hora, clase)` | pura cuenta: por dónde va, sin simular a nadie |

Cuántas porciones y cuánto tarda cada cosa: la tabla `CLASES`, arriba en ese archivo.

### La carta: los platillos

49 platos, cada uno en cinco estados (entero, una, dos y tres mordidas, vacío), amasados por código en `herramientas/platillos/`: ingrediente por ingrediente, con su mordida de dientes o su bocado de tenedor. Todos comparten un solo material y un solo par de imágenes, así que la isla entera los dibuja en una o dos llamadas.

| Quiero… | Toco | Corro |
|---|---|---|
| Cambiar un plato | su función en `platillos/cocina_*.py` (parrilla, mexicana, mar, mundo, dulce) | `python3 herramientas/platillos/fabrica.py burger_wagyu` y `node herramientas/platillos/fotos.cjs foto.png "platos=burger_wagyu.0,burger_wagyu.2&col=2"` |
| **Un platillo nuevo** | una función con `@platillo(…)`: nombre, clase, a qué horas se sirve, si se come con la mano y si echa vapor; se amasa con lo que ya hay en `despensa.py` y `piezas.py` | lo mismo, luego `python3 herramientas/objetos/fabrica_objetos.py --familia platillos` (catálogo) y `platillos.cjs` |
| Una superficie nueva (costra, salsa, pan…) | `platillos/atlas.py` | `python3 herramientas/platillos/atlas.py`, la fábrica completa y `node herramientas/materiales/ktx2.mjs` |
| Cómo brilla la comida, qué tanto se le mete la luz | `materiales/comida.js` | nada |
| **Dónde va un plato** | `o.pon("burger_wagyu", x, y)` dentro de un conjunto: sólo aparta el lugar, el plato lo pone la capa | la fábrica de esa familia |
| **Qué se sirve en cada lugar y a qué hora** | `SITIOS`, `PLAYA`, `CUARTO`, `CENTROS` y `POSTRES`, arriba en `objetos/capa_platillos.js` | `platillos.cjs` |
| Cuántos se ven y a qué distancia | `platillos` en `nucleo/ajustes.js` | `mide.cjs` |

De cerca baja el modelo fino, a media distancia uno ligero y de lejos uno mínimo que ya trae todos los platos juntos. Nada de esto se descarga al abrir: empieza con la primera mesa servida que se tenga cerca.
Los platos de antes están en `archivo/herramientas/objetos/familias/mesa_platillos.py`. En el catálogo: `/catalogo/?ver=burger_wagyu&estado=2`.

### El servicio: lo que un anfitrión te da

La Casa de la Alberca, los armarios del club de playa y del spa, los baúles de las villas y los carros del restaurante son un mismo sistema.
Pides algo, el anfitrión más cercano hace su gesto, la cosa llega a tu mano y la llevas contigo; se deja en el camastro, la hamaca o la silla de junto, se recoge o se devuelve.

| Quiero… | Se toca |
|---|---|
| Un objeto nuevo en una repisa o en el mostrador | se modela en `objetos/familias/servicio.py` y se acomoda en `objetos/conjuntos/servicio.py`; `python3 herramientas/objetos/fabrica_objetos.py --familia servicio` |
| Lo mismo para un carro, el atril o la mesa del chef | `familias/servicio_restaurante.py`, `familias/servicio_carros.py` y `conjuntos/servicio_restaurante.py` |
| Mover la Casa, un armario, un baúl o un carro | `herramientas/estudio/servicio.py` (cómo son) y su edificio en `arquitectura.py` (dónde van); luego la fábrica de ese edificio y `mundo.py rehaz` |
| Que se entregue algo más | un conjunto `servicio_mano_…` (cómo se ve en la mano), un renglón en `COSAS` de `web/mundo/js/objetos/usos_servicio.js` (dónde se puede dejar) y otro en `usos_tabla.js`, bloque «Servicio» |
| Quién atiende y qué dice al recibirte | su `enPieza(…, { frase })` en `gente/capa_gente.js`; sale del equipo que ya existe, no se suma gente |

Si cambió algún letrero, `impreso_servicio.webp` se vuelve a prensar con `ktx2.mjs`. Se prueba con `usos.cjs pedir_toalla,pedir_almohada,pedir_cobija`: pide, deja, recoge y devuelve.
La Casa está a 14 m de la llegada: lo suyo lleva `tarde=True` y se baja ya adentro. En calidad baja sólo se dibuja lo `esencial` (toallas, almohadas, sombreros, sombrillas, aguas); lo demás del mostrador va en `servicio_mostrador_piel`.
Regla de la casa: entre dos cosas de una repisa queda aire, cada repisa trae una sola familia de color y siempre hay 90 cm libres para pasar.

### Una bebida nueva

Copia en `data/bebidas.json` el renglón que más se le parezca y cámbiale lo que haga falta. No hay modelo que hacer: el vaso, el líquido, el hielo y los adornos se tornean en la web a partir del renglón, y de ahí salen el mundo, la carta y el catálogo.

| Campo | Qué dice | Ejemplo |
|---|---|---|
| `vaso` | cuál de los de `VASOS` (`objetos/bebidas_vasos.js`); uno nuevo es su perfil en centímetros | `"huracan"` |
| `capas` | colores del líquido, de abajo (0) a la boca (1): así se hace un degradado | `[[0,"#c4132b"],[1,"#f6a21c"]]` |
| `opaco` · `turbio` | cuánto tapa lo de atrás · de transparente como vino (0) a lechoso (1) | `0.8` · `0.6` |
| `burbujas` · `espuma` | cuántas (0 a 1) · «grosor en cm, color, de qué» (cerveza, fina, burbuja, lisa, arte_hoja, arte_corazon) | `"1.6 #fdfbf0 fina"` |
| `hielo` | `cubos 5`, `bloque`, `esfera`, `collins`, `frappe`, `frappe copete`; o `granizado: true` | `"bloque"` |
| `adornos` | lista de «qué, cuál, dónde»: los de `ADORNOS` (`objetos/bebidas_adornos.js`) | `["piña borde","sombrilla coral"]` |
| `escarcha` · `popote` · `base` | sal, azucar, chile · papel, bambu, metal, negro · servilleta, portavasos, plato, tabla | `"sal"` |
| `horas` · `zonas` | m, d, a, n · bar, playa, alberca, restaurante, villa, yate, cuarto, spa | `"dan"` |
| `detalle` | sólo si lleva muchos adornos y pesa de más: 0.6 a 1 | `0.7` |

Se ve en `/catalogo/?ver=<id>`, con un control para ir bajando el nivel (`&queda=0.4`). Cómo funciona lo demás:

- **Los conjuntos sólo apartan el lugar** (`c.pon("mojito", …)`). `objetos/capa_bebidas.js` decide qué hay ahí según la zona y la hora: el mismo lugar da siempre lo mismo, y no cambia mientras alguien lo tenga enfrente.
- **Todas se dibujan en dos llamadas** (`bebidas_lote.js`): el nivel, la inclinación y los sorbos van por copia en una imagen de datos, no en modelos distintos. A menos de 6 metros entra el modelo completo; más lejos, uno de unos 700 triángulos.
- **Lo que trae la gente en la mano** también: `gente/utileria.js` le pregunta a esta capa y sólo dibuja su copa sencilla si está lejos.
- **Servicio.** Al acabarse, va el mesero, bartender o mayordomo más cercano que ya esté por ahí; si hay una barra o un muro en medio, `gente/atajo.js` le busca por dónde pasar. No se crea gente. Si nadie puede llegar, el reloj hace lo mismo cuando volteas a otro lado.
- **Otra capa quiere servir algo:** `mundo.capas.bebidas.sirve('limonada', matriz, 'jarra7')`; así lo hacen la cafetera y la jarra.

### Los frutales

594 árboles, 99 de cada uno: limón, manzana verde, manzana roja, mandarina, toronja y aguacate. Cada árbol tiene **siempre 33 lugares** para fruta. Se arranca la que se mira; su lugar queda vacío con su rabito, a los **3 minutos con 33 segundos** exactos brota ahí mismo la nueva, y tarda **33 segundos** en crecer: flor, verde chiquita, y de su tamaño y color. Los tres números están una sola vez, arriba en `naturaleza/frutales.js`: `FRUTAS`, `ESPERA` y `CRECE`.

| Quiero cambiar… | Está en |
|---|---|
| Cuántos árboles y en qué zona | `frutales` de `data/mundo.json`; luego `python3 herramientas/mundo.py frutales` |
| Cómo se busca el lugar de cada uno (distancia a muros, caminos y otros troncos) | `naturaleza/huerta.js` |
| La forma del árbol, y tamaño y silueta de cada fruta | `naturaleza/frutales.js` (`PORTE`, `TIPOS`) |
| La piel, la flor, la mordida, los gajos y el hueso | `naturaleza/fruta_glsl.js` |
| Qué dice el aviso, cuántas mordidas, qué tan lejos se ve cada detalle | arriba en `naturaleza/capa_frutales.js` (`COMER`, `BRAZO`, `CERCA`) |
| Cómo suena arrancar, morder, pelar y partir | `sonido/toques.js` |

El tiempo es de reloj de verdad: irse lejos o dormir la pestaña no lo detiene. Para probar sin esperar: `mundo.capas.frutales.reloj.adelanta(213)`. La isla sin frutales, para comparar: `?sinfrutales=1`. Lo que arranca un visitante **no lo ven los demás** todavía; quien lo conecte escucha `frutales.al('arrancar', f)` (árbol, fruta y hora) y aplica lo ajeno con `frutales.arranca(árbol, fruta, hora)`.
### Llamar a alguien: mesero, limpieza y actividades

Con «Llamar» (tecla **R**), el timbre de una mesita, la campanilla de la villa o el teléfono del cuarto, alguien que trabaja en la isla llega caminando hasta donde esté la persona, hace lo que se le pide y regresa a su lugar.

| Para cambiar | Archivo | Se prueba con |
|---|---|---|
| Quién acude, qué dice y qué ofrece cada servicio | `gente/llamadas.js` (`SERVICIOS`, `DICE`; un renglón por opción) | `llama.cjs` |
| Cómo llega, cuánto espera, la mesita plegable, dejar en orden, llevarte a una actividad | `gente/capa_llamadas.js` (números al principio) | `llama.cjs` |
| Cada cuánto el equipo atiende a otros huéspedes, y qué hace | `gente/atiende.js` (`HACE`, `CADA`) | `llama.cjs 2` |
| La hoja, el aviso «Viene…» y el globo con botones | `interfaz/llama.js`, estilos `.ll-*` en `mundo.css` | `llama.cjs 1` |
| Lo que platica la limpieza o el guía con un huésped | `gente/platicas_servicio.js` (`# limpieza`, `# actividades`) | `platicas.mjs` |
| Por dónde camina alguien cuando no hay vereda | `gente/senda.js` (`explora`: busca del visitante hacia afuera, así siempre hay paso) y `gente/paso.js` (el caminador, el mismo de las rondas) | `llama.cjs`, `agua_y_luz.cjs` |

- **Nadie aparece enfrente.** Si alguien del oficio está a menos de 16 m, viene desde ahí; si no, entra por un punto que la persona no ve. En un cuarto cerrado toca la puerta antes.
- **No hay gente nueva:** acude quien ya trabaja en la isla y está libre.
- **Lo que se contrata en «Contratar»** llega a la mesa de junto; si no hay mesa, lo lleva un mesero con una mesita (máximo tres puestas; se recogen al alejarse 22 m). Si no se pudo entregar, se guarda como siempre.
- **Sin molestar:** alguien se acerca solo si llevas un rato quieto, una vez cada 7 minutos, y el doble si dices que no. En la hoja se puede pedir que nadie se acerque.

### Llaves, apagadores y servicio

- **Un solo lugar se acuerda de todo:** `nucleo/estados.js`. Cada llave, apagador y lámpara tiene un id que no cambia (`r:suite:0`, `z:lobby:lobby`) y un número. Las capas sólo dibujan lo que ahí dice; por eso sigue igual al alejarse, al volver y al recargar. Se olvida a las 24 horas.
- **Los botones** son de un solo sistema, `objetos/capa_botones.js`: todos se dibujan en una llamada, y gana el más cercano a donde miras o tocas. Regadera: presión a la izquierda y temperatura a la derecha. Lavabos, tarjas y tina: palanquita caliente a la izquierda, fría a la derecha.
- **El servicio** (`gente/rutinas.js`) sólo tiene áreas comunes. Si estás cerca, alguien camina y toca la placa (`gente/capa_rondas.js`); si no, el resultado sale de una cuenta y no se mueve nadie. Lo que alguien pica a mano se respeta hasta el siguiente paso de esa zona. Cuartos, villas y camarotes no están en la tabla: nadie los toca.
- **Otro nivel u otra clase de llave:** el número más grande que puede guardar está en `nucleo/clases_estado.js`; lo leen el mundo y el servidor.
- **Entre visitantes** (apagado de fábrica): `src/estados.js` y la tabla de `migraciones/0003_estados.sql`. Para prenderlo: aplicar la migración en la base y poner `"ESTADOS": "1"` en `wrangler.jsonc`. Con `"0"`, cada quien guarda lo suyo en su aparato. La hora de la isla es de cada visitante y no se comparte: una llave o una lámpara vale a cualquier hora; el apagador de un área común viaja con el paso de su rutina y sólo se aplica a quien va en ese mismo paso.

---

## 3. Probar valores en vivo: el panel

`http://localhost:8765/mundo/?panel=1` abre un panel con la hora, la luz, los materiales y cada capa.
Se mueve hasta que se vea bien y se oprime **Copiar ajustes**: dice a qué archivo va cada valor. El botón **↻** de una capa
la vuelve a leer sin recargar el mundo. También copia la posición (para `data/mundo.json`) y la vista exacta (para repetir una foto).
Quien visita la isla nunca lo descarga.

Agregados útiles a la dirección: `lugar=villa` · `hora=20` · `calidad=alta|media|baja` · `pos=e,n,rumbo` · `ui=0` ·
`solo=terreno,mar` · `sin=gente` · `gente=7` (siempre la misma gente) · `captura=1` (imagen repetible) ·
`nubes=0|1|2` (sin nubes, ligeras o completas, para comparar cuánto cuestan) · `vivero=1` (todas las plantas en fila) · `yo=v56` · `habla=<id>`.

## 4. Agregar algo que no existe: una capa

1. Un archivo `capa_<nombre>.js` en la carpeta de su tema:

```js
// RLR · Isla La Encantada — Ricardo López Reyero
// Qué es y para qué sirve, en una línea.
import { modelo } from '../nucleo/carga.js';
import { material } from '../materiales/materiales.js';
import { sorteo } from '../nucleo/sorteo.js';

export async function monta(mundo) {
  const r = sorteo(41);                    // un número propio de esta capa
  for (const p of mundo.D.piezas) {        // el plano: qué hay y dónde
    r.en(p.id);                            // azar según quién es: no depende de los demás
    // …mundo.escena.add(algo) — su grupo; se limpia solo al desmontar
  }
  return { actualiza(dt, t) { /* sin crear objetos */ } };
}
```

2. Una línea en `capas.js`. Las marcas:
   - `sombra`: `fija` (no se mueve), `mece` (viento), `viva` (camina) o `no`. De eso depende cada cuánto se rehace la sombra.
   - `afuera: true`: nunca está dentro de un edificio. Se ahorra calcular la luz de interiores.
   - `despues: true`: no hace falta para dar el primer paso. Llega cuando ya se está caminando.
3. Lo que aparezca después de abrir pasa por `await mundo.estrena(objeto)` antes de enseñarse.

Si una capa falla, las demás siguen. Si el objeto se repite, se dibuja en lote (`nucleo/lotes.js`).

## 5. Comprobar

Antes, una sola vez: `ISLA_GPU=1` usa la tarjeta gráfica del equipo. Sin ella todo funciona, pero las velocidades no valen.

| Pregunta | Orden |
|---|---|
| **¿Está todo bien?** (plano, vecindad, capas, mala red y velocidad en los dos equipos; 2 a 3 minutos) | `ISLA_GPU=1 bash herramientas/pruebas/todo.sh` |
| ¿Se ve igual o mejor? | `ISLA_GPU=1 GENTE=0 node herramientas/pruebas/fotos.cjs <carpeta>` antes y después; `HORA=21` para la noche |
| ¿Se movió algo que no debía? | `node herramientas/pruebas/vecindad.cjs` · `huella.cjs antes.json` y `huella.cjs despues.json antes.json` |
| ¿Las mariposas, las aves y los búhos hacen lo suyo? (secciones, 15:33, noche) | `node herramientas/pruebas/fauna.cjs baja` |
| ¿Alguna luz de afuera mira al cielo o no tiene tapa? | `luces.cjs` |
| ¿Algo congela la imagen por entrar sin prepararse? | `frio.cjs alta` |
| ¿La primera visita abre pronto y después aparece todo? | `telon.cjs baja` (la tanda que espera la decide `estrenaPorPartes`, en `nucleo/carga.js`) |
| ¿Se llega, los mapas llevan a donde dicen (y nadie cae al agua) y se vuelve al mismo punto? | `llegada.cjs baja` |
| ¿Abre aunque el internet falle? | `red.cjs baja` |
| ¿Corre fluido? | `mide.cjs alta` · `mide.cjs baja movil` |
| Al correr se traba: ¿en qué se va el tiempo? | `carrera.cjs alta` |
| ¿Cuánto cuesta una sola cosa? | `compara.cjs sombras` (o el nombre de una capa) |
| ¿Cada capa se quita y se pone limpia? | `capas.cjs baja` |
| ¿Se puede ir a pie de cualquier lugar a cualquier otro? | `paseos.cjs` (1 segundo, sin abrir el mundo) |
| ¿Se puede recorrer a pie cada yate, de la pasarela a todos sus cuartos, sin caerse? | `yates.cjs` (uno de cada modelo; `yates.cjs yate_brisa` prueba ése) |
| ¿Se recorre a pie la tienda, del muelle a los seis pisos, la puerta es la única salida, cabe la ropa, tienen aire los lugares del mapa y está cerrado el piso 0 bajo el mar? | `tienda.cjs` |
| ¿Se puede probar, verse al espejo, pagar y quedarse con la ropa? ¿Está exhibida toda? ¿La interior no se prueba? | `compras.mjs [carpeta] [movil]` |
| ¿Reflejan todos los espejos? ¿Sale cada quien en su lugar, con 1, 2, 3, 4, 5, 10 y 20 personas? ¿Cuánto cuestan? | `espejos.cjs [alta\|media\|baja] todos gente costo [foto=carpeta]` · **en las tres calidades**: cada una dibuja el reflejo por su camino |
| ¿Funciona invitar, caminar juntos y platicar? | `platica.cjs [carpeta de fotos]` |
| ¿Los visitantes se ven, platican en privado y borran? | `plaza.mjs` (sin pantalla) · `visitantes.mjs <carpeta>` (tres personas en pantalla) · `juntos.mjs <carpeta> 46 media` (la isla de verdad) |
| ¿Se teclea cómodo: emojis, GIF, reacciones, responder, buscar? | `comodo.mjs <carpeta>` · `gif.mjs` |
| ¿Cada avatar tiene su historia, también con los habitantes? | `avatares.mjs` (sin pantalla) · `misavatares.mjs <carpeta>` |
| ¿Se pide aceptar al entrar y quien se borra se va de verdad? | `privacidad.mjs` (sin pantalla) · `puerta.mjs <carpeta>` |
| ¿El QR se lee y la foto sale igual a la pantalla? | `comparte.mjs <carpeta>` |
| ¿El chat aguanta a alguien con malas intenciones? | `plaza_ataques.mjs` (`llaves`, `trato` o `red` para uno solo) |
| ¿Los controles hacen lo suyo? | `control.mjs` (simulados) |
| ¿Se oye, y el primer toque no congela la imagen? | `oye.cjs` |
| ¿Qué función detiene la imagen? | al abrir, `tirones.cjs`; al correr, `tirones_corre.cjs` (en la Mac) |
| ¿La gente juega, platica y se mueve? | `convive.cjs` (con una carpeta, además toma fotos) |
| ¿La comida se come, se acaba, se la llevan y traen otra? | `platillos.cjs` (no dibuja) |
| ¿Los objetos se ven finos de cerca y vuelven a lo normal al alejarse, sin pasarse del tope? | `finos.cjs alta` (`media`, `baja`; un número al final = cuántos lugares visita) |
| ¿Los frutales cumplen? (594 árboles, 33 frutas, 3:33 y 33 segundos, en el mismo punto) | `frutales.cjs` (no dibuja) |
| ¿Se puede usar todo lo que dice la tabla? | `usos.cjs` (no dibuja; `usos.cjs piano,velas` prueba sólo ésos) |
| ¿Las bebidas se toman, bajan, se acaban y alguien las recoge? | `bebidas.cjs` (`baja`, `media` o `alta`) |
| ¿Cada techo tiene lo suyo, cada tubo llega y se entra caminando a los cuartos de máquinas? | `servicios.cjs` (`servicios.cjs datos`: 1 segundo, sin abrir el mundo) |
| ¿Llaves, apagadores, lámparas y rondas del servicio hacen lo suyo y se quedan como los dejaron? | `agua_y_luz.cjs` (no dibuja) |
| ¿El servidor guarda sólo estados que existen? | `node herramientas/pruebas/estados.mjs` (1 segundo, sin red) |
| ¿Los números de la portada son los de hoy? | `node herramientas/censo.cjs revisa` |
| Capturas grandes y bonitas, cada una con su lugar y su hora | `album.cjs <lista.json> <carpeta>` |
| ¿La gente se ve bien de cerca y de lejos? | `gente.cjs <carpeta>` |
| ¿Cambia sola entre completa y ligera, y el equipo va de uniforme? | `gentio.cjs <carpeta>` |
| ¿Mide bien el aparato? ¿La segunda visita baja casi nada? | `aparato.cjs` · `alacena.cjs` |
| ¿Cómo quedó una cara, antes de instalarla? | `retratos.cjs <carpeta> v56 cara,torso,cuerpo` |
| ¿Las costuras aguantan? Pantalones que no se rasgan al caminar ni sentados, cuellos pegados al cuello y solapas enteras (todos los cortes en un hombre y una mujer; 2 minutos sin tarjeta gráfica, `CUERPOS=h101` o `CUERPOS=v64` la reparte) | `costuras.cjs` |
| ¿Alguna pierna atraviesa la falda al caminar o al sentarse? (las 57 faldas y vestidos; 3 minutos sin tarjeta gráfica, `PARTE=1/3` la reparte, `CUERPO=v58` en otra persona, `LIGERA=1` como se ve de lejos) | `faldas.cjs` |
| ¿La ropa le queda perfecta a cualquier cuerpo, sin tallas? (los 8 cuerpos de la isla, su versión ligera y 12 exagerados, con todos los cortes; 15 a 60 segundos) | `ajuste.cjs` (`FOTOS=<carpeta>` además los retrata) |
| ¿Mira a los ojos mientras se viste? | `mirada.cjs [carpeta]` |
| ¿Se abre la ropa al sentarse? (de pie no se nota) | `retratos.cjs <carpeta> v56 sentado,cintura` |

Topes que se respetan:

| | Computadora | Celular |
|---|---|---|
| Para entrar | 25 MB | 20 MB |
| Congelones de más de 0.1 s | 0 | 0 |
| Veces que dibuja | pocos cientos; 800 desde el aire | cerca de 100 a 250 |
| Mapa de sombra | 2048 | 1024 |
| Texturas | 2048 | comprimidas (`.ktx2`) |

El celular se **emula** en la computadora: sirve para comparar, no sustituye a un teléfono real.

## 6. Publicar

1. `ISLA_GPU=1 bash herramientas/pruebas/todo.sh` sin fallas y fotos revisadas a la altura de los ojos, de día y de noche.
2. Si agregaste cosas al mundo: `ISLA_GPU=1 node herramientas/censo.cjs` (los números de la portada salen de ahí, nunca se escriben a mano) y, si cambió la forma de la isla, `node herramientas/maqueta.cjs` (la isla en 3D de la portada).
   Si cambiaron capas, modelos o texturas: `ISLA_GPU=1 node herramientas/precarga.cjs` (lista de lo que se baja durante la portada). Si sólo cambió código: `node herramientas/precarga.cjs repasa` (1 segundo). Si cambiaron muchos modelos, también `… frecuentes` (4 minutos).
3. Guardar en Git y subir.
4. Desde la computadora de Ricardo, en una copia limpia de lo subido:

```bash
npm ci && env -u CLOUDFLARE_API_TOKEN -u CLOUDFLARE_ACCOUNT_ID npx wrangler deploy
```

5. Abrir [el sitio](https://isla.capitaltorreon.com/mundo/) y medirlo: `ISLA_URL=https://isla.capitaltorreon.com node herramientas/pruebas/mide.cjs alta`.
   Y que el chat sirva allá: `ISLA_GPU=1 node herramientas/pruebas/en_vivo.mjs`.
6. Si vale la pena recordarlo: `python3 herramientas/bitacora.py foto.png "Qué se ve" --frente arquitectura`.

Los navegadores guardan modelos y datos 10 minutos, y texturas y bibliotecas un día. Si un cambio de textura «no se ve», es eso.

## 7. Dónde vive cada cosa

```
data/mundo.json            EL MUNDO: piezas, caminos y tamaños. Se edita a mano.
data/servicios.json        máquinas y tubos de cada edificio. Lo escribe servicios.py; no se edita a mano.
web/mundo/js/
  main.js · capas.js         arranque y lista de capas
  nucleo/                    contrato de capas, carga, lotes, choques, jugador, lugares, ajustes, sorteo
  luz/                       sol y cielo, sombras, luz horneada, luminarias, cámara, espejos
  suelo/ mar/ naturaleza/    terreno, caminos, playa, rocas · mar y arrecife (115 especies en mar/especies.js) · plantas, pasto, animales
  edificios/ objetos/        edificios, casas del árbol, agua y brisa · objetos chicos y arte
  gente/ sonido/ interfaz/   personas y pláticas · sonido espacial · botones y fichas
  social/                    los visitantes de verdad y su chat privado (del lado del servidor, src/plaza.js)
  materiales/                la única biblioteca de materiales
  desarrollo/                el panel de ajustes
web/mundo/{datos,modelos,tex}   lo que producen las herramientas. No se edita a mano.
herramientas/
  mundo.py                   mover, revisar y rehacer
  estudio/                   isla, edificios, azoteas y servicios (azoteas.py, servicios*.py), luz horneada, gente
  objetos/ arte/ materiales/ fábricas de objetos, de arte y de texturas
  pruebas/                   todo lo de la sección 5
archivo/                   lo anterior (Unreal). Se conserva, no se usa.
```

## 8. Preparar el equipo

- **Casi todo:** `pip install numpy pillow meshoptimizer embreex opencv-python-headless`.
- **Esculturas:** además `scipy scikit-image fast-simplification` (y `embreex`, de arriba). Cada una pesa a lo más 84, 68 o 54 KB según su tamaño (jardín, pedestal, mesa): si se pasa, el taller le baja la finura solo.
- **Edificios y gente** (`$PY` en las tablas): un Python 3.11 con Blender adentro: `python3.11 -m venv .venv && .venv/bin/pip install bpy numpy pillow meshoptimizer` y `PY=.venv/bin/python`.
- **Pruebas:** Node y Playwright. **Texturas de celular:** `npm i --no-save ktx2-encoder sharp`.
- **Ver la isla en la computadora:** `cd web && python3 -m http.server 8765` y abrir `http://localhost:8765/mundo/`.

## 9. Tropiezos que ya pasaron

| Qué se vio | Por qué | Cómo se evita |
|---|---|---|
| Alargar un camino 5 m cambió todas las plantas de la isla | Un solo sorteo en fila para todos | `sorteo().en(lugar)` y `vecindad.cjs` |
| Al dar el primer paso la imagen se detenía hasta 2 s | Pedirle al equipo su salida de sonido detiene la página, y se pedía con la primera tecla | Se pide una sola vez mientras la isla carga (`nucleo/audio.js`); ambiente y voces comparten la misma |
| Publicado, una visita se quedó cargando para siempre, y entrar directo tardaba 22 s | Una descarga se quedó muda y nadie la volvió a pedir; además cada capa esperaba a la anterior para empezar a bajar lo suyo | `nucleo/red.js` pide todo en paralelo e insiste; un vigilante en `index.html` recarga si nada llega en 30 s. Lo prueba `red.cjs` |
| Cada especie nueva hacía más lenta la selva | Una llamada de dibujo por especie, por detalle y por parcela | `enjambre.js`: todas las plantas en tres llamadas; el pasto, en seis |
| La imagen se congelaba al aparecer la gente | Se preparaba al momento de mostrarse, y dos veces | `mundo.estrena()` |
| Las personas no cargaban de cerca y las fotos no lo decían | El compresor dañaba los gestos y las fotos eran sin gente | `glb.py` reabre y verifica cada archivo; correr también `gente.cjs` |
| Dos fotos «iguales» salían distintas | El viento avanzaba durante la carga | `captura=1` y `gente=7` |
| Una raya de luz blanca al pie de un muro o en la orilla del techo | El sol se colaba: la sombra perdona unos 25 cm y el muro sólo tenía una cara que lo detuviera | En un edificio de muros delgados, una segunda hoja dentro del muro, pegada a la cara de afuera (`pared()` en `estudio/tienda_moda.py`) |
| En un yate se caminaba por el aire o no se pasaba una puerta | Se tocaba el dibujo entero y no una pieza aparte | Los yates traen su parte `__choque` (pisos, muros, barandas y muebles en cajas), que no se dibuja; `yates.cjs` la recorre |
| Los cuartos bajo cubierta salían negros a mediodía | No tienen ventana al cielo y las lámparas se apagan de día | `MINIMO` en `luz.py`: a bordo las lámparas nunca bajan de ese nivel (el apagador sí las apaga) |
| Los yates «flotaban» sobre un metro de agua | La bahía es muy baja junto al muelle | `CALADO` en `estudio/plano.py`: el fondo se draga solo bajo cada yate, esté donde esté |
| A bordo se dibujaban las tres cubiertas a la vez | Todo lo de adentro iba en una sola parte | Lo de adentro va por pisos (`__fino0`, `__fino1`, `__fino2`; `__fino` a secas, las escaleras): `nucleo/modelos.js` enciende sólo aquel en que uno está y, junto a la escalera, todos |
| Un yate lejos del club se veía plano y frío por dentro | Sin techos aproximados cerca, `luz/techos.js` se salía antes de leer la luz horneada | Ya no se sale: un edificio puede tener luz horneada sin tener `VOLUMENES` |
| Los cajones de a bordo existían pero no se ofrecían | Faltaba el modelo en `CAJONES.hasta` (`objetos/usos_tabla.js`) | Un modelo nuevo con cajones se agrega ahí, con los metros de su centro a su punta |
| Los cubiertos se hundían en el mantel | Las anclas de los conjuntos se guardaban al centímetro | `estudio/base.py`: las de conjunto van al milímetro |
| A bordo se dibujaba la isla tres veces | Los espejos se elegían sólo por distancia y se encendían los de la cubierta de abajo | `luz/vigia_espejos.js`: sólo trabaja el espejo que de verdad se ve (un rayo de los ojos a la luna: muros y pisos tapan). Se ve con el desglose de llamadas por capa |
| En celular los espejos salían negros | En calidad baja la imagen del reflejo y su suavizado eran de distinto tipo y la gráfica no los junta (no avisa) | `luz/espejo.js`: los dos `RGBA8`. Se ve sólo con `espejos.cjs baja` |
| Un espejo gris, sin reflejo, en un muro en diagonal | Las anclas van redondeadas al centímetro y el reflejo quedaba unos milímetros detrás de la luna del modelo | El reflejo va 12 mm al frente (`luz/espejo.js`) |
| Los tocadores no reflejaban | El mueble se toca como un solo bulto y «tapaba» la luna que carga | El vigía vuelve a preguntar desde el canto del mueble (`MUEBLE`) |
| En celular, etiquetas y placas nuevas salían en blanco | El celular pide la versión `.ktx2` de cada `impreso_*.webp` y no se había hecho | Tras una familia de objetos con hoja `impreso_` nueva: `node herramientas/materiales/ktx2.mjs` |
| Al cambiar un tubo, la máquina quedó en un lugar y su bulto en otro | Se rehízo la azotea sin rehacer el conjunto, o al revés | `servicios.py`, `fabrica_objetos.py --familia maquinas` y `fabrica.py servicio_…`, siempre los tres |
| Alguien salía de una plática y ahí seguía | En el servidor, una variable se llamaba igual que la función de salir y la tapó | `plaza.mjs` («ya se conocen»): no repetir nombres entre datos y funciones de una clase |
| En las pruebas de la computadora no salía gente | El sitio del Avatar sólo le contesta a la isla publicada | `pruebas/navegador.cjs` la pide por su cuenta |
| Un cuarto oscuro de día o brillante de noche | Modelo nuevo con luz vieja | `luz.py` después de `fabrica.py` |
