<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 14 · Los habitantes y cómo se platica con ellos

En la isla viven, trabajan y vacacionan **1,450 personas**: 870 visitantes y 580 del equipo. Cada una tiene nombre, oficio, historia, carácter, ánimo de hoy, gustos, forma de hablar y avatar. Si el visitante se acerca, puede platicar con cualquiera **por escrito o de viva voz**; la plática sale en un chat dentro del mundo.

- Verlos a todos: **`/habitantes`** (búsqueda por nombre, oficio, ciudad o gusto; filtros por ánimo y carácter). «Ir a platicar» abre el mundo junto a esa persona (`/mundo/?habla=<id>`).
- En el mundo: al acercarse aparece su nombre y **«Hablar con …»** (tecla E, clic o toque). `Enter` o `T` regresan al cuadro de texto; `Esc` termina.

## 1. El censo (`web/mundo/datos/personas.json`)

Lo genera `python3 herramientas/estudio/personas.py` (determinista: misma semilla, mismas personas). **870 visitantes** y **580 del equipo de la isla**, un servicio de gran hotel: 3 personas fijas por villa (mayordomo o mayordoma, camarista y chef o jardinero: 240), pisos del hotel 73, comedor 55, recepción 46 (incluye a quienes reciben en la llegada), jardines 29, playa 28, cocina 26, bar 21, spa 19, náutico 18, seguridad 12, mantenimiento 8 y salud 5. El equipo viste uniforme de «Isla La Encantada»: ellas vestido, ellos camisa y pantalón. Los cuerpos disponibles se leen de `modelos/gente/gente.json`, así que al agregar cuerpos basta volver a correr el script.

| Campo | Qué es |
|---|---|
| `id`, `nombre`, `apellidos`, `sexo`, `edad`, `origen`, `ciudad`, `pais` | Quién es. No hay dos nombres completos iguales. |
| `rol` | `visitante` o `equipo` (el equipo trae además `zona`, `anios` en la isla y `dato`: algo útil que suele decirle al visitante). |
| `oficio`, `trabajo`, `anecdota`, `viaje`, `sueno`, `compania` | Su historia, contada por otro (para el directorio y para el modelo de lenguaje). `viaje1`, `sueno1`, `animo1`: lo mismo dicho por él o ella. |
| `caracter` + `alegria`, `entusiasmo`, `sociable`, `humor`, `formal` (0–1) | Doce caracteres (entusiasta, alegre, sereno, curioso, bromista, soñador, reservado, formal, nostálgico, cansado, gruñón de buen corazón, apasionado). |
| `animo` | Cómo anda **hoy** y por qué: hay quien está radiante y quien perdió una maleta. |
| `gustos`, `antojo` (un platillo de la carta), `bebida`, `rincon` | De qué habla y qué pide. |
| `habla`, `muletillas`, `voz {tono, ritmo}` | Cómo suena. |
| `avatar {modelo, camisa, abajo, talla}` | Su cuerpo: uno de los cuerpos base de `gente.json` con su ropa y su estatura (el equipo lleva además `uniforme`, `vivo` y, si atiende una villa, `villa`). No hay dos visitantes con el mismo cuerpo y la misma ropa. |

En el mundo andan a la vez unas **190 personas** (140 o 70 en calidad media o baja); quiénes de los visitantes salen cambia con el día y la hora. **El equipo no cuenta contra ese tope**: `capa_gente.js` reparte unos 460 puestos fijos (la puerta de cada villa, pasillos de las alas, lobby, restaurante, alberca, club de playa, spa, marina, jardines, miradores…) y cada puesto lo ocupa alguien del área que le toca. Los cuerpos se crean sólo cuando el visitante se acerca (hasta 3 por cuadro), así que 600 personas colocadas no pesan mientras no se ven.

**Llegada.** Quien entra por primera vez aparece en `LUGARES[0]` (`llegada`: la terraza de la alberca viendo al poniente) y a tres pasos lo espera un anfitrión o anfitriona de llegada que lo saluda por su nombre. El nombre de pila y el cuerpo elegido vienen de la portada (`web/index.html`: sesión de la casa → avatar → entrar) y viven sólo en el navegador (`isla-charla.v`, `isla-yo`). `/mundo/` manda a la portada a quien aún no eligió avatar.

> Hoy los avatares se arman con los cuerpos base + ropa y talla distintas. Cuando el Generador de Avatares V2 esté aprobado, cada quien tendrá además su propio rostro: basta cambiar `avatar` en el censo.

## 2. El algoritmo de naturalidad (`web/mundo/js/naturalidad.js`)

Es lógica pura, compartida por el navegador y el Worker. En cada turno: `lee()` entiende lo que dijo el visitante → `decide()` elige el **acto** (saludar, platicar, aceptar, invitar, la cuenta…) y actualiza la memoria de la plática → se redacta la respuesta.

1. **Espejo** · contesta del tamaño de lo que le dijeron: una o dos frases.
2. **Turno** · una idea por turno y a lo mucho una pregunta; nunca interroga.
3. **Eco** · retoma algo concreto de lo que dijo el visitante.
4. **Memoria** · recuerda el nombre y lo ya contado; en la siguiente visita lo reconoce («¡Ricardo! Qué gusto verte otra vez»).
5. **Carácter** · la energía, el humor y el ánimo de hoy tiñen cada respuesta.
6. **Iniciativa** · cada dos o tres turnos cuenta algo propio.
7. **Ritmo** · tarda lo que tardaría una persona en decirlo (menos de segundo y medio).
8. **Invitación** · si lo invitan a un lugar, **acepta**. Si nadie invita y ya hay confianza, **invita él**, una sola vez y sin insistir (antes los sociables, después los reservados).
9. **La cuenta** · si él invitó, ofrece pagar («Yo invité, yo pago»). Si el visitante dice que paga: **«Yo, 50%, si te parece.»** Si el visitante insiste: **«Te lo agradezco mucho.»** Estas dos frases salen siempre tal cual.
10. **Honestidad** · si le preguntan en serio si es una persona real, dice que es un habitante virtual de La Encantada.

Los sociables saludan al pasar y abren la plática; los reservados esperan a que los saluden. Quien camina se detiene y voltea; quien está sentado gira la cabeza.

«Ir juntos» sienta al visitante y a su acompañante en la misma mesa (restaurante o bar de la playa) o los lleva al mirador, la alberca, el spa, la marina o la playa. La cuenta es **simulada** (precios fijos por platillo + 15 % de servicio, en pesos); al cerrarse se emite el evento `isla:cuenta` con quién pagó y cuánto, que es donde después se conecta un cobro real.

## 3. Quién redacta las frases

| Vía | Cuándo | Costo |
|---|---|---|
| **Motor local** (el propio algoritmo) | Siempre disponible; contesta al instante, sin red. | Nada |
| **Modelo de lenguaje** (`POST /api/charla`, `src/charla.js`) | Cuando el Worker tiene el secreto `ANTHROPIC_API_KEY`. El acto lo sigue decidiendo el algoritmo; el modelo sólo lo dice con la voz de esa persona. Llega en flujo, palabra por palabra. | Por uso (ver abajo) |

Si el modelo no contesta (sin llave, tope alcanzado, falla), el mundo sigue con el motor local sin que se note.

**Encenderlo** (en la Mac, desde la raíz del repo; la llave se teclea ahí, nunca en un chat ni en el repo):

```bash
npx wrangler d1 migrations apply isla --remote     # crea la tabla de topes (una vez)
npx wrangler secret put ANTHROPIC_API_KEY          # pega la llave de la Consola de Claude (platform.claude.com)
```

**Modelo** (`MODELO_CHARLA` en `wrangler.jsonc`) — un turno son unos 1,200 tokens de entrada y 60 de salida:

| Modelo | Carácter | Costo aproximado |
|---|---|---|
| `claude-opus-5-6` (el que está puesto) | El más fino para matices y humor; tarda más en empezar a contestar. Requiere retención de datos de 30 días en la cuenta. | ≈ 1 centavo de dólar por turno (incluye lo que piensa antes de contestar) |
| `claude-haiku-5-5` | El más rápido; suficiente para frases de una línea. | ≈ 0.015 centavos de dólar por turno |

**Topes** (`CHARLA_TOPE_DIA`, `CHARLA_TOPE_VISITANTE`): 4,000 turnos al día en total y 250 por visitante; pasado el tope contesta el motor local. Sólo la página de la isla puede llamar al servicio. Lo que escribe el visitante se trata como dato: el guion sale del censo y el acto de una lista cerrada.

## 4. La voz

- **La del visitante:** el botón del micrófono dicta con el reconocimiento de voz del navegador (Chrome, Edge, Safari); lo que se dice se transcribe y se envía solo. Si el último mensaje fue hablado, al terminar la respuesta vuelve a escuchar: se puede platicar sin tocar nada.
- **La de ellos:** la síntesis de voz del navegador, con voz de hombre o mujer en español y el tono y ritmo de cada persona. El botón de la bocina la apaga.
- **Lo que sigue (con costo, sólo con tu visto bueno):** voces realistas de ElevenLabs por persona.

## 5. Cambiar cosas

| Quiero… | Toco… |
|---|---|
| Otros nombres, oficios, historias o proporciones | `herramientas/estudio/personas.py` y volver a generar |
| Cómo deciden o qué dicen sin modelo | `web/mundo/js/naturalidad.js` (`decide`, `local`) |
| El guion que recibe el modelo | `GUION_COMUN`, `guion()`, `apunte()` en el mismo archivo |
| El chat, el micrófono, la tarjeta de la cuenta | `web/mundo/js/capa_charla.js` y el bloque «Charla» de `web/mundo/mundo.css` |
| Quién sale al mundo y con qué cuerpo | `reparte()` en `web/mundo/js/capa_gente.js` |
| Modelo o topes | `wrangler.jsonc` |

Probar sin teclado, desde la consola: `mundo.capas.charla.abre(448)`, `.di('hola')`, `.vamos()`, `.cierra()`. `?cerebro=local` fuerza el motor local; `?gente=<número>` fija quiénes salen.
