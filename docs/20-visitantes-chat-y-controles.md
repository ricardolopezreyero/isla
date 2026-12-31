<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 20 · Visitantes, chat privado y controles

Quien entra a la isla ve a las demás personas que andan ahí en ese momento, puede platicar con ellas en privado y puede jugar con un control.

## 1. Verse

- Cada quien sale con el avatar que eligió y su nombre arriba. Se le ve caminar, nadar, volar y sentarse donde lo hace de verdad.
- Se ven a menos de **100 m**. Para pedir plática hay que estar a menos de **15 m**.
- Nadie manda su posición todo el tiempo: sólo cuando cambia de rumbo o de paso. Entre aviso y aviso, `capa_visitantes.js` adivina.
- El cuerpo lo presta la capa de gente (`gente.visita`): son los mismos cuerpos de los habitantes.

## 2. Platicar

1. Te acercas y tocas **«Platicar con Beto»**. A él le sale la pregunta; si acepta, empieza. A quien ya conoces no se le vuelve a preguntar.
2. Una tercera persona pide **unirse a la plática**; con que uno de los que están diga que sí, entra. Caben hasta **50**.
3. **Quien llega sólo ve lo que se diga desde que llegó.** Mientras esté, a los demás tampoco se les ve lo anterior en pantalla.
4. Cuando se va, los otros siguen donde iban y ella no se entera de lo que sigue.
5. Lo platicado se guarda. Al volver a encontrarse, cada grupo continúa su propia plática.

Cada mensaje lleva la cara del avatar, el nombre y la hora, y además sale en una burbuja sobre la cabeza de quien lo dice, que mueve la boca.
Puede llevar texto, fotos o audio; **video no**. El chat vive minimizado abajo a la izquierda, con la cuenta de lo que falta por leer.

- **Fotos:** se achican en el aparato antes de mandarse (a lo más 1600 px), y con eso se les quita el lugar, la fecha y el modelo del teléfono. Con un toque se abren en grande; con el botón de cuadritos, toda la galería.
- **Audio:** se mantiene o se toca el micrófono, se habla, y se mandan la voz y su texto. En Ajustes se escoge si los audios que llegan suenan solos.
- **Borrar:** sólo el autor. Se borra de verdad (texto, fotos y audio) en todos los aparatos y queda en su lugar «Comentario borrado por su autor a las …».
- **Bloquear:** ninguno de los dos vuelve a escribirle al otro ni entra a la plática donde el otro está.
- **Si alguien entra mientras escribes,** lo que llevas escrito no se le va: una franja dice quién lo va a leer y tú decides.

## 3. Cómo se guarda en secreto

Una **sala** es un grupo exacto de personas: {Ana, Beto} es una y {Ana, Beto, Caro} es otra, cada una con su llave. Por eso quien llega no puede leer lo anterior: no está en esa sala.

| Qué | Dónde está | Quién lo puede leer |
|---|---|---|
| Mensajes, fotos y audios | En el servidor, cerrados (AES-256-GCM) | Sólo las personas de esa sala |
| La llave de cada sala | En el servidor, en un sobre para cada aparato (ECDH P-256) | Sólo ese aparato |
| La llave privada del aparato | En el navegador; una copia sellada en el servidor | Sólo su dueño, con su **código de recuperación** |
| Quién le escribió a quién, a qué hora y cuánto pesa | En el servidor, a la vista | El servidor |

**Para no perder nada**
- El **código de recuperación** (Ajustes) abre todo en otro aparato. Quien entra con su cuenta de la casa lo usa en cualquier equipo. **Un invitado sin cuenta no puede llevarse sus pláticas a otro aparato:** para eso hay que iniciar sesión.
- Si se perdió el código, alguien de esa misma plática puede devolver las llaves («pide sus mensajes»).
- Si alguien pierde el aparato **y** el código, y nadie se las devuelve, sus mensajes no se pueden abrir: tampoco nosotros podemos.

**Lo que este candado no promete**
- La página la entrega nuestro servidor: protege de quien robe o lea la base de datos, no de quien cambie a propósito la página.
- Cloudflare guarda respaldos 30 días. Lo borrado puede seguir ahí ese tiempo, siempre cifrado.
- El dictado lo hace el navegador. En algunos, como Chrome, la voz pasa por el servicio de su fabricante para volverse texto.
- Quien recibe una foto puede tomarle captura.

## 4. Topes y costo

Todos están en `TOPES`, en `src/plaza.js`: 50 por plática, 400 conexiones a la vez, 60 por red de casa, 150 fotos o audios por persona al día (de 700 KB a lo más), 150 MB por persona y 4 GB en total.
Cabe en lo gratuito de Cloudflare hasta unas 1,000 visitas al día; de ahí en adelante, el plan de 5 USD al mes. Es un cálculo, no una medición con esa cantidad de gente.
Para cerrar la plaza sin tocar código: `PLAZA_ABIERTA` en `"0"` (`wrangler.jsonc`); la isla sigue igual, sin visitantes ni chat.

## 5. Controles

Se conecta el control, se aprieta cualquier botón y listo. Los letreros de la pantalla cambian a los botones de ese control, y todos los menús se manejan con la cruceta.

| | PlayStation | Xbox | Nintendo |
|---|---|---|---|
| Caminar · mirar | palanca izquierda · derecha | igual | igual |
| Usar, saltar | ✕ | A | A |
| Regresar | ○ | B | B |
| Mantener para hablar | □ | X | Y |
| Chat | △ | Y | X |
| Vista · correr | L1 · R1 | LB · RB | L · R |
| Bajar · subir | L2 · R2 | LT · RT | ZL · ZR |
| Mapa · Ajustes | Create · Options | Vista · Menú | − · + |

- **Wii:** el control remoto con Nunchuk se conecta desde Ajustes, sólo con Chrome o Edge en computadora (`nucleo/wii.js`, WebHID).
- **Uno que el navegador no conoce** se enseña una vez en Ajustes (17 pasos) y se queda guardado en ese aparato.
- **Todo esto está probado con controles simulados, no con uno en la mano.** El de Wii es el que más conviene probar de verdad.

## 6. Cambiar cosas

| Quiero… | Toco… | Corro |
|---|---|---|
| Distancias, cuántos caben, límites | `TOPES` en `src/plaza.js` | `plaza.mjs` y `plaza_ataques.mjs` |
| Qué nombres de usuario se aceptan | `src/nombre.js` | `plaza_ataques.mjs trato` |
| Qué se ve de cada plática y cuándo | `web/mundo/js/social/platica.js` | `plaza.mjs` |
| El candado | `web/mundo/js/social/cifrado.js` | `plaza.mjs` y `plaza_ataques.mjs llaves` |
| La ventana del chat | `web/mundo/js/social/chat.js` y el bloque del chat en `mundo.css` | `visitantes.mjs <carpeta>` |
| Tamaño de las fotos, grabación | `web/mundo/js/social/medios.js` | `visitantes.mjs` |
| Cómo se ven y se mueven los demás | `web/mundo/js/social/capa_visitantes.js` | `juntos.mjs <carpeta> 46 media` |
| Qué hace cada botón del control | `ACCIONES` en `web/mundo/js/nucleo/control.js` | `control.mjs` |
| La hoja de Ajustes | `web/mundo/js/interfaz/ajustes_hoja.js` | `control.mjs` y `visitantes.mjs` |

**Si cambia lo que guarda `src/plaza.js` después de publicado,** los objetos ya tienen datos: se agrega la columna o tabla nueva sin borrar la anterior.

<!-- RLR · Ricardo López Reyero -->
