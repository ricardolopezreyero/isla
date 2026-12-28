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
| Techo de realismo | El más alto (Lumen, Nanite) | Alto, pero no llega a cine: sin iluminación global ni trazado de rayos |

La decisión: **la isla tiene que poder caminarse hoy, desde un link, y mejorarse por partes**. Unreal
sigue siendo la opción si algún día se quiere un tráiler cinematográfico; el plano, los modelos (GLB) y
los catálogos de este repo se pueden llevar allá sin rehacerlos. Lo de Unreal queda archivado en
[04-unreal.md](04-unreal.md), [11](11-greybox-fase-b.md) y [12](12-fabrica-en-casa.md).

## 2. Qué hay dentro

- **La isla completa:** volcán con cráter, selva, laguna turquesa con arrecife, playas, 3.7 km de lado a lado.
- **Arquitectura:** 20 alas de hotel (800 habitaciones), lobby, alberca principal, club de playa, 3 tiendas,
  suite modelo, spa con 8 cabinas, restaurante La Encantada en terrazas, 80 villas (3 variantes),
  **Villa Horizonte**, seis casas del árbol, club náutico, marina con yates, pista con jets, casas de staff y mirador del cráter.
- **Vida:** 1,450 habitantes con nombre e historia (870 visitantes y 580 del equipo) con los que se puede platicar
  ([14](14-habitantes-y-charla.md)); mariposas, colibríes, guacamayas, pelícanos, garzas y luciérnagas.
- **Naturaleza:** ≈ 80,000 plantas de 35 especies con viento (palmas con cocos y dátiles, frutales, flores), 2,676 rocas,
  39 rincones con asientos; mar con oleaje; arrecife en el que se nada y se bucea; cielo con nubes, luna y estrellas.
- **Sonido espacial:** olas, viento, cantos de aves por hora, grillos, agua, fuego y murmullo, cada uno desde su lugar.
- **Llegada:** portada → sesión → avatar → terraza de la alberca al atardecer, con alguien que recibe por nombre.
- **Interfaz:** caminar/correr/volar, mapa con teletransporte (M), hora del día (H), fichas de cada lugar,
  la carta del restaurante (E), minimapa y selector de calidad.

Controles: **W A S D** caminar · **ratón** mirar · **Shift** correr · **F** volar · **M** mapa · **H** hora ·
**V** verte desde otro ángulo · **E** o clic platicar, sentarse, encender luces · **N** sonido · en el mar **C** baja y **Espacio** sube.
En celular: un dedo a la izquierda camina, a la derecha mira.

## 3. Cómo está armado (para iterar por partes)

```
herramientas/estudio/        ← LA FÁBRICA (Python; corre sin abrir Blender)
  geo.py                       forma de la isla: alturas, playas, laguna, máscaras
  plano.py                     dónde va cada edificio y cada calle
  exporta_datos.py             → web/mundo/datos/ (alturas.bin, mascaras.png, plano.json, menu.json)
  base.py · kit.py             piezas de construcción (muros, cristal, albercas, muebles)
  arquitectura.py              un `def` por edificio: villa(), ala(), horizonte(), restaurante()…
  fabrica.py                   construye SÓLO los modelos que le pidas → web/mundo/modelos/<nombre>.glb
  gente.py                     personajes vestidos y animados → web/mundo/modelos/gente/

web/mundo/                   ← EL MUNDO (JavaScript sin compilar; three.js incluido en lib/)
  js/capas.js                  la lista de capas, en orden. Cada capa es un archivo independiente:
  js/capa_terreno.js             relieve            js/capa_playa.js       palapas y camastros
  js/capa_mar.js                 mar                js/capa_luces.js       luces de noche
  js/capa_edificios.js           edificios          js/capa_gente.js       los habitantes
  js/capa_caminos.js             calles y faroles   js/capa_vegetacion.js  plantas
  js/capa_yo.js                  tu avatar          js/capa_charla.js      platicar con la gente
  js/capa_arrecife.js            corales y peces    js/capa_rocas.js       rocas y riscos
  js/capa_fauna.js               animales           js/capa_sonido.js      sonido espacial
  js/capa_agua.js                regaderas, lavabos y tinas que funcionan   js/capa_brisa.js   ventiladores de techo
  js/capa_espejos.js             espejos            js/pose.js · naturalidad.js   posturas · cómo platican
  js/materiales.js             todos los materiales, por nombre (un cambio aquí repinta toda la isla)
  js/cielo.js · mar.js · terreno.js · flora.js    sol y clima · agua · suelo · especies de plantas
  js/lugares.js · ui.js        puntos de llegada y fichas · interfaz
```

Regla de oro: **cada cosa vive en un solo archivo**. Si una capa falla, las demás siguen cargando.

### Recetas

| Quiero cambiar… | Toco sólo… | Y corro… |
|---|---|---|
| El diseño de la villa (o cualquier edificio) | `arquitectura.py` → `def villa()` | `python herramientas/estudio/fabrica.py villa` |
| Un material (mármol, madera, agua de alberca) | `web/mundo/js/materiales/materiales.js` | nada: recargar la página |
| Dónde va un edificio o una calle | `plano.py` | `python herramientas/estudio/exporta_datos.py` |
| La forma de la isla o una playa | `geo.py` | `exporta_datos.py` |
| Cuánta gente hay, por dónde camina | `capa_gente.js` (y `calidad.gente` en `main.js`) | nada |
| La ropa o los personajes | `gente.py` | `python herramientas/estudio/gente.py --solo p03` |
| Plantas: especies, densidad, dónde crecen | `flora.js` / `capa_vegetacion.js` | nada |
| Luz, hora, color del cielo, niebla | `cielo.js` | nada |
| El color o el oleaje del mar | `mar.js` | nada |
| Textos de las fichas, puntos de llegada | `ui.js` / `lugares.js` | nada |
| Dónde aparece quien entra | `lugares.js` → `llegada` (la gente y los paseos de esa escena: `capa_gente.js`) | nada |
| Quién trabaja en la isla y dónde | `personas.py` → `EQUIPOS`; puestos en `capa_gente.js` | `python3 herramientas/estudio/personas.py` |
| Los retratos del selector de avatar | — | `node herramientas/estudio/minis.cjs` (con un servidor en la raíz, puerto 8767) |
| Animales / sonidos | `capa_fauna.js` / `capa_sonido.js` | nada |
| Agregar algo nuevo | un archivo `capa_<nombre>.js` + una línea en `capas.js` | nada |

La fábrica necesita Python 3.11+ con `bpy` (Blender como módulo), `numpy` y `pillow`:
`python -m venv .venv && .venv/bin/pip install bpy numpy pillow`.

### Probar y publicar

```bash
cd web && python3 -m http.server 8765        # abrir http://localhost:8765/mundo/
cd ~/Code/isla && env -u CLOUDFLARE_API_TOKEN -u CLOUDFLARE_ACCOUNT_ID npx -y wrangler@latest deploy
```

Parámetros útiles del link: `?lugar=villa` (alberca, lobby, playa, suite, restaurante, horizonte, spa,
marina, pista, mirador) · `&hora=18.5` · `&calidad=alta|media|baja` · `&pos=e,n,rumbo` · `&ui=0` (sin interfaz) ·
`&solo=terreno,mar` o `&sin=gente` (cargar sólo unas capas) · `&vivero=1` (todas las plantas en fila) · `&habla=<id>` (ir directo con alguien) ·
`&yo=p05` (avatar, sin pasar por la portada).

## 4. Qué tan realista es, sin adornos

Es 3D en tiempo real de buena calidad —materiales físicos con texturas de foto, sombras, agua con reflejo
y profundidad, noche con luces cálidas— pero **no es fotorrealismo de cine**. Lo que más separa a esta
versión de una foto:

1. No hay rebote de luz calculado; los interiores usan una aproximación (`techos.js`) que ya no los deja planos.
2. La gente aguanta a dos metros; de muy cerca se nota la base de calidad media.
3. Desde el aire, la selva deja ver huecos entre copas.
4. Falta medir la fluidez en computadoras y celulares reales.

El método, los escaneos y las herramientas propias están en [16-metodologia-de-realismo.md](16-metodologia-de-realismo.md).

Todo eso se mejora por partes, con las recetas de arriba, sin rehacer el mundo.

## 5. Créditos y licencias

- **three.js** y **three-mesh-bvh** (MIT), incluidos en `web/mundo/lib/`.
- **Personas:** Microsoft Rocketbox Avatar Library (MIT) — ver [`web/mundo/modelos/gente/CREDITOS.md`](../web/mundo/modelos/gente/CREDITOS.md).
- **Texturas** de `web/mundo/tex/`: ver [`web/mundo/tex/CREDITOS.md`](../web/mundo/tex/CREDITOS.md).
- Todo lo demás (isla, arquitectura, plantas, mar, cielo, interfaz) está hecho en código en este repo.
