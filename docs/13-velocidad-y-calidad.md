# 13 · Velocidad y calidad

[← Volver al README](../README.md)

> **Pedido de Ricardo (26-oct-2026):** «sensación de rapidez y fluidez espectacular… itera en velocidad e itera después en calidad… que no sepas si es real o ficticio».

## Cómo se mide

Por la conexión MCP no hay contador de cuadros, así que se mide así: Unreal atiende las órdenes del MCP **una por cuadro**, y cronometrar 60 órdenes vacías da el tiempo por cuadro. Dos cuidados:

- Medir **jugando** (Play dentro del editor) o con Unreal **al frente**. Con el editor en segundo plano el visor deja de redibujar y da números falsos de 100+ FPS.
- Los números son del editor en esta Mac (M5, 16 GB). Un juego empaquetado corre más rápido que el editor.

## Ronda 1 de velocidad

| Cambio | Antes | Después |
|---|---|---|
| Línea base (isla v2, 1,486 actores) | ~50 ms por cuadro (≈20 FPS) | — |
| **Nanite en terreno, caminos, muelles, pista y en todos los edificios**, con la malla de respaldo al 100 % para que la colisión siga exacta | 52 ms jugando | **8.5 ms jugando (≈118 FPS)** |
| Sin desenfoque de movimiento | | Imagen más nítida al moverse |

**El freno era la CPU**, no la tarjeta de video: 80 villas sin Nanite con 23 materiales cada una (miles de llamadas de dibujo y sombras virtuales para mallas tradicionales). Bajar la resolución o apagar el trazado de rayos no movía la cifra; Nanite la bajó seis veces.

## Lo que quedó como regla

1. **Todo con Nanite.** Lo caminable lleva respaldo al 100 % (`fallbackTarget = PercentTriangles`, `fallbackPercentTriangles = 1.0`) y colisión `CTF_UseComplexAsSimple`.
2. **Vidrio y agua van aparte.** Nanite no dibuja transparencias: la fábrica separa esas caras en `SM_<pieza>_Transparente` (sin Nanite, pocos triángulos) y el plano coloca las dos piezas juntas (`unreal/fuentes/objetos/manifiesto.json` dice cuáles tienen).
3. **Lo que se repite va instanciado.** Vegetación, jardines, pasto, mobiliario de playa, faroles, rocas y tramos de muelle: un actor por tipo con miles de copias (`InstancedStaticMeshComponent`). Construir 21 mil copias toma segundos y Unreal las dibuja en lote. La vegetación va sin colisión para caminar entre ella.

## Ronda 1 de calidad

| Qué | Cómo |
|---|---|
| **Colores reales** | La paleta pasó a reflectancias físicas (lo que mide una cámara): el blanco ya no brilla como lámpara, las hojas son verde profundo y la buganvilia magenta. Se sumaron tronco oscuro, hoja amarilla vieja, coco verde, flor amarilla, tela turquesa y amarilla, teja y cobre |
| **Volcán natural** | Borde del cráter irregular, barrancas radiales y faldas que se funden con la meseta. La orilla de la selva ya no es un círculo |
| **Terreno más fino** | De 8 m a 5.3 m por celda (1.6 millones de triángulos, con Nanite) |
| **Palmas** | Anillos en el tronco, frondas viejas amarillentas, cocos verdes y maduros; 6 variantes |
| **Villas** | Canceles de aluminio, muros laterales con duela de madera, luces bajo el alero, camas de flores y pasos de piedra |
| **Hotel** | Canceles en cada habitación y jardineras con plantas en los 400 balcones |
| **Playa y alberca** | Sombrillas a gajos turquesa y blanco; camastros con ribete y toalla |
| **Vegetación nueva** | Pasto alto, matorral y camas de flores de cuatro colores |
| **Densidad** | 21,493 copias: segunda fila de palmas en toda la costa, selva cerrada en el volcán con sotobosque, 520 rocas en las faldas altas y 16 mil matas de pasto y matorral en la meseta |
| **Texturas sin repetición** | El material mezcla la misma textura a dos escalas (1× y 5.3×) |
| **Mar** | Oleaje animado: dos capas del mapa de olas del plugin Water, ancladas al mundo, con destellos de sol |
| **Luz** | Sol de media tarde (más alto, menos naranja), neblina más ligera, posproceso fotográfico |

## Ronda 2: viento

- Cada vértice del follaje guarda en su color (canal R) cuánto se mueve: 0 en la base, 1 en la punta de la fronda. Así la punta se mece y la base no se despega del tronco (`peso_viento()` en `herramientas/blender/comun.py`).
- `M_Follaje` es el material maestro con la función de viento de Unreal (`SimpleGrassWind`), usando ese peso. Lo usan hojas, nervaduras y flores; troncos y edificios quedan fijos.
- El mecido se calcula sólo a menos de 120 m de la cámara (`worldPositionOffsetDisableDistance`): lo cercano se mueve y lo lejano no cuesta.

## Qué sigue para que «no se sepa si es real»

- **Personas:** MetaHumans (plugins ya activados; falta reiniciar Unreal).
- **Agua del plugin Water:** espuma en la orilla y olas con altura real.
- **Más texturas CC0** en fachadas, telas, paja y mármol.
- **Detalle de Horizonte, restaurante y lobby** al nivel de la villa.

<!-- RLR · Ricardo López Reyero · rev 181218 -->
