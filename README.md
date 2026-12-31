# ISLA · La Encantada

**Ver en vivo: [isla.capitaltorreon.com](https://isla.capitaltorreon.com)** · **caminar la isla: [/mundo](https://isla.capitaltorreon.com/mundo/)** · proyecciones privadas: [/proyecciones](https://isla.capitaltorreon.com/proyecciones) (con el login de CapitalTorreon)

Un mundo 3D persistente, calidad AAA, ambientado en una isla volcánica privada convertida en el mega-resort de lujo más cuidado que exista. La meta es que cualquiera que entre diga: *«esto es mucho mejor que cualquier resort real; pensaron en absolutamente todo»*.

> **Estado (28-dic-2026):** **caminable en el navegador**, hecha 100 % con código (sin Unreal): hotel de 800 habitaciones, 80 villas, Villa Horizonte, casas del árbol, arte, 1,450 habitantes con los que se puede platicar ([14](docs/14-habitantes-y-charla.md)), mapa, hora del día y carta del restaurante. Qué hay dentro: [docs/13](docs/13-mundo-web.md). **Cómo se hace cualquier cambio: [guía del proyecto](docs/18-guia-del-proyecto.md).**
>
> **Estado anterior (26-oct-2026):** base lista, página «en construcción» publicada, proyecciones privadas con login y bitácora funcionando, plan de personajes y revisión de números hechos. (Ver [roadmap](docs/01-roadmap.md)).

![Isla La Encantada al atardecer](referencias/renders/06-panoramica-isla.png)

---

## La isla en números

| | |
|---|---|
| Isla | volcánica, **3–4 km** de diámetro, cráter central, laderas verdes, acantilados, playas de arena blanca y bahías |
| Habitaciones | **800** · **hasta 4 personas** · **1 USD/noche** de lanzamiento |
| Villas | **80** de ultra lujo · **hasta 10–12 personas** · **100 USD/noche** de lanzamiento |
| Villa Horizonte | **1 por isla** · 25 suites · **hasta 60 personas** · **1,000 USD/noche** de lanzamiento: un anfitrión paga e invita a sus amigos ([10](docs/10-villa-horizonte.md)) |
| Estancia | Cada noche va de **12:00 a 12:00**, como un hotel |
| Capacidad por isla | **4,220 huéspedes** máximo (2,685 en promedio) · **sin sobreventa** |
| Staff | **1,820 por isla** (2 por llave + 60 de Horizonte; NPC + usuarios-staff) |
| Islas | Una por **región horaria e idioma**; La Encantada es la primera. Se abre la siguiente cuando la última se llena ([07](docs/07-islas-y-capacidad.md)) |
| Personajes | Gente bonita: cada sesión llega una mujer nueva y un hombre nuevo, al azar y ajustables, sin desnudos ([06](docs/06-personajes.md)) |
| Ciclo de luz | El sol sigue la hora real de la región: atardecer de 20:00 a 21:30 y noche de 22:00 a 6:00 |
| Motor | **three.js en el navegador**, 100 % código de este repo ([13](docs/13-mundo-web.md)) |

## Cómo está organizado este repo

```
isla/
├── README.md                ← estás aquí
├── docs/                    ← el proyecto, explicado
│   ├── 00-vision.md             qué es, zonas, principios, decisiones abiertas
│   ├── 01-roadmap.md            fases A–D del MVP 0.1 con checklist y entregables
│   ├── 02-equipo.md             roles, freelancers sugeridos y mensaje para contactarlos
│   ├── 03-modelo-financiero.md  el Excel v3 explicado + lectura crítica
│   ├── 05-web-y-dominio.md      isla.capitaltorreon.com: Worker, login, base D1, despliegue
│   ├── 06-personajes.md         avatares: gente bonita, al azar, ajustables, sin desnudos
│   ├── 07-islas-y-capacidad.md  4 por habitación, 12 por villa, islas por región, «siempre llena»
│   ├── 08-bitacora.md           el diario de cada huésped: qué se registra y cómo
│   ├── 09-revision-del-razonamiento.md  las fallas encontradas y los números v4
│   ├── 10-villa-horizonte.md    la villa más especial: el anfitrión paga e invita a 59 amigos
│   ├── 13-mundo-web.md          el mundo caminable en el navegador: por qué y qué hay dentro
│   ├── 14 a 17                  habitantes y charla · evaluación de cuartos y villas · realismo
│   ├── 18-guia-del-proyecto.md  **CÓMO SE HACE CADA CAMBIO:** qué tocar, qué correr, cómo probar y publicar
│   └── biblia/                  los documentos maestros transcritos tal cual
├── catalogo/                ← los catálogos legibles (generados desde data/)
├── data/                    ← los mismos catálogos en JSON y **mundo.json: qué hay en la isla y dónde**
├── referencias/renders/     ← concept art original (PNG)
├── fuentes/                 ← los originales: pdf/, texto/ (extraído) y modelo/ (Excel)
├── herramientas/            ← mundo.py (mover, revisar, rehacer) y las fábricas
│   ├── estudio/             ← forma de la isla, edificios, luz horneada y personas
│   ├── objetos/ arte/ materiales/
│   └── pruebas/             ← medir, comparar fotos y comprobar
├── migraciones/             ← tablas de la base D1 `isla` (escenarios y bitácora)
├── src/                     ← el Worker: página privada /proyecciones y su API
├── archivo/                 ← lo anterior: el proyecto de Unreal y sus documentos
├── web/                     ← lo que se publica en isla.capitaltorreon.com (+ web/proyecciones/modelo.js)
│   └── mundo/               ← el mundo caminable: js/ (una carpeta por tema), modelos/, datos/, tex/
└── wrangler.jsonc           ← configuración del Worker de Cloudflare
```

## Biblia de diseño

Los documentos maestros, transcritos fielmente desde los PDF ([índice](docs/biblia/README.md)):

| # | Documento | Qué define |
|---|---|---|
| 1 | [Prompt maestro v2 · lujo máximo](docs/biblia/01-prompt-maestro-v2.md) | El mundo completo: topografía, ciclo día/noche, capacidad, camas y baños al centímetro, luz, flora, fauna, arrecifes y gastronomía |
| 2 | [Restaurante principal](docs/biblia/02-restaurante-principal.md) | El ícono de la isla: fine dining frente al atardecer, 120–150 comensales, península oeste-suroeste |
| 3 | [Suite Retorno 100](docs/biblia/03-suite-retorno-100.md) | Suite de 100 m² + terraza: el santuario personal de cada huésped |
| 4 | [Villa Horizonte 50](docs/biblia/04-villa-horizonte-50.md) | Arquitectura original (50 personas, 20 suites, 270°). La versión vigente es [docs/10](docs/10-villa-horizonte.md): 25 suites y 60 personas |
| 5 | [Plan de acción MVP](docs/biblia/05-plan-de-accion-mvp.md) | Cómo llegar rápido y barato a una demo jugable (fases A–D) |
| 6 | [Freelancers México](docs/biblia/06-freelancers-mexico.md) | Los dos perfiles a contratar y el mensaje para contactarlos |

## Catálogos

Cada catálogo existe dos veces: en Markdown para leerlo y en JSON para que el juego y la web lo consuman.

| Catálogo | Piezas | Secciones | Leer | Datos |
|---|---:|---|---|---|
| Flora | 50 | costa y playa · selva y laderas · sotobosque · jardines del resort · flora marina | [flora.md](catalogo/flora.md) | [flora.json](data/flora.json) |
| Fauna | 70 | marina · costera · terrestre · aves · jardines | [fauna.md](catalogo/fauna.md) | [fauna.json](data/fauna.json) |
| Experiencias | 100 | mar y buceo · navegación · playa · aire · tierra · spa · gastronomía · arte · tecnología · eventos | [experiencias.md](catalogo/experiencias.md) | [experiencias.json](data/experiencias.json) |
| Platillos | 100 | mexicana · Estados Unidos · peruana · internacional y postres · selección adicional | [platillos.md](catalogo/platillos.md) | [platillos.json](data/platillos.json) |
| Masajes | 120 | cuerpo completo · espalda · piernas y pies · cabeza y rostro · terapéuticos · en pareja | [masajes.md](catalogo/masajes.md) | [masajes.json](data/masajes.json) |
| Tiendas | 200 | Orillas del Mar (60) · Joya del Océano (70) · Gabinete de La Encantada (70) | [tiendas.md](catalogo/tiendas.md) | [tiendas.json](data/tiendas.json) |
| **Total** | **640** | | | [indice.json](data/indice.json) |

## Concept art

| | | |
|---|---|---|
| ![Vista aérea](referencias/renders/01-vista-aerea-pista-y-marina.png) | ![Villa con alberca infinita](referencias/renders/03-villa-alberca-infinita.png) | ![Tienda Orillas del Mar](referencias/renders/02-tienda-orillas-del-mar.png) |
| Vista aérea: pista sobre el mar, cráter, villas y marina | Villa con alberca infinita frente al mar | Tienda Orillas del Mar |
| ![Habitación estándar](referencias/renders/04-habitacion-estandar.png) | ![Atardecer en el volcán](referencias/renders/05-atardecer-volcan.png) | ![Panorámica](referencias/renders/06-panoramica-isla.png) |
| Habitación estándar con terraza | Atardecer sobre el volcán | Panorámica de la isla |

## Comandos

Regenerar catálogos (después de cambiar un texto en `fuentes/texto/` o el script):

```bash
python3 herramientas/catalogos.py
```

Recalcular el Excel v3 en código (después de cambiar un supuesto en `herramientas/modelo.py`):

```bash
python3 herramientas/modelo.py
```

Comparar los escenarios v4 (el mismo modelo de /proyecciones):

```bash
node herramientas/proyecciones.mjs
```

Cambiar el mundo — todo está en la [guía del proyecto](docs/18-guia-del-proyecto.md). Por ejemplo, mover el lobby 20 m al norte y comprobar:

```bash
python3 herramientas/mundo.py mueve lobby 0 20
python3 herramientas/mundo.py rehaz
ISLA_GPU=1 bash herramientas/pruebas/todo.sh
```

Publicar en isla.capitaltorreon.com:

```bash
npm ci && env -u CLOUDFLARE_API_TOKEN -u CLOUDFLARE_ACCOUNT_ID npx wrangler deploy
```

## Bitácora

| Fecha | Qué pasó |
|---|---|
| 23–24 nov 2025 | Concept art generado con IA (5 imágenes ChatGPT + 1 Gemini) |
| 2025–2026 | Biblia de diseño v2, catálogos, plan MVP, freelancers y modelo financiero v3 |
| 25 oct 2026 | Repo estructurado, catálogos a JSON, modelo en código, isla.capitaltorreon.com «en construcción» publicada · Unreal Engine 5 en descarga |
| 26 oct 2026 | **Fábrica en casa:** 50 objetos hechos con código en Blender (terreno con volcán y cráter, palmas, edificios, muebles al centímetro, yate, pista); isla v2 con 1,459 piezas en Unreal (agua por profundidad, luz de atardecer, colisión para caminar); costo $0 |
| 26 oct 2026 | **Fase B:** greybox de la isla completa en Unreal (nivel L_Isla, 354 bloques a escala), construido por Claude vía Unreal MCP |
| 26 oct 2026 | Precios de lanzamiento: Horizonte 1,000 USD, villa 100, habitación 1; empezar abajo y subir con experimentos |
| 26 oct 2026 | Decisiones: mayores de 18 · estancia de 12:00 a 12:00 · sol en hora real · Villa Horizonte (1 por isla, 25 suites, 60 personas, 10 veces el precio) |
| 26 oct 2026 | Logo ISLA / La Encantada · regla de 4 por habitación y 12 por villa · plan de personajes · islas por región · bitácora · modelo v4 y revisión de fallas · /proyecciones privada con login y base D1 |
| 28 dic 2026 | Cambio de rumbo: adiós Unreal. La isla completa se rehízo como mundo caminable en el navegador, 100 % código: arquitectura por modelos, mar, vegetación, día y noche, 100 personas, mapa y carta. Publicado en /mundo |
| 28 dic 2026 | **Estructura para dos años de ajustes:** el mundo en un solo archivo de datos, una carpeta por tema, luz de interiores horneada, modelos y texturas comprimidos, entrada sin congelones, panel de ajustes y [guía del proyecto](docs/18-guia-del-proyecto.md) |
| 31 dic 2026 | **Se puede ir con gente de verdad:** los visitantes se ven unos a otros, platican en privado con texto, fotos y audio (hasta 50 juntos), y se juega con controles de PlayStation, Xbox, Nintendo y Wii ([20](docs/20-visitantes-chat-y-controles.md)) |
| 31 dic 2026 | **Más plática y más fácil de compartir:** emojis, animados, GIF, reacciones y respuestas; varios avatares por persona, cada uno con su historia; todo lo platicado con los habitantes se guarda; y dos botones, «Código QR» y «Descargar», para invitar y llevarse la vista ([20](docs/20-visitantes-chat-y-controles.md)) |

<!-- RLR · Ricardo López Reyero · Torreón, Coahuila, México · rev 181218 · EYE -->
