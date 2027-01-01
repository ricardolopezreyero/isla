<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 13 · El mundo caminable en el navegador

[← Volver al README](../README.md)

**Entrar:** [isla.capitaltorreon.com/mundo](https://isla.capitaltorreon.com/mundo/)

Desde el 28-dic-2026 la isla ya no vive en Unreal: es un mundo 3D que corre en cualquier navegador
(computadora o celular), **hecho 100 % con código de este repo**. Este documento explica por qué, cómo
está armado y —lo más importante— **cómo cambiar una sola parte sin rehacer el mundo**.

## 1. Por qué web y no Unreal

| | Unreal Engine 5 | Mundo web (lo que hay hoy) |
|---|---|---|
| Para verlo | Instalar 100+ GB o rentar servidores con GPU (Pixel Streaming, ≈ 1 USD por hora por visitante) | Abrir un link. Costo: $0 (Cloudflare gratis) |
| Para cambiarlo | Abrir el editor, recompilar, volver a empaquetar | Editar un archivo y publicar: segundos |
| Quién lo construye | Artistas con el editor | Código: Claude lo escribe y lo itera pieza por pieza |
| Techo de realismo | El más alto (Lumen, Nanite) | Alto, pero no llega a cine: la luz de interiores se calcula de antemano, sin trazado de rayos en vivo |

La decisión: **la isla tiene que poder caminarse hoy, desde un link, y mejorarse por partes**. Unreal
sigue siendo la opción si algún día se quiere un tráiler cinematográfico; el plano, los modelos (GLB) y
los catálogos de este repo se pueden llevar allá sin rehacerlos. Lo de Unreal queda archivado en
[archivo/docs](../archivo/docs/04-unreal.md).

## 2. Qué hay dentro

- **La isla completa:** volcán con cráter, selva, laguna turquesa con arrecife, playas, 3.7 km de lado a lado.
- **Arquitectura:** 20 alas de hotel (800 habitaciones), lobby, alberca principal, club de playa, 3 tiendas,
  suite modelo, spa con 8 cabinas, restaurante La Encantada en terrazas, 80 villas (3 variantes),
  **Villa Horizonte**, seis casas del árbol, club náutico, marina con yates, pista con jets, casas de staff y mirador del cráter.
- **Vida:** 1,450 habitantes con nombre e historia (842 visitantes y 608 del equipo) con los que se puede platicar
  ([14](14-habitantes-y-charla.md)); 150 especies de mariposas repartidas en ocho secciones, 4 colibríes, 16 aves
  (a las 15:33 vuelan todas a la vez), 3 especies de búhos que ululan de noche y luciérnagas.
- **Naturaleza:** ≈ 95,000 plantas de 78 especies con viento, cada una donde le toca: selva con ceibas, matapalos y bejucos, manglar con
  las raíces en el agua, uva de mar en la playa, cactos en el llano, frutales, orquídeas y bromelias en los troncos; 2,676 rocas,
  39 rincones con asientos; mar con oleaje; arrecife en el que se nada y se bucea; cielo con nubes, luna y estrellas.
- **Vida del mar:** 115 especies: 99 del Golfo de California, a su tamaño real y cada una con su conducta: 52 peces y tiburones,
  7 rayas y lenguado, 3 tortugas, delfines y lobos marinos, 18 animales de fondo y medusas, y 17 corales, abanicos, esponjas y algas.
  Las otras 16 son de otros mares y viven sólo en el **Jardín de Coral**, un rincón de 13 m frente a la playa principal: pez payaso
  en su anémona magnífica, cirujano amarillo, castañeta azul verde, anthias naranja, almeja gigante, coral cerebro, estrella
  montañoso, cuerno de ciervo, cuerno de alce, de mesa y lechuga, abanico morado, pluma de mar del Caribe, esponja de tubo morada
  y esponja barril gigante. El resto del arrecife es como el de Cabo Pulmo.
  Bajo el agua el rojo se pierde primero, con la hondura y con la distancia, igual para arena, piedra, coral y peces.
  Todo es dibujo y figura hechos por código: no se descarga nada. La tabla está en `web/mundo/js/mar/especies.js`.
- **Sonido espacial:** olas, viento, cantos de aves por hora, grillos, agua, fuego y murmullo, cada uno desde su lugar.
- **Llegada:** portada → sesión → avatar → terraza de la alberca al atardecer, con alguien que recibe por nombre.
- **Interfaz:** caminar/correr/volar, mapa con teletransporte (M), hora del día (H), fichas de cada lugar,
  la carta del restaurante (E), minimapa y selector de calidad.

Controles: **↑ ↓** caminar y **← →** girar (también **W A S D**) · **ratón** mirar · **Shift** correr · **F** volar · **M** mapa · **H** hora ·
**V** verte desde otro ángulo · **E** o clic platicar, sentarse y usar las cosas (abrir, prender, servirse, poner música) · **N** sonido · en el mar **C** baja y **Espacio** sube.
En celular: un dedo a la izquierda camina, a la derecha mira.

## 3. Cómo está armado y cómo se cambia

Todo eso vive en la **[guía del proyecto](18-guia-del-proyecto.md)**: qué archivo tocar para cada cambio, qué orden correr,
cómo probarlo en vivo, cómo comprobarlo y cómo publicarlo.

## 4. Qué tan realista es, sin adornos

Es 3D en tiempo real de buena calidad —materiales físicos con texturas de foto, sombras, agua con reflejo
y profundidad, noche con luces cálidas— pero **no es fotorrealismo de cine**. Lo que más separa a esta
versión de una foto:

1. La luz de los interiores se calcula de antemano con sus rebotes; afuera, el rebote es una aproximación.
2. La gente aguanta a dos metros; de muy cerca se nota la base de calidad media.
3. Desde el aire, la selva deja ver huecos entre copas.
4. La fluidez está medida en una computadora real; en celular sólo se ha emulado, falta un teléfono de verdad.

El método, los escaneos y las herramientas propias están en [16-metodologia-de-realismo.md](16-metodologia-de-realismo.md).

Todo eso se mejora por partes, con las recetas de la guía, sin rehacer el mundo.

## 5. Créditos y licencias

- **three.js** y **three-mesh-bvh** (MIT), incluidos en `web/mundo/lib/`.
- **Personas:** hechas en el Avatar con MetaHuman (Epic Games); sus archivos viven en avatar.capitaltorreon.com y no en este repositorio. Las de antes: Microsoft Rocketbox Avatar Library (MIT), archivadas en [`archivo/gente/cuerpos_p01_p36`](../archivo/gente/cuerpos_p01_p36/CREDITOS.md).
- **Texturas** de `web/mundo/tex/`: ver [`web/mundo/tex/CREDITOS.md`](../web/mundo/tex/CREDITOS.md).
- Todo lo demás (isla, arquitectura, plantas, mar, cielo, interfaz) está hecho en código en este repo.
