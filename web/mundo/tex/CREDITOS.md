<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# Créditos de `web/mundo/tex/`

| Archivos | Origen | Licencia |
|---|---|---|
| `arena`, `arena_mojada`, `pasto`, `roca`, `roca_volcanica`, `madera`, `estuco`, `piedra` (color y `_n` normal) | Poly Haven — las mismas de [`unreal/fuentes/texturas/`](../../../archivo/unreal/fuentes/texturas/CREDITOS.md), reducidas para web | CC0 (dominio público) |
| `escaneo/estuco` `coralina` `volcanica` `laja` `roca` | Poly Haven: white_plaster_02 · coral_stone_wall · rock_wall_13 · rock_face_03 + rock_2 + cliff_side · rock_face_03 | CC0 |
| `escaneo/losa` `adoquin` `concreto` `asfalto` | Poly Haven: marble_01 · rock_2 + rock_surface · concrete_floor_02 · asphalt_07 | CC0 |
| `escaneo/teca` `nogal` `roble` `deck` `duela` `paja` | Poly Haven: teak_veneer · smoked_walnut_veneer · oak_veneer_03 · teak_veneer + walnut_veneer_02 · oak_veneer_03 + teak_veneer · thatch_roof_angled | CC0 |
| `escaneo/lino` `yute` `punto` | Poly Haven: rough_linen · hessian_230 · waffle_pique_cotton | CC0 |
| `escaneo/hojarasca` | Poly Haven: forest_leaves_03 | CC0 |
| `flora/` (hojas, cortezas) | Poly Haven; detalle en [`flora/CREDITOS.md`](flora/CREDITOS.md) | CC0 |
| `fauna/` (alas de mariposa y plumajes) | Dibujo propio, hecho en código: `herramientas/fauna/mariposas.py` y `aves.py`. Ninguna foto ni textura ajena | del proyecto |
| `agua_n.jpg` | `waternormals.jpg` de los ejemplos de three.js | MIT |

El resto de las texturas del mundo (mosaico, mármol, cuadros, flores) se pintan en código
al cargar la página (`materiales.js`, `flora.js`).

Los de `escaneo/` los prepara `herramientas/materiales/prepara.py` a partir de lo que baja `escaneados.py`; las fuentes no se guardan en el repo.
