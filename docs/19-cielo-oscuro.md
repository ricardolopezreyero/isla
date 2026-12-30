<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 19 · Cielo oscuro: todas las luces miran hacia abajo

La noche de la isla es el espectáculo. Por eso ninguna luz de afuera mira al cielo: la fuente va hundida en una **copa cerrada**, el charco
cae al piso y arriba de la boca no llega nada. Se lee el camino con comodidad y, entre charco y charco, manda la luna.

## La familia

Una sola mano: bronce envejecido, filo de latón, luz de vela (2 200 a 2 700 K). La tabla está en `web/mundo/js/luz/luminarias.js` (`TIPOS`).

| Tipo | Qué es | Boca | Dónde va |
|---|---|---|---|
| `poste` | fuste esbelto que se dobla como báculo, con campana | 3.40 m | avenidas del hotel, calzada, esculturas altas |
| `baculo` | el mismo, a escala de jardín | 2.40 m | calles de villas, dedos de la marina, esculturas |
| `bolardo` | cuerpo de bronce y capuchón ancho | 0.90 m | el otro lado de cada camino, paseo del muelle |
| `aplique` | campana chica en brazo, baña el muro hacia abajo | a 3 m | llegada de Villa Horizonte |
| `luna` | cañón corto con párpado largo | donde cuelgue | bajo marquesinas y pérgolas |
| `banador` | riel metido bajo un alero: se ve una ranura | alero | listo para usarse |
| `escalon` | placa con párpado en el peralte | 10 cm | todas las escalinatas de afuera |
| `senal` | baliza con visera, ámbar | 0.41 m | orillas de la pista |
| `copa` | campana cerrada, colgante | donde cuelgue | casas del árbol |
| `capelo` · `farolillo` | vela bajo un sombrero de latón, de mesa y de piso | 0.20 · 0.34 m | playa, rincones, casas, terrazas |
| `antorcha` | fuego con sombrerete de cobre | — | fogatas de la playa, senderos, villas |
| `fogata` | sólo su luz; es la única sin tapa | — | playa, braseros de terrazas y azoteas |
| `oculta` | sólo la luz: la campana ya viene en el edificio | — | colgantes de terraza, azotea, gala y bares |

## La revisión, luz por luz

| Dónde | Cómo alumbraba | Qué se hizo |
|---|---|---|
| Faroles de las calles | baliza de 70 cm; su charco era un plano recto que se veía flotar de canto | poste o báculo de un lado, bolardo del otro |
| Luces vivas que siguen al visitante | bola: alumbraban copas de árboles y aleros por abajo | cono hacia abajo |
| Linternas de playa, rincones y casas del árbol | caja encendida por los cuatro lados y brillo redondo | vela con capelo; las que cuelgan, copa cerrada |
| Linternas de terrazas y azoteas | caja encendida por los cuatro lados | farol de piso con capelo |
| Antorchas | fuego sin tapa, brillo redondo | sombrerete de cobre y brillo corto |
| Fogatas y braseros | brillo de más de 3 m | se quedan; brillo corto y luz sólo al ruedo |
| Esculturas del jardín | luz desde el suelo hacia arriba | báculo a tres cuartos, desde arriba |
| Esculturas de interior | luz desde el pie | luz desde el plafón |
| Colgantes al aire libre | pantalla de ratán abierta por arriba | campana de bronce cerrada, fuente hundida |
| Colgantes de interior | abiertos por arriba | tapa; siguen siendo de ratán |
| Llegada de Villa Horizonte | dos tiras de 9 m en la piedra, tres barras en la fachada, plafón de luz de 18 m | apliques que bañan hacia abajo y doce focos hundidos |
| Portales del restaurante | plafón de luz completo | dos focos hundidos en cada uno |
| Faroles de la marina | caja encendida por los cuatro lados | báculo; y bolardos en el paseo, que no tenía luz |
| Orillas de la pista | caja blanca encendida por todos lados | señal ámbar con visera |
| Terminal del aeropuerto | plafón encendido de 36 × 64 m tras el cristal | líneas de luz |
| Escalinatas | sin luz | luz de escalón con párpado |
| Albercas y jacuzzis | paneles a media altura, muy fuertes | en las albercas, a ras del fondo; en todas, casi a la tercera parte |
| Botelleros de los bares al aire libre | banda de luz que se veía de frente | escondida bajo una ceja de madera |
| Yates | — | sus cubiertas las lleva el proyecto de yates; la luz del mástil se queda visible de todos lados, como en cualquier barco fondeado |
| Interiores | indirecta en cajillo, lámparas de lino | se quedan: están bajo losa |
| Camino norte | sin faroles | se queda así, a propósito: es el sendero de la selva |
| Velas de mesa, estrellas del mapa, luciérnagas | — | se quedan |

## Cómo funciona

- Cada capa entrega su lista `luminarias` y cada edificio declara anclas `luminaria`. `luz/capa_luminarias.js` las junta y las dibuja en cuatro
  llamadas: metal, fuente, charcos de lejos y brillo de los fuegos. Su `lista` es el registro completo.
- La luz de cerca es un **cono de verdad** que calcula cada material (`copaDe`): cae igual en piso, pasto, plantas, muros y gente, y se apaga
  arriba de la boca. No son luces de la escena, así que cuesta lo mismo con diez que con miles. Un plano chico alrededor del visitante dice qué dos
  lámparas alumbran cada cuadrito.
- De lejos, el mismo cono se pinta acostado sobre el terreno y aclara el color que ya tiene el piso.
- La luz no echa sombra propia ni sabe de muros: las de pared (`aplique`, `escalon`) no alumbran del otro lado, y ninguna pasa dos metros abajo de su piso.

## Circuitos

Cada luminaria trae su `zona`, y `mundo.capas.luminarias.zonas` las da todas. `pon(zona, 0)` apaga el circuito completo, `pon(zona, 1)` lo prende y
`pon(zona, null)` lo devuelve a su cuarto o a la hora. La lámpara apagada se queda en su lugar, oscura; su charco y su brillo se van con ella.

| Dónde | Zona |
|---|---|
| Caminos | `camino:<nombre del camino>:<tramo>`, un tramo cada 150 m |
| Playa | `playa:club`, `playa:poniente`, `playa:oriente`, `playa:fogatas` |
| Rincones del jardín, casas del árbol, esculturas | `rincon:<número>`, `casa:<id>`, `arte:jardin` |
| Edificios | `<número de la pieza>:<zona>`, igual que las lámparas de `capa_luces.js`: `terraza`, `azotea`, `llegada`, `lobby`, `escalinata`, `fuego`, `cabina`, `pista`, `paseo`, `dedo_1o` … |

## Agregar una luz

1. **En una capa de JavaScript:** `{ tipo: 'bolardo', x, y, z, giro, zona }` a la lista `luminarias` que devuelve la capa. `y` es su base, o la boca si cuelga.
2. **En un edificio:** `K.luminaria(D, "aplique", x, y, z, rz=…, alto=3.0, zona="llegada")`; `alto` son los metros de la boca al piso. `K.linterna`, `K.farol`, `K.brasero`,
   `K.antorcha` y los colgantes de terraza ya la declaran solos. Luego, fábrica y `luz.py` de ese edificio.
3. **Un tipo nuevo:** su renglón en `TIPOS` y su dibujo en `FORMAS`: metal cerrado por arriba y la fuente adentro.
4. `node herramientas/pruebas/luces.cjs`. Falla si algo de afuera mira al cielo o no tiene tapa.

Lo que no va: focos hacia arriba en palmeras o fachadas, cajas que brillan por los lados, luz blanca, brillos redondos en el aire.
