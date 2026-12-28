# RLR · Isla La Encantada — Ricardo López Reyero

# Créditos y licencias de `web/mundo/modelos/gente/`

Todos los personajes (`p01.glb` … `p14.glb`) se generan con `herramientas/estudio/gente.py`
a partir de **un solo origen**:

**Microsoft Rocketbox Avatar Library** — <https://github.com/microsoft/Microsoft-Rocketbox>
(commit `0943055db6ec570bcef9f2c8b41c9e5467c808f9`). Copyright (c) 2020 Microsoft. **Licencia MIT.**

De ahí salen las mallas, los esqueletos, las texturas y la captura de movimiento. Aquí se
redistribuyen modificados: escala a metros, esqueleto reducido a 22 huesos renombrados, dedos
horneados, texturas reducidas a 1024 px, ropa pasada a gris para poder teñirla y clips
remuestreados (caminata en el sitio a 1.3 m/s).

| Archivo | Avatar de origen | Licencia |
|---|---|---|
| `p01.glb` | `Assets/Avatars/Adults/Female_Adult_01` | MIT |
| `p02.glb` | `Assets/Avatars/Adults/Male_Adult_08` | MIT |
| `p03.glb` | `Assets/Avatars/Adults/Female_Adult_03` | MIT |
| `p04.glb` | `Assets/Avatars/Adults/Male_Adult_01` | MIT |
| `p05.glb` | `Assets/Avatars/Adults/Female_Party_02` | MIT |
| `p06.glb` | `Assets/Avatars/Adults/Male_Adult_12` | MIT |
| `p07.glb` | `Assets/Avatars/Adults/Female_Adult_11` | MIT |
| `p08.glb` | `Assets/Avatars/Adults/Male_Adult_09` | MIT |
| `p09.glb` | `Assets/Avatars/Adults/Female_Adult_17` | MIT |
| `p10.glb` | `Assets/Avatars/Adults/Male_Adult_11` | MIT |
| `p11.glb` | `Assets/Avatars/Adults/Female_Adult_15` | MIT |
| `p12.glb` | `Assets/Avatars/Adults/Male_Adult_16` | MIT |
| `p13.glb` | `Assets/Avatars/Professions/Pilot_Female_02` | MIT |
| `p14.glb` | `Assets/Avatars/Professions/Business_Male_06` | MIT |

| Clip | Archivo de origen (`Assets/Animations/…`) | Licencia |
|---|---|---|
| `caminar` (mujeres) | `all_animations_max_motextr_xy/f_walk_neutral.max.fbx` | MIT |
| `quieto` (mujeres) | `all_animations_max_motextr_static/f_idle_breathe_01.max.fbx` | MIT |
| `caminar` (hombres) | `all_animations_max_motextr_xy/m_walk_neutral.max.fbx` | MIT |
| `quieto` (hombres) | `all_animations_max_motextr_static/m_idle_breathe_01.max.fbx` | MIT |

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
