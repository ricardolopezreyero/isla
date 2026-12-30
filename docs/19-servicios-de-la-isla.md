<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 19 · Los servicios de la isla: azoteas, máquinas y cómo se conecta todo

> **Qué es esto.** El proyecto de instalaciones que se ve en el mundo: qué lleva cada techo, dónde está cada máquina, de dónde sale cada tubo y a dónde llega.
> **Son supuestos de diseño, no un cálculo certificado.** Los tamaños son razonables para un hotel así y sirven para que se vea y se sienta real. Una obra de verdad necesita la memoria y la firma de un ingeniero.

## 1. La idea

1. **Lo pesado, lejos y junto.** Todo lo grande y ruidoso vive en un *patio de servicio* rodeado de piedra, celosía y jardín, detrás de las casas del personal.
2. **Lo de cada quien, cerca y escondido.** Cada edificio tiene su patio de máquinas tras celosía de teca, con puerta que se abre y un andador para llegar.
3. **Ningún techo es una losa pelona.** Todos llevan pretil, grava clara, jardineras, tragaluces o sol.
4. **La brisa primero.** El aire es central, callado y no se ve en los cuartos: ayuda cuando el viento descansa.
5. **Se puede seguir con el dedo.** Cada tubo sale de algo y llega a algo, con su color, su flecha y su letrero.

## 2. Inventario de techos

| Edificio | Antes | Ahora | Desde dónde se ve |
|---|---|---|---|
| 80 villas | Losa blanca lisa, a 7.25 m | Jardín bajo en tres camas, 10 paneles, 2 colectores de agua caliente, tragaluz; patio de máquinas al costado, bajo celosía | Cuartos altos del hotel, aire, la terraza de la villa de junto |
| 20 alas del hotel | Terraza con palapa al centro y orillas vacías | Setos en las orillas, pérgola solar corrida que tapa las máquinas, dos sombras solares, jardín sobre las escaleras | Otras alas, mirador, aire |
| Suite | Losa lisa | Dos camas de jardín, 12 paneles, tragaluz, patio de máquinas | Alas y aire |
| Villa Horizonte | Losa grande lisa y terrazas | Franja verde al frente, dos espejos de agua, 42 paneles, dos patios de clima simétricos | Mar y aire |
| Lobby | Dos alas de losa lisa | Jardín al frente de cada ala, tragaluces, 48 paneles, un patio de clima por ala | Mirador, aire |
| Spa | Dos alas de losa lisa | Jardín, espejo de agua, 36 paneles, un patio de clima por ala | Mirador, aire |
| 8 cabinas de spa | Palma | Se queda la palma; su máquina va atrás, en un patio bajo a ras de jardín | A pie |
| Restaurante | La losa más grande del hotel, vacía | Banda verde al frente, camas a los lados, tragaluces, 88 paneles, patio de clima y azotea de cocina cercada | Alas, aire |
| Club de playa | Palma | Se queda la palma; patio bajo atrás | A pie |
| Club náutico | Losa lisa | Dos camas de jardín, 27 paneles, tragaluz, patio de clima | Yates, aire |
| 3 tiendas | Losa lisa | Dos camas de jardín, 10 paneles, tragaluz | Alas |
| 6 casas del personal | Losa lisa | Media azotea jardín, media solar | Aire |
| Terminal de la pista | Losa enorme, vacía | Seis jardines, 140 paneles, dos tragaluces corridos, patio de clima | Aviones |
| Mirador | Sin techo (plataforma) | Un banco de piedra atrás esconde su tablero | A pie |
| 6 casas del árbol | Palma, teja o pagoda | Se quedan; una repisa de servicio al pie del árbol, tras celosía | A pie |
| Alberca del hotel | Cielo abierto | Cuarto de bombas de piedra con techo jardín, atrás | Alas |

## 3. Las redes

### Agua
```
 mar ──► pozo ─► bombas ─► filtros de fibra ─► ósmosis (2) ─► tanques ─► bombas gemelas ─► red de la isla
                                                  │                                          │
                                              salmuera                     villas · hotel · cocina · lavandería
                                            (difusor lejos                                   │
                                             del arrecife)                            regaderas y lavabos
                                                                                             │
 jardines ◄── bombeo de riego ◄── agua tratada ◄── planta de tratamiento (2) ◄── aguas grises
```
| | Supuesto | Tamaño |
|---|---|---|
| Consumo | 2,100 huéspedes a 350 L y 400 personas del equipo a 100 L, isla llena | ≈ 775 m³ por día |
| Desalinizadora | 2 trenes de ósmosis | ≈ 400 m³ por día cada uno |
| Reserva | 4 tanques a la vista (≈ 12 m³ cada uno) y una cisterna enterrada bajo el patio, que no se dibuja | 2 días |
| Presión | Bombas gemelas (una trabaja, otra descansa); hidroneumático en cada villa | 3.8 a 4.2 bar |
| Lluvia | Coladera en el punto bajo de cada azotea, bajada y registro; pendiente 1.5 % | Va a riego |
| Aguas grises | Lo dibujado es una muestra a escala: para la isla llena harían falta más módulos iguales, enterrados | Riego nocturno |

### Electricidad
```
 paneles de cada techo ─► inversor ─► centro de carga ─► lo de ese edificio
        │                    │
        └─► batería ─────────┘        sobra ▲ │ falta
                                            │ ▼
 cable de media tensión ─► transformador ─► tablero general ◄─ transferencia ◄─ 2 plantas de emergencia
                                    ▲
                      baterías e inversores del patio
```
| | Supuesto | Tamaño |
|---|---|---|
| Paneles | 2,232 de 450 W, contando todos los techos | ≈ 1 MW; ≈ 5,000 kWh en un día bueno |
| Consumo | Isla llena, con clima | ≈ 14,000 kWh por día: el sol pone cerca de un tercio |
| Lo que falta | Llega por cable submarino de media tensión | — |
| Emergencia | 2 plantas en caseta silenciosa, con tanque de diésel para un día | 9 segundos en entrar |
| Cada villa | 10 paneles, inversor y batería | 4.5 kW y ≈ 13 kWh: pasa la noche sin clima |

### Clima
- **Hotel:** agua helada desde el patio. Tres enfriadores de ≈ 150 toneladas (dos trabajan, uno descansa), tanque de inercia y bombas gemelas. En cada azotea una manejadora mete aire fresco y seco a los pasillos y cuartos.
- **Villas, lobby, spa, restaurante y demás:** condensadoras silenciosas en su propio patio, con un tubo doble de cobre forrado para cada zona.
- **En los cuartos** sólo se ve una rejilla delgada en el plafón y un termostato junto al apagador.
- **Baños:** un extractor de azotea por ducto. **Cocina:** dos campanas con descarga hacia arriba, aire de repuesto y dos cámaras frías.

### Agua caliente
Colectores solares y, cuando no alcanza, bomba de calor con su termotanque. La lavandería usa el calor que sueltan los enfriadores. **No hay gas en la isla:** la cocina es de inducción y los fuegos de terraza son de bioetanol.

### Alberca, fuego, datos, ropa y basura
- **Alberca:** tres bombas con trampa de pelo, tres filtros de arena, sal y dosificación automática. Cada villa trae lo mismo en chico.
- **Incendio:** bomba y anillo aparte, hidrantes, gabinete en cada azotea del hotel, extintor en cada cuarto de máquinas.
- **Datos:** un rack central, fibra a cada edificio y antenas del tamaño de una maceta.
- **Lavandería:** tres lavadoras y dos secadoras industriales. **Basura:** separación, compactador y barco.

## 4. Edificio por edificio

| Edificio | Máquinas | A qué se conectan |
|---|---|---|
| Villa | 2 condensadoras, bomba de calor, termotanque, 2 colectores, hidroneumático, bomba, filtro, clorador, dosificador, inversor, batería | Sala y recámaras, baños, alberca, red de la isla |
| Ala | Manejadora, 2 bombas de calor, 2 termotanques, 2 extractores, gabinete contra incendio, antena | Pasillos por ducto, baños de los tres pisos, agua helada de la calle |
| Suite · tiendas | 1 o 2 condensadoras, extractor (la suite, además, agua caliente) | Plafón y baño |
| Lobby · spa · Horizonte | 6 a 8 condensadoras en dos patios, agua caliente | Un tubo por zona, baños |
| Restaurante | 5 condensadoras, 2 extractores de campana, 2 unidades de frío, manejadora, trampa de grasa | Cocina, cámaras, salón, drenaje |
| Club náutico · personal · pista | 3 a 5 condensadoras, extractores, agua caliente donde hay regaderas | Plafones y baños |
| Cabinas · club de playa | 1 y 2 condensadoras, al ras del jardín | Plafón |
| Casa del árbol | Hidroneumático, inversor, batería | Suben por el biombo a la plataforma |
| Alberca | 3 bombas, 3 filtros, dosificador | Desnatadores, fondo y boquillas |
| Patio de servicio | Desalinizadora, tanques, tratamiento, 3 enfriadores, cuarto eléctrico, 2 plantas, transformador, lavandería, residuos | Toda la isla, por ducto enterrado |

## 5. El patio de servicio

Está al noreste, detrás de las casas del personal, con su propio camino. Una calle de adoquín lo cruza de portón a portón: naves atrás, equipo grande al frente.
```
 ┌ lavandería ┐┌── agua ──┐   enfriadores  tanque  bombas   ┌─ cuarto eléctrico ─┐
 └────────────┘└──────────┘                                  └────────────────────┘
 ══════════════════════════ calle de servicio ══════════════════════════ (portones)
   tratamiento      tanques      jardín y banca      diésel · plantas · transformador · residuos
```

## 6. Los colores

| Color | Qué lleva | | Color | Qué lleva |
|---|---|---|---|---|
| Verde | Agua fría | | Rojo | Incendio |
| Naranja (y su tono claro) | Agua caliente (y su regreso) | | Gris | Lluvia y tubo de luz |
| Azul (y su tono claro) | Agua helada (y su regreso) | | Café | Drenaje |
| Negro | Refrigerante y sol | | Morado | Agua tratada para riego |
| Verde mar | Agua de mar | | Verde olivo | Salmuera |

## 7. Dónde se cambia

| Quiero… | Toco | Corro |
|---|---|---|
| Mover una máquina o un tubo, agregar una red | `herramientas/estudio/servicios_redes.py` | `python3 herramientas/estudio/servicios.py`, luego `fabrica_objetos.py --familia maquinas` y `fabrica.py servicio_<edificio>` |
| El diseño de una azotea, un patio, una celosía | `herramientas/estudio/azoteas.py` | `fabrica.py servicio_<edificio>` (no hay que hornear luz) |
| Cómo se ve una máquina | `herramientas/objetos/familias/maquinas.py` y `maquinas_electrico.py` | `fabrica_objetos.py --familia maquinas`; si cambió un letrero, también `node herramientas/materiales/ktx2.mjs` |
| Ventiladores, zumbido, puertas que no dejan pasar | `web/mundo/js/edificios/capa_servicios.js` | — |
| Bisagras (cinco por hoja), chapa de cinco pernos y cerradero | `hoja_celosia`, `cerradero` y `herraje_marco` en `herramientas/objetos/familias/maquinas_electrico.py`; dónde gira, `eje` en `usos_tabla.js` | `usos.cjs patio_maquinas,cuarto_maquinas` |
| Dónde se abre la selva alrededor del patio | `claro` en `tipos.patio_servicio` de `data/mundo.json` (redondeles x, y, radio) | `python3 herramientas/mundo.py rehaz` |
| Comprobar que todo conecta y se llega a pie | — | `node herramientas/pruebas/servicios.cjs` |

Las redes quedan escritas en `data/servicios.json`: es lo que lee la prueba.
