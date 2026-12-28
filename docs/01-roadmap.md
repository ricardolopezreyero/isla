# 01 · Roadmap: del documento a la isla jugable

[← Volver al README](../README.md)

Basado en el [Plan de acción MVP](biblia/05-plan-de-accion-mvp.md). La regla del plan: **no construir toda la isla desde el inicio**. Pocas zonas, muy bien hechas, con Unreal Engine 5 + asset packs + 1–2 freelancers; después se crece por iteraciones.

## Dónde estamos

> **28-dic-2026 · cambio de rumbo:** la isla dejó Unreal y ahora es un **mundo caminable en el navegador, hecho con código** ([13 · El mundo web](13-mundo-web.md)). Las fases B, C y D quedaron cubiertas en esa versión: [isla.capitaltorreon.com/mundo](https://isla.capitaltorreon.com/mundo/). Las secciones de abajo conservan el plan original como referencia.

| Etapa | Duración estimada | Estado |
|---|---|---|
| Base · proyecto y dominio | — | ✅ Listo (25-oct-2026) |
| Fase A · Plan rápido | ≈ 1 semana | ✅ Plano completo de la isla en `data/mundo.json` |
| Fase B · La isla completa | ≈ 2–3 semanas | ✅ 28-dic-2026: volcán, playas, hotel (800 hab.), 80 villas, Villa Horizonte, marina y pista, en el mundo web |
| Fase C · Detalle visual | ≈ 4–6 semanas | ✅ Primera versión: materiales, mar, vegetación, día/noche, interiores amueblados. Se sigue puliendo por zonas |
| Fase D · Interactividad mínima | ≈ 2–4 semanas | ✅ Primera versión: caminar/volar, 100 personas, mapa, hora, fichas y carta. Faltan puertas, sentarse y sonido |
| **Versión 0.1 caminable** | | ✅ **Publicada el 28-dic-2026** |
| Pulir y dar vida (0.2) | continuo | 🟡 Sigue: más detalle por zona, puertas, sonido, fauna, experiencias |

Cuando cambie el estado, actualizar esta tabla **y** el arreglo `FASES` de [`web/index.html`](../web/index.html) (la sección «Cómo vamos» de la página), y desplegar.

## Qué entra en el MVP 0.1 (y qué no)

| Entra | Se deja para después |
|---|---|
| 1 zona de hotel con 1–2 tipos de habitación | El resto de las 800 habitaciones |
| 2–3 villas representativas, **una de ellas Villa Horizonte** (sala monumental, alberca infinita y una suite) | Las demás villas y Villa Horizonte completa |
| 1 playa principal + 1 alberca principal | Otras playas, marina operando, pista aérea |
| 1 restaurante principal con platillos estrella | Los demás restaurantes temáticos |
| Ciclo día/noche sencillo | Cielo, clima y fases de luna completos |
| Pocos NPC (staff y huéspedes con interacción mínima) | 1,200 NPC con rutinas, fauna, actividades, transporte interno |
| | Economía interna, gestión avanzada, usuarios-staff |

---

## Base · Proyecto y dominio ✅

- [x] Repo con biblia de diseño transcrita (6 documentos)
- [x] 640 piezas de catálogo en Markdown y JSON
- [x] Modelo financiero v3 replicado en código (`herramientas/modelo.py`)
- [x] Concept art ordenado en `referencias/renders/`
- [x] isla.capitaltorreon.com publicada «en construcción» (Worker `isla`)
- [x] Logo **ISLA / La Encantada** (26-oct)
- [x] Página privada [/proyecciones](https://isla.capitaltorreon.com/proyecciones) con login de CapitalTorreon, escenarios guardados y bitácora en D1 (26-oct)
- [x] Plan de personajes ([06](06-personajes.md)), islas y capacidad ([07](07-islas-y-capacidad.md)), bitácora ([08](08-bitacora.md)) y revisión de fallas ([09](09-revision-del-razonamiento.md)) (26-oct)
- [x] Unreal Engine 5.8.4 instalado, proyecto `unreal/IslaLaEncantada` en Git con LFS y Claude conectado por Unreal MCP (26-oct)

## Fase A · Plan rápido (≈ 1 semana) 🟡

Tomar el documento maestro y aterrizarlo en un mapa y en una lista cerrada.

- [ ] Mapa esquemático de la isla con zonas marcadas: hotel, villas, marina, pista, restaurante, spa, áreas naturales, staff village → guardar en `referencias/mapa/`
- [ ] Ubicar en el mapa la península oeste-suroeste del restaurante y la península de 270° de Villa Horizonte
- [ ] Lista exacta de features del MVP 0.1 (tabla de arriba, cerrada y firmada)
- [ ] 3–5 imágenes de referencia con IA: vista aérea, habitación estándar, villa con alberca privada, restaurante (ya hay 6 en `referencias/renders/`; faltan restaurante y baño)
- [ ] Cerrar las [decisiones abiertas](00-vision.md#decisiones-abiertas) 1 y 2 (ciclo y capacidad)
- [ ] Elegir y comprar asset packs: *Tropical Island / Resort / Marina / Luxury Villas* y *Modern Hotel Interior / Luxury Room / Spa*
- [ ] Contactar a los freelancers con el mensaje de [02-equipo.md](02-equipo.md)
- [ ] Moodboard de «gente bonita La Encantada» (30–50 referencias de estilo, sin personas reales identificables) → `referencias/personajes/`
- [x] Plataforma sólo para mayores de 18 años (decidido el 26-oct-2026)
- [x] Estancia de 12:00 a 12:00 y sol en la hora real de la región (decidido el 26-oct-2026)
- [x] Villa Horizonte: una por isla, 25 suites, 60 personas, 10 veces el precio ([10](10-villa-horizonte.md)) (26-oct-2026)
- [ ] Lista de espera con la pregunta de precio (para medir el dato que más mueve las proyecciones)

**Entregables:** mapa de zonas · lista del MVP 0.1 · carpeta de concept art.

## Fase B · Greybox en Unreal (≈ 2–3 semanas)

El environment artist arma la isla en bloques, sin detalle.

- [x] Forma de la isla: topografía sencilla, cráter, rocas, playas (26-oct, [11](../archivo/docs/11-greybox-fase-b.md))
- [x] Caminos y edificios como bloques (26-oct): hotel, 80 villas, Horizonte, restaurante, marina, pista, spa y staff
- [x] **Isla v2 con objetos hechos en casa** (26-oct, [12](../archivo/docs/12-fabrica-en-casa.md)): terreno real con volcán y cráter, 50 modelos propios, 1,170 piezas colocadas, mar translúcido, colisión para caminar
- [ ] Escala real: alturas, distancias caminables, tamaño de habitación (Suite Retorno = 100 m² + terraza) y villas
- [ ] Recorrido a pie de punta a punta cronometrado (¿cuánto se tarda una persona en cruzar 3–4 km?)
- [ ] Personajes: 4 rostros base en MetaHuman (2 y 2) + prueba de multitud de 50 NPC midiendo cuadros por segundo

**Entregables:** versión jugable muy básica donde ya se camina · layout aprobado (forma, distancias, zonas).

## Fase C · Detalle visual (≈ 4–6 semanas)

- [ ] Sustituir bloques por modelos de hotel, villas, marina y restaurante (asset packs)
- [ ] **1 habitación completa**: cama (colchón 32–38 cm + topper 5–8 cm, altura 55–60 cm), baño con regadera de lluvia 25–35 cm en espacio de 100×140 cm, WC tipo washlet en recinto propio, doble lavabo con 70–80 cm entre ellos, luz 2700 K con dimmer
- [ ] **1 villa de lujo** con alberca privada y vista al mar
- [ ] **Restaurante principal (hero area):** mesas, barra semicircular, cocina visible opcional, platillos del menú en 3D sencillo o en UI con imágenes
- [ ] Iluminación: día soleado, atardecer y noche; luces cálidas en zonas de lujo
- [ ] Flora del MVP: palmeras, almendros, buganvilias, hibiscos, plumerias (de [flora.json](../data/flora.json))

**Entregables:** isla atractiva en las zonas del MVP · habitación y villa funcionales y decoradas · restaurante presentable.

## Fase D · Interactividad mínima (≈ 2–4 semanas)

- [ ] Movimiento libre del jugador y cámara
- [ ] Entrar y salir de habitación y villa
- [ ] Abrir puertas, prender/apagar luces, sentarse, acostarse
- [ ] Entrar al restaurante, ver el menú interactivo (leído de [platillos.json](../data/platillos.json)) y sentarse a la mesa
- [ ] NPC: recepcionista en el lobby, mesero en el restaurante, 2–4 huéspedes
- [ ] UI simple: menú del restaurante y cambiar la hora del día
- [ ] Pantalla «Llegada de hoy»: una mujer y un hombre nuevos, ↻ al azar, estudio rápido y vestidor en la habitación
- [ ] Bitácora: el juego escribe llegada, look, comida y salida en la API del Worker
- [ ] Prueba de servidores: 2 zonas y 20 jugadores reales

**Entregables:** demo jugable para recorrer la isla, explorar habitación y villa, visitar el restaurante y ver la vida básica del resort.

---

## Después del MVP 0.1 (versiones 0.2 en adelante)

En orden sugerido, cada una se puede publicar y mostrar por separado:

1. **Mar:** arrecifes, buceo y snorkel (efectos de luz, color por profundidad, sonido amortiguado), tortugas, mantarrayas, delfines → [fauna marina](../catalogo/fauna.md)
2. **Vida:** fauna terrestre y aves en zonas de observación; más NPC con turnos y rutas
3. **Gastronomía completa:** más restaurantes y bares, cristalería por bebida, menú de vinos
4. **Spa:** los 120 masajes como servicio reservable
5. **Tiendas:** las 3 tiendas con inventario de 200 piezas
6. **Experiencias:** sistema de reservas para las 100 actividades
7. **Multijugador:** llegar con la «familia», compartir habitación o villa, reservar juntos
8. **Economía:** reservas sin sobreventa, moneda virtual, usuarios-staff con comisiones y propinas
9. **Publicación:** jugar desde el navegador en isla.capitaltorreon.com (Pixel Streaming) o descarga

## Plan B más barato

Si el realismo no fuera prioridad: probar el flujo de experiencia en **Fortnite UEFN** o **Roblox** con assets prehechos y dejar la versión hiperrealista para Unreal. Hoy no se toma: ya se va con Unreal Engine 5.

<!-- RLR · Ricardo López Reyero · rev 181218 -->
