# RLR · Isla La Encantada — Ricardo López Reyero

# Créditos y licencias de `web/mundo/modelos/gente/`

Todos los personajes (`p01.glb` … `p36.glb`) se generan con `herramientas/estudio/gente.py`
a partir de **un solo origen**:

**Microsoft Rocketbox Avatar Library** — <https://github.com/microsoft/Microsoft-Rocketbox>
(commit `0943055db6ec570bcef9f2c8b41c9e5467c808f9`). Copyright (c) 2020 Microsoft. **Licencia MIT.**

De ahí salen las mallas, los esqueletos, las texturas y la captura de movimiento. Aquí se
redistribuyen modificados: escala a metros, esqueleto reducido a 22 huesos renombrados, dedos
horneados, texturas reducidas a 1024 px (color) y 512 px (normales y rugosidad, derivada del
mapa especular), ropa pasada a gris para poder teñirla, variantes de tez y de color de pelo,
cabezas, prendas y piernas combinadas entre avatares, faldas hechas por código, retoque de rostro y figura (malla), piel emparejada, maquillaje, cejas y
barba pintados sobre la textura, ropa entallada, costuras dibujadas, expresión de reposo y seis gestos mezclados de
las claves faciales de los archivos `*_facial.fbx`, y clips remuestreados (caminata en el sitio a 1.3 m/s).

Hechos aquí por código (no vienen de terceros): el parche bordado «Isla La Encantada», la placa del
nombre, el cinturón del uniforme y los anteojos. El bordado es un dibujo rasterizado con las
tipografías **Caladea** (SIL OFL 1.1) e **Inter** (SIL OFL 1.1); no se redistribuyen las fuentes.

| Archivo | Cabeza y pelo | Otras piezas (prenda de arriba, de abajo, piernas y calzado) | Licencia |
|---|---|---|---|
| `p01.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_01` | `Adults/Female_Adult_17`, `Professions/Sports_Female_02` | MIT |
| `p02.glb` (huésped) | `Assets/Avatars/Adults/Male_Adult_08` | — | MIT |
| `p03.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_03` | `Adults/Female_Adult_17` | MIT |
| `p04.glb` (huésped) | `Assets/Avatars/Professions/Business_Male_01` | `Adults/Male_Adult_11`, `Professions/Sports_Male_04` | MIT |
| `p05.glb` (huésped) | `Assets/Avatars/Adults/Female_Party_02` | `Adults/Female_Party_02`, `Professions/Sports_Female_02` | MIT |
| `p06.glb` (huésped) | `Assets/Avatars/Adults/Male_Adult_12` | — | MIT |
| `p07.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_14` | `Adults/Female_Adult_03`, `Adults/Female_Party_02` | MIT |
| `p08.glb` (huésped) | `Assets/Avatars/Adults/Male_Adult_10` | `Adults/Male_Adult_09` | MIT |
| `p09.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_17` | — | MIT |
| `p10.glb` (huésped) | `Assets/Avatars/Professions/Medical_Male_01` | `Adults/Male_Adult_12`, `Professions/Sports_Male_04` | MIT |
| `p11.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_15` | `Adults/Female_Party_02` | MIT |
| `p12.glb` (huésped) | `Assets/Avatars/Adults/Male_Adult_16` | `Professions/Sports_Male_01`, `Professions/Sports_Male_04` | MIT |
| `p13.glb` (personal) | `Assets/Avatars/Adults/Female_Adult_05` | `Adults/Female_Party_02`, `Professions/Medical_Female_01` | MIT |
| `p14.glb` (personal) | `Assets/Avatars/Professions/Business_Male_06` | — | MIT |
| `p15.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_12` | `Adults/Female_Adult_17`, `Adults/Female_Party_02` | MIT |
| `p16.glb` (huésped) | `Assets/Avatars/Professions/Police_Male_07` | `Adults/Male_Adult_06`, `Adults/Male_Adult_08` | MIT |
| `p17.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_08` | `Adults/Female_Adult_17`, `Professions/Sports_Female_02` | MIT |
| `p18.glb` (huésped) | `Assets/Avatars/Adults/Male_Adult_02` | `Adults/Male_Adult_08` | MIT |
| `p19.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_13` | `Adults/Female_Adult_17`, `Professions/Medical_Female_01` | MIT |
| `p20.glb` (huésped) | `Assets/Avatars/Professions/Sports_Male_01` | `Professions/Sports_Male_04` | MIT |
| `p21.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_07` | `Adults/Female_Adult_01`, `Adults/Female_Party_02` | MIT |
| `p22.glb` (huésped) | `Assets/Avatars/Professions/Police_Male_06` | `Professions/Sports_Male_01`, `Professions/Sports_Male_04` | MIT |
| `p23.glb` (huésped) | `Assets/Avatars/Adults/Female_Adult_15` | `Adults/Female_Party_02`, `Professions/Sports_Female_02` | MIT |
| `p24.glb` (huésped) | `Assets/Avatars/Professions/Business_Male_05` | `Adults/Male_Adult_11` | MIT |
| `p25.glb` (huésped) | `Assets/Avatars/Professions/Sports_Female_02` | `Adults/Female_Adult_17`, `Adults/Female_Party_02` | MIT |
| `p26.glb` (huésped) | `Assets/Avatars/Professions/Business_Male_05` | `Adults/Male_Adult_12` | MIT |
| `p27.glb` (personal) | `Assets/Avatars/Professions/Business_Female_04` | `Adults/Female_Adult_15`, `Adults/Female_Party_02` | MIT |
| `p28.glb` (personal) | `Assets/Avatars/Professions/Business_Male_03` | `Adults/Male_Adult_08` | MIT |
| `p29.glb` (personal) | `Assets/Avatars/Professions/Sports_Female_01` | `Adults/Female_Adult_01`, `Adults/Female_Party_02` | MIT |
| `p30.glb` (personal) | `Assets/Avatars/Professions/Business_Male_02` | `Adults/Male_Adult_11` | MIT |
| `p31.glb` (personal) | `Assets/Avatars/Adults/Female_Adult_11` | `Adults/Female_Adult_17`, `Adults/Female_Party_02` | MIT |
| `p32.glb` (personal) | `Assets/Avatars/Professions/Sports_Male_04` | `Adults/Male_Adult_08` | MIT |
| `p33.glb` (personal) | `Assets/Avatars/Adults/Female_Adult_14` | `Adults/Female_Party_02`, `Professions/Medical_Female_01` | MIT |
| `p34.glb` (personal) | `Assets/Avatars/Adults/Male_Adult_20` | `Adults/Male_Adult_08` | MIT |
| `p35.glb` (personal) | `Assets/Avatars/Professions/Business_Female_01` | `Adults/Female_Adult_01`, `Adults/Female_Party_02` | MIT |
| `p36.glb` (personal) | `Assets/Avatars/Adults/Male_Adult_07` | `Adults/Male_Adult_11` | MIT |

| Clip | Archivo de origen (`Assets/Animations/…`) | Licencia |
|---|---|---|
| `caminar` (mujeres) | `all_animations_max_motextr_xy/f_walk_neutral.max.fbx` | MIT |
| `quieto` (mujeres) | `all_animations_max_motextr_static/f_idle_breathe_02.max.fbx` | MIT |
| `caminar` (hombres) | `all_animations_max_motextr_xy/m_walk_neutral.max.fbx` | MIT |
| `quieto` (hombres) | `all_animations_max_motextr_static/m_idle_breathe_02.max.fbx` | MIT |

La idea del parpadeo, los saltos de ojos y el contacto visual de `web/mundo/js/gente/molde_gente.js` sigue a **Avatar
Studio** (Copyright (c) 2026 Rohit Biradar, licencia MIT); el código está escrito aquí, no copiado.

No se usa ningún otro recurso de terceros (ni Mixamo, ni MakeHuman, ni Ready Player Me).

Cita sugerida por los autores: M. Gonzalez-Franco et al., «The Rocketbox library and the utility
of freely available rigged avatars», *Frontiers in Virtual Reality*, 2020,
doi:10.3389/frvir.2020.561558.

## Texto de la licencia (debe acompañar a las copias)

```
MIT License

Copyright (c) 2020 Microsoft

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
