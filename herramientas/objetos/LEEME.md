# Fábrica de objetos · Isla La Encantada

RLR · Isla La Encantada — Ricardo López Reyero

Todo lo chico que hace creíble al resort —cubiertos, copas, botellas, toallas, batas, frascos, platillos— sale
de aquí. Nada se descarga: todo es código (numpy + pillow). La idea en tres pasos:

1. **Objeto** = un tipo de cosa a medida real (`familias/<familia>.py`). Va al catálogo.
2. **Conjunto** = un arreglo de objetos en un marco local (`conjuntos/<familia>.py`): «puesto de cena», «tramo de
   repisa», «toallero con toallas». Se exporta como UN GLB chico con una malla por material.
3. **Ancla** = dónde va cada conjunto. La declara el edificio (`herramientas/estudio/arquitectura.py` o `kit.py`)
   y sale en `web/mundo/modelos/indice.json`. La capa `web/mundo/js/objetos/capa_objetos.js` dibuja sólo lo cercano.

```
herramientas/objetos/
  lib.py                 primitivas de modelado, registro, atlas de impresos, escritor de GLB
  fabrica_objetos.py     el único comando
  familias/mesa.py, mesa_bar.py     objetos (la familia es lo que va antes del primer «_»)
  familias/platillos.py  la comida: se amasa aparte, en herramientas/platillos/; aquí sólo se registra (vivo=True: un conjunto le aparta el lugar y la capa lo pone)
  conjuntos/mesa.py      conjuntos de esa familia
web/mundo/modelos/objetos/   <conjunto>.<variante>.glb · indice.json · muestrario.<familia>.glb · impreso_<familia>.webp
web/mundo/datos/catalogo.json   el catálogo (lo muestra web/catalogo/)
```

## El comando

```bash
PY=/ruta/al/python      # cualquier Python 3.10+ con numpy y pillow; sirve el de Blender que usa fabrica.py
$PY herramientas/objetos/fabrica_objetos.py                      # todo (tarda ~1 s)
$PY herramientas/objetos/fabrica_objetos.py --familia habitacion # sólo esa familia; las demás no se tocan
$PY herramientas/objetos/fabrica_objetos.py --solo bata_bano,toallero_bano   # informe de esos ids
$PY herramientas/objetos/fabrica_objetos.py --lista              # ids registrados
```

La fábrica avisa (⚠) si un objeto pasa su tope de triángulos, si no mide lo que se declaró, si se hunde bajo
su base, si usa un material sin receta, o si todavía no aparece en ningún conjunto. **Deja la corrida sin avisos.**
`indice.json` y `catalogo.json` se fusionan por familia: varias personas pueden trabajar a la vez, cada quien en
su familia y sus archivos.
Si dos ramas de git agregaron objetos a la vez y la junta choca en esos archivos: `python3 herramientas/objetos/junta.py`.

## Agregar un objeto, un conjunto y un ancla (ejemplo real, 10 líneas)

```python
# familias/mesa.py — el objeto   (arriba: from lib import objeto, Atlas, fuente, texto_centrado, curva, circulo, rect_redondo, PI)
@objeto("salero", "Salero de porcelana", "centro de mesa", medidas=(0.04, 0.04, 0.075), donde="centro de mesa", max_tris=120)
def salero(o):
    o.revolucion([(0.015, 0), (0.02, 0.004), (0.018, 0.04), (0.012, 0.06)], "porcelana", 10)          # perfil (radio, z)
    o.revolucion([(0.0125, 0.058), (0.0125, 0.068), (0.008, 0.075), (0, 0.075)], "acero_pulido", 10)  # tapa

# conjuntos/mesa.py — el conjunto (arriba: from lib import conjunto). Origen = centro de la mesa; variantes A y B
@conjunto("centro_lineal", "Centro de mesa para dos", variantes="AB", radio=34, esencial=True, donde="mesas para dos")
def centro_lineal(c, var):
    c.pon("vela_votiva", 0, 0, 0)
    c.pon("salero", -0.012, -0.11, 0); c.pon("pimentero", 0.014, -0.155, 0, s=0.8)

# herramientas/estudio/kit.py o arquitectura.py — el ancla (rz en radianes, como todo el kit)
K.conjunto(D, "centro_lineal", x, y, z + 0.75, rz=giro, var="A")     # sin var, la web elige una variante por posición
```

Luego: `fabrica_objetos.py` y `herramientas/estudio/fabrica.py <modelo>` (ver «Regenerar un edificio»).

## Lo de servicio: la familia `maquinas`

Las máquinas son objetos como los demás (`familias/maquinas.py` y `maquinas_electrico.py`), pero **sus conjuntos no se escriben a mano**: `conjuntos/maquinas.py`
arma uno por zona (`red_villa_patio`, `red_ala_azotea`…) con las redes de `herramientas/estudio/servicios_redes.py`, y ahí mismo dibuja tubos, codos, flechas,
letreros y soportes. Para mover una bomba se cambia la red, no el conjunto. El plano completo está en `docs/19-servicios-de-la-isla.md`.

## Lo que se abre, se prende y se sirve: la familia `usos`

`conjuntos/usos.py` modela lo que sólo se ve cuando alguien usa algo: la puerta de la caja fuerte, el disco que gira, la regadera. No son
anclas de ningún edificio; las pone `web/mundo/js/objetos/capa_usos.js` según su tabla. Su marco es **el mismo del mueble u objeto** sobre el que se abren.

La fábrica escribe además `modelos/objetos/usos.json`: la caja de cada objeto y en qué punto de cada conjunto quedó. Con eso el mundo sabe
qué objeto tienes enfrente sin abrir los `.glb`. Se rehace solo en cada corrida; `--usos` escribe únicamente ese archivo.

## Lo que hay en los cajones: la familia `cajon`

Las cosas que se toman con la mano. Se ven a 25 cm, así que llevan más detalle que las de una mesa (tope: 4 100 triángulos) y cada una trae su ficha:

```python
# herramientas/objetos/familias/cajon_papel.py    se modela de frente a quien la mira: él está en −Y, y la cosa acostada como queda en el cajón
@pieza("lupa", "la lupa", "Para la letra chiquita de los mapas viejos.", "escritorio", gracia="lupa")
def lupa(o, dato):
    ...
    with parte(o, "tapa", (0, .03, .01), (1, 0, 0), -110):      # lo que se modele aquí adentro gira al tomarla
        ...
```

Y su lugar es un renglón de `contenido_cajones.py` (arriba de ese archivo está explicado cómo se escribe). También se puede poner cualquier objeto del
catálogo: basta nombrarlo, y darle artículo y frase en `DEL_CATALOGO`.

```bash
python3 herramientas/objetos/fabrica_objetos.py --familia cajon    # modela, acomoda, revisa y escribe todo
node herramientas/materiales/ktx2.mjs                              # si cambió algo impreso: la versión de celular
python3 herramientas/objetos/cajones.py                            # sólo acomoda y revisa (cambiar de lugar lo que ya existe)
```

Sale un `.glb` por cosa en `web/mundo/modelos/objetos/cajones/`, sus etiquetas en `impreso_cajon.webp` y el acomodo en `modelos/objetos/cajones.json`.
Los lee `web/mundo/js/objetos/cajones.js`.

## Las bebidas: la familia `bebidas`

No se modelan en Blender. Cada una es un renglón de `data/bebidas.json` y la web la tornea con su nivel, que baja sorbo a sorbo
(cómo se escribe: [guía, «Una bebida nueva»](../../docs/18-guia-del-proyecto.md)). La fábrica las conoce como objetos **vivos** (`lib.objeto(..., vivo=True)`):
se ponen en un conjunto como cualquier otro, `c.pon("mojito", x, y, z)`, y lo que queda en `usos.json` es su lugar, sin geometría. `medidas` y `tris` salen
en cero en el catálogo. `--familia bebidas` copia la tabla a `web/mundo/datos/bebidas.json`. Las de antes están en `archivo/objetos/bebidas_v1.py`.

## Convenciones

- **Metros.** Origen del objeto **en su base** (z = 0 es donde se apoya), **+Z arriba, frente hacia +Y**.
  Los objetos alargados (cubiertos, cuchillos) van a lo largo de Y con la punta hacia +Y.
- **Nombres en español, snake_case, sin marcas reales** (las etiquetas se inventan: «Casa Encantada», «Faro»…).
- `medidas=(ancho X, fondo Y, alto Z)` reales. Si se omite, la fábrica mide y lo anota (útil para platillos).
- `sub` = sección del catálogo; `donde` = dónde va (una frase); `v` = versión: súbela al mejorar el objeto.
- **Topes de triángulos** (`max_tris`): cubierto ≤ 130 · plato ≤ 150 · copa/vaso ≤ 220 · botella ≤ 250 ·
  textil ≤ 400 · platillo: tiene su propia fábrica (herramientas/platillos/) · mueble chico o aparato ≤ 800.
  Un puesto completo ronda 1 000–1 500. La capa dibuja a lo más 250 000 a la vez.
- Para repisas con decenas de piezas: `c.pon("botella_ron", x, y, z, ligero=True)` usa la versión de menos
  segmentos (≈ −40 % de triángulos en todo lo que sea revolución).
- Un conjunto debe caber en ~2 m y usar **pocos materiales** (cada material es una malla). Reúsa los genéricos de
  color (`mate`, `satinado`, `brillo`) antes de pedir uno nuevo.
- `radio` = distancia a la que se deja de dibujar (cosas de cuarto 9–14 m; de mesa 26–30 m; repisas 30; piezas
  grandes hasta 40).
  `esencial=True` = también se dibuja en calidad baja (úsalo sólo para lo que más se ve).
  `tarde=True` = se baja hasta que el visitante ya entró (para lo pesado que está cerca de la llegada: no alarga la entrada).
- **Marco del conjunto**: decide qué es el origen y escríbelo en `donde=`. Los de mesa: `puesto_*` origen en el
  centro del plato, comensal en −Y, canto de la mesa en y = −0.215; `centro_*` origen al centro de la mesa;
  `barra_*` origen en el canto del cliente, +Y hacia el cantinero; `repisa_*` origen sobre la repisa, +Y al frente.
- El ancla lleva `rz` (radianes): el +Y del conjunto queda apuntando hacia `rz + 90°` del modelo. Para que el
  +Y mire al centro de una mesa o de una barra redonda desde el ángulo `a`: `rz = a + PI / 2`.

## Primitivas (`lib.Obra`; lo que recibe tu función como `o` o `c`)

| Primitiva | Para qué |
|---|---|
| `o.revolucion(perfil, mat, seg, color_)` | platos, copas, botellas, ollas, velas. Perfil `[(radio, z)…]` con el lado visible **a la derecha del avance** (subir por fuera, bajar por dentro). Liso alrededor del eje; quiebres > `suave`° quedan como arista. `arco_=(a0, a1)` para gajos y etiquetas; `uv=ATLAS.uv(...)` para impresos; `color_` puede ser un color por punto del perfil (degradados) |
| `o.cilindro(r, h, mat, seg, color_, r2, bisel)` · `o.esfera(r, mat, seg, anillos, color_, sx, sy, sz)` | cuerpos simples, frutas, panes |
| `o.caja(dx, dy, dz, mat, color_, r)` | cajas; con `r` > 0 cantos matados |
| `o.extrusion(contorno, h, mat, color_, bisel)` | tablas, portavasos, cortes de carne; `rect_redondo`, `circulo`, `curva` hacen el contorno |
| `o.barrido(estaciones, mat, k)` | cubiertos, hojas, espátulas: estaciones `(y, z, medio_ancho, espesor[, comba[, cx]])` |
| `o.tubo(camino, r, mat, seg)` | asas, alambres, tallos, popotes; `r` puede variar por punto |
| `o.lamina(w, h, mat, uv=…)` · `o.rejilla(f(u, v), nu, nv, mat)` | hojas impresas, telas a medida, tacos, pétalos |
| `o.doblada(ancho, largo, capas, grosor, mat, color_)` | **toallas y servilletas dobladas**, sábanas, playeras |
| `o.rollo(r, largo, mat, color_)` | toalla de alberca enrollada, tapete de yoga |
| `o.colgada(ancho, alto, mat, color_, pliegues)` | toalla en toallero, bata o manta colgada de una barra |
| `o.cojin(ancho, fondo, alto, mat, color_)` · `o.drapeado(r, caida, mat, color_)` | almohadas, cojines · manteles con caída |
| `o.mullido(dx, dy, dz, mat, color_, r, n, infla, arruga, forma)` | **bloque suave** de cantos redondos: toallas dobladas, batas, tapetes, jabón, esponja. `forma(P)` deforma los puntos (colgar, torcer) |
| `o.manto(ancho, largo, caida, mat, color_, pie, relieve, vuelo, ondas)` | edredón o manta tendida sobre un colchón, con caída a los lados |
| `o.malla(P, T, mat, color_)` | lo que no quepa en lo anterior (triángulos antihorario vistos desde afuera) |
| `with o.en(x, y, z, rz, rx, ry, s):` | mueve, gira (grados) y escala lo que se modele dentro |
| `o.pon("id", x, y, z, rz, rx, ry, s, ligero)` | coloca un objeto ya registrado (en conjuntos y en objetos compuestos) |

Colores: nombre de `lib.PALETA` (`"hueso"`, `"turquesa"`, `"vino_tinto"`…), `"#rrggbb"` o `(r, g, b)`.

## Materiales disponibles

Sólo se pasa el **nombre**; la receta vive en `web/mundo/js/materiales/materiales.js` (bloque «Objetos chicos»). Los marcados
`color` se tiñen con `color_` (colores por vértice: un solo material sirve para todos los tonos).

| Material | color | Uso |
|---|---|---|
| `porcelana` |  | vajilla blanca brillante |
| `loza` | sí | cerámica esmaltada: talavera, gres, barro |
| `cristal` |  | cristal fino con borde brillante: copas, vasos, fanales, hielo |
| `vidrio_color` | sí | botellas, frascos, floreros |
| `liquido` | sí | vino, café, jugo dentro del vaso |
| `acero_pulido` · `acero_cepillado` · `plata` · `cobre` · `hierro` · `laton` · `bronce` · `negro` |  | metales |
| `espejo` · `vidrio_oscuro` |  | espejo · pantalla apagada |
| `textil` | sí | lino, algodón: manteles, servilletas, sábanas, uniformes |
| `rizo` | sí | toalla: toallas, batas, tapetes de baño |
| `cuero` · `mimbre` · `madera_obj` · `piedra_obj` · `papel` | sí | pieles, fibras tejidas, madera con veta, piedra porosa, papel y cartón |
| `mate` · `satinado` · `brillo` | sí | genéricos: plástico, goma, esmalte, metal pintado |
| `comida` · `comida_brillo` | sí | comida mate · salsas y glaseados |
| `cera` | sí | velas y jabones (tibia de noche) |
| `luz_vela` |  | llama: se enciende de noche |
| `luz_pantalla` | sí | pantalla o piloto encendido |
| `impreso_<familia>` |  | el atlas de impresos de la familia (ver abajo) |

Para uno nuevo: agrégalo a `lib.MATERIALES` **y** su receta a `RECETAS` en `materiales.js` (la fábrica avisa si falta).

## Impresos (etiquetas, menús, letreros, pantallas)

Cada familia tiene UNA imagen (`impreso_<familia>.webp`, 1024 px) que se pinta con pillow:

```python
ATLAS = Atlas("habitacion")                       # una vez por familia, en familias/habitacion.py
ATLAS.celda("no_molestar", 96, 224, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#1b2d33"),
            texto_centrado(d, w / 2, 90, "No molestar", fuente("serif", 13), "#d9b77a")))
o.lamina(0.08, 0.2, ATLAS.material, uv=ATLAS.uv("no_molestar"))
```

Agrega las celdas nuevas **al final** (las anteriores no se mueven). Si la familia ocupa varios archivos,
los demás hacen `from familias.habitacion import ATLAS`.

## Regenerar un edificio

Las anclas viven en el modelo del edificio. Después de agregarlas en `arquitectura.py` / `kit.py`:

```bash
$PY herramientas/estudio/fabrica.py restaurante          # sólo el modelo tocado; reescribe su entrada de indice.json
```

Ayudas ya hechas en `kit.py`: `K.conjunto(P, id, x, y, z, rz, var)` (un ancla), `K.servicio_mesa(...)` (viste una
mesa redonda: lo llama sola `K.mesa_redonda`), `K.puestos_barra(...)` (un puesto por banco de una barra curva),
`K.barra_botellas(..., reales=True)` (repisas con botellas de verdad), `K.estacion_meseros(...)`,
`K.cocina_vista(...)`, y `K.azar(x, y, k)` para variar sin azar real. Otras capas de la web pueden agregar
conjuntos sin tocar edificios: `mundo.capas.objetos.agrega([{ id, var, pos: Vector3, rumbo }])`.

## Muebles vestidos y cuartos

- Los muebles de `kit.py` aceptan `vestir`: `None` = sin nada encima, `""` = su conjunto con variante automática,
  `"A"`…`"D"` = esa variante. `K.cama_king(vestir=, buros=)`, `K.tocador_doble`, `K.regadera`, `K.wc`, `K.tina`,
  `K.escritorio`, `K.minibar`, `K.closet`, `K.tv`, `K.mesa_centro`, `K.mesa_lateral`, `K.daybed`, `K.puerta`.
- Un edificio con muchos cuartos declara un ancla `cuarto` por cuarto (centro, `an` = medio ancho, `y0`, `y1`, `alto`).
  Con eso `capa_objetos.js` dibuja, desde adentro, sólo lo de ese cuarto; desde fuera, sólo lo del mismo piso.
- Los 800 cuartos del hotel no llevan muebles horneados: el ala declara anclas `modulo` (`modelo="habitacion"` o
  `"habitacion_b"`) y `capa_edificios.js` dibuja esos módulos sólo en los cuartos cercanos. Si cambias
  `_habitacion`, regenera los cuatro: `fabrica.py habitacion habitacion_b ala suite`.
- La web guarda las anclas una vez por modelo: 20 alas iguales cuestan lo que una.

## La versión fina

La fábrica guarda cada conjunto dos veces: el normal y, si de verdad gana algo, el **fino** (`modelos/objetos/fino/`), con los redondos más lisos.
`capa_objetos.js` lo baja y lo enseña sólo a unos pasos (3.4 m en alta, 2.6 en media, 1.5 en baja), con tope de triángulos y de memoria (`NIVELES`, arriba
en ese archivo). También es el que se toma en la mano. Dentro de un objeto, `if o.fino:` agrega lo que sólo se aprecia de cerca: costuras, rosca, hilo.
La silueta y los materiales deben ser los mismos en las dos. Lo revisa `node herramientas/pruebas/finos.cjs media`.

## Cómo probar

0. **Una pieza o una hoja completa, en segundos**: `node herramientas/pruebas/retrato.cjs hoja.png --familia mesa --sub cristalería`, o ids y conjuntos
   sueltos: `retrato.cjs hoja.png copa_tinto,puesto_servido.A` (arriba del archivo están LADO, GIROS, CERCA y NOCHE).

1. **Catálogo** (rápido, sin mundo): `http://localhost:8765/catalogo/` · un objeto en grande:
   `/catalogo/?ver=<id>&az=30&el=25` · un conjunto armado: `/catalogo/?conjunto=<id>.<variante>` · `&noche=1`.
   Arrastra para girar, rueda para acercar. **Mira cada objeto de cerca**: un tenedor tiene que leerse como
   tenedor a 60 cm.
2. **En el mundo**: `http://localhost:8765/mundo/?cam=e,n,h,rumbo,incl` junto al edificio. En la consola,
   `mundo.capas.objetos.estado()` da anclas, conjuntos activos, triángulos, llamadas de dibujo y los ids de
   conjunto que algún ancla pide y la fábrica no tiene (`faltan`).
3. Con `?objetos=inst` se prueba el camino de respaldo (InstancedMesh) para equipos sin `WEBGL_multi_draw`.

## Qué hay hoy

825 tipos de objeto en seis familias: **mesa** (restaurante, bar y cocina, 225), **habitacion** (154), **bano** (46),
**villa** (197: villas y Villa Horizonte), **servicio** (161: lo que un anfitrión entrega en la alberca y el restaurante) y **resort** (42: recepción, boutique, spa, alberca grande, playa, marina y las plantas de jardineras y macetas,
que además reúsan lo de las otras familias). Una capa puede dejar los suyos en `conjuntos` (en lo que devuelve su
`monta`) y `capa_objetos.js` los recoge: así lo hace `capa_playa.js`.

**El taller de la villa.** `familias/villa_forma.py` no tiene objetos, sólo oficio: tornear, tapizar, encuadernar, tejer cestas y coser (`F.torno`, `F.cojin`,
`F.libro`, `F.cesta`, `F.puntadas`…). Se escribe una vez la pieza y sale sobria de lejos y con costura de cerca; `F.acaba` le da veta a lo largo y un tono apenas
disparejo. Lo impreso (portadas, naipes, etiquetas, pantallas, títulos del lomo) se pinta en `villa_impresos.py`. En los conjuntos, `_caidos`, `_migas`, `_gotas` y
`_corcho` dejan huella de que ahí vive alguien sin agregar materiales.

**Hojas de verdad.** `o.follaje(azulejo, largo, ancho, …)` pone una hoja, fronda o ramita escaneada del atlas de la flora
(`web/mundo/tex/flora/hojas.json`) con el material `follaje`. Las plantas de interior, las matas de jardinera
(`jardin_mata`, las ancla `K.mata`) y las plantas de maceta grande (`jardin_maceta`, las ancla `K.maceta`) salen de ahí.
Un ancla puede llevar `esc` para escalar su conjunto.
