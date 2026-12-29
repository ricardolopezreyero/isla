<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 16 · Metodología de realismo y herramientas

Cómo se lleva la isla a «el pasto es real», qué herramientas ajenas se revisaron y cuáles construimos aquí.

## 1. Las cinco herramientas propuestas (revisadas el 28-dic-2026)

| Herramienta | Qué es | Licencia | Veredicto |
|---|---|---|---|
| [three.js](https://github.com/mrdoob/three.js) | Motor 3D del navegador | MIT | **Es la base.** Usamos r188 con WebGL2. WebGPU no se adoptó todavía: obliga a reescribir los sombreadores propios y a mantener dos versiones para los celulares que no lo tienen. |
| [Blender MCP](https://github.com/ahujasid/blender-mcp) | Mueve un Blender abierto desde el chat | GPL-3 desde la 2.4 | **Sirvió como método, no como pieza.** Necesita Blender con ventana y trae telemetría. Nuestra fábrica ya usa Blender como biblioteca, sin ventana y repetible. De ahí salió la idea de vestir con escaneos de Poly Haven. |
| [Spark](https://github.com/sparkjsdev/spark) | Escenas fotográficas de puntos (*splats*) dentro de three.js | MIT | **La mejor opción si un día se captura un lugar real.** Un *splat* no se modifica por partes, no cambia de hora ni de luz, y hay que tener la captura. No entra en esta versión. |
| [GaussianSplats3D](https://github.com/mkkellogg/GaussianSplats3D) | Lo mismo, más antiguo | MIT | Descartada: Spark hace lo mismo y se mantiene más activo. |
| [Unreal MCP](https://github.com/chongdashu/unreal-mcp) | Mueve Unreal desde el chat | Sin licencia | Descartada: no usamos Unreal, y sin licencia no se puede reutilizar su código. |

## 2. El método, en cinco pasos

1. **Lo que se toca sale de un escaneo.** Suelo, pasto, roca, arena, maderas, telas, hojas y cortezas vienen de fotogrametría CC0.
2. **El color se mide, no se adivina.** Cada escaneo se normaliza a un promedio neutro y la receta le pone el color real del material.
3. **Un escaneo sirve para muchos.** Un atlas de hojas alimenta la selva, los árboles de las casas, las jardineras y las plantas de interior.
4. **La luz obedece al lugar.** Bajo techo se apaga el cielo, la luz rebotada es neutra y el sol sólo entra por donde hay un claro.
5. **Se revisa a pie, a la altura de los ojos, y a varias horas.** Cada defecto que se ve en la foto se corrige donde nace, sin tocar lo demás.

## 3. Las herramientas que construimos

| Herramienta | Para qué | Dónde |
|---|---|---|
| Biblioteca de escaneos | Busca y baja materiales, modelos y cielos CC0 | `herramientas/materiales/escaneados.py` |
| Preparador de materiales | Los vuelve neutros, sin costuras y ligeros | `herramientas/materiales/prepara.py` |
| Herbario | Hornea ramas, frondas, hojas y flores escaneadas en un atlas con transparencia, relieve y luz que atraviesa | `herramientas/materiales/flora.py` |
| Fábrica de edificios | Un `def` por edificio; regenera sólo el que se pide | `herramientas/estudio/fabrica.py` |
| Fábrica de objetos | 825 tipos y sus arreglos ([guía](../herramientas/objetos/LEEME.md)) | `herramientas/objetos/` |
| Revelado | Oclusión, halo, exposición automática, curva de película y grano | `web/mundo/js/luz/revelado.js` |
| Horno de luz | Calcula una vez, con todos sus rebotes, la luz de cada interior | `herramientas/estudio/luz.py` |
| Techos | Dónde hay sombra de techo y reflejo del cielo | `web/mundo/js/luz/techos.js` |
| Bitácora | Guarda cada captura del avance | `herramientas/bitacora.py` |

## 4. Las seis casas del árbol

Cada una es para seis personas y tiene la vista libre desde arriba. Se llega con `?lugar=casa1` … `casa6`.

| Casa | Dónde | Altura | Cómo se sube | Qué la hace única |
|---|---|---|---|---|
| Casa de la Ceiba | Acantilado del noreste | 9.0 m | Caracol alrededor del tronco | El amanecer sobre mar abierto, con telescopio en la proa |
| Las Gemelas | Península norte | 9.4 m | Por un árbol; se cruza al otro por un puente de cuerda | Una rama viva atraviesa el piso; cama de día en la proa |
| Nido del Poniente | Acantilado del noroeste | 9.0 m | Torre de escaleras en zigzag | Tina de madera asomada al acantilado, frente a la puesta de sol |
| Balcón del Volcán | Ladera sur | 10.5 m | Caracol alrededor del tronco | La más alta: selva, techos y playa a los pies |
| Atalaya del Cráter | Bosque alto del poniente | 9.0 m | Pasarela a nivel desde la ladera | La más callada; la niebla pasa por dentro |
| Vigía de la Marina | Selva del sureste | 7.6 m | Pasarela por atrás | La marina encendiéndose al anochecer |

## 5. Lo que todavía no es real

- El rebote de luz sólo se calcula en interiores (`herramientas/estudio/luz.py`); afuera es una aproximación.
- La selva vista desde el aire deja ver huecos entre copas.
- La gente viene de una base profesional de calidad media: bien a dos metros, lejos de una foto a cincuenta centímetros.
- La fluidez está medida en una computadora con tarjeta gráfica; en celular sólo se ha emulado.
