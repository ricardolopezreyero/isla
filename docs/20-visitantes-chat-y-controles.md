<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 20 · Visitantes, avatares, chat privado, compartir y controles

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

- **Emojis:** la carita, o escribir `:risa` y Tab. También hay **animados** (hechos aquí) y **GIF**: se escoge un archivo, se pega, o se hace uno de tres segundos de lo que se está viendo.
- **Reaccionar, responder y copiar:** pasando el cursor sobre el mensaje, o dejando el dedo encima.
- **Teclear:** Enter manda, Mayúsculas + Enter baja de renglón, flecha arriba responde el último. Lo que se quedó a medias espera ahí (hasta cerrar la pestaña). Hay buscador dentro de cada plática y en la lista.
- **Fotos:** se achican en el aparato antes de mandarse (a lo más 1600 px), y con eso se les quita el lugar, la fecha y el modelo del teléfono. Con un toque se abren en grande; con el botón de cuadritos, toda la galería.
- **Audio:** se mantiene o se toca el micrófono, se habla, y se mandan la voz y su texto. En Ajustes se escoge si los audios que llegan suenan solos.
- **Borrar:** sólo el autor. Se borra de verdad (texto, fotos y audio) en todos los aparatos y queda en su lugar «Comentario borrado por su autor a las …».
- **Bloquear:** ninguno de los dos vuelve a escribirle al otro ni entra a la plática donde el otro está.
- **Si alguien entra mientras escribes,** lo que llevas escrito no se le va: una franja dice quién lo va a leer y tú decides.

### Con los habitantes y el personal

Todo lo que se platica con cualquiera de los 1,450 también se guarda, cerrado igual, en la historia entre ese avatar y esa persona. Al volver con ella aparece lo anterior con sus fechas, y ella se acuerda de lo último. Sale en la misma lista de pláticas, con un botón para ir a buscarla.
Lo guardado va cerrado; lo que se le escribe a un habitante cuando contesta el cerebro de verdad ([docs/14](14-habitantes-y-charla.md)) sí pasa abierto por el servidor, porque hay que leerlo para contestar.

### Varios avatares

- Cada persona puede tener hasta **12**. Cada uno tiene su nombre, su apariencia, su invitación y **sus propias pláticas**: lo que hizo uno no lo ve ni lo recuerda nadie con el otro.
- Se estrenan y se cambian en **Ajustes → Tus avatares**, o en la portada antes de entrar. «Cambiar cómo me veo» conserva las pláticas; «Estrenar otro» empieza de cero.
- Los demás nunca se enteran de que dos avatares son de la misma persona. El servidor sí lo sabe: por eso un bloqueo vale para todos los avatares.
- Lo platicado como invitado se puede sumar a la cuenta al iniciar sesión.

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
**Todos en el mismo lugar es otra cosa:** medido con `multitud.mjs`, hasta 150 personas juntas va fluido y con 200 se atrasa. Para miles, el plan está en [docs/21](21-modo-funcion.md).
Para cerrar la plaza sin tocar código: `PLAZA_ABIERTA` en `"0"` (`wrangler.jsonc`); la isla sigue igual, sin visitantes ni chat.

## 5. Compartir

Dos botones siempre arriba a la derecha (`interfaz/comparte.js`):

Los dos botones van sólo con su dibujo: el código sale desde la segunda visita y la foto desde la tercera. Todo el menú crece así, conforme la persona regresa; la tabla es `nucleo/visitas.js`.
- **Código QR (K):** la invitación de ese avatar, `isla.capitaltorreon.com/?de=CÓDIGO`. Se escanea, se copia, se comparte o se guarda como imagen. Cuando alguien nuevo entra con ella, se avisa y se cuenta una sola vez.
- **Descargar (G):** la pantalla tal cual está, con el chat si está abierto, a más puntos que la pantalla, y con el QR de esa persona como marca de agua en el lugar donde menos tape. Después se puede pedir sin botones, copiar, compartir o mandar al chat. El código de recuperación nunca sale en la foto.

| Aparato | Qué pasa al tocar Descargar |
|---|---|
| Computadora y Android | Se guarda sola en las descargas |
| iPhone y iPad | Sale la hoja del teléfono, con «Guardar imagen» |
| El navegador de adentro de otra app | La foto queda en pantalla: se deja el dedo encima y se guarda |

La foto no usa trucos de un solo navegador: `social/pintor.js` pregunta dónde quedó cada pieza y la vuelve a dibujar. **Si se inventa un adorno nuevo en `mundo.css`** (una máscara, un filtro), hay que ver que también salga en la foto: `comparte.mjs <carpeta>` deja juntas la pantalla y la foto.

## 6. Controles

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

## 7. Privacidad, términos y borrarse

- **Dos páginas:** [aviso de privacidad](../web/privacidad/index.html) y [términos y reglas](../web/terminos/index.html). Se enlazan en la portada y en Ajustes → Tu privacidad.
- **La puerta pide aceptar una vez:** «Tengo 18 años o más y acepto…», sin palomear de antemano. Quien va directo a `/mundo/` sin haber aceptado, pasa primero por la portada. La plaza guarda qué versión aceptó cada quien y cuándo (tabla `aceptos`).
- **Borrar todo lo mío** (Ajustes → Tu privacidad): se van sus avatares, llaves, contactos, fotos, audios y lo que escribió. A los demás les queda «borrado»; lo que ellos dijeron se queda. Si alguien lo tenía bloqueado, se guarda sólo la clave de su cuenta para que el bloqueo siga (tabla `vetos`). En los respaldos de Cloudflare dura hasta 30 días más.
- **Si alguien lo pide por correo:** primero, que use ese botón. Si no puede entrar, hay que comprobar que la cuenta es suya y contestarle en 20 días hábiles a más tardar.

- **Quien llega de TikTok** (anuncios, desde enero de 2027): dentro de TikTok, Instagram y parecidos, Google no deja iniciar sesión, así que la puerta lo deja entrar como invitado y cuando ya tiene algo que perder (su primera plática, ropa o una villa) le ofrece «Guarda tu avatar y tu lugar» (`interfaz/guarda_lugar.js`): abre la isla en su navegador con su avatar, su ropa y el punto donde está. En un navegador normal, ahí mismo le ofrece entrar con su cuenta. En celular, escoger cabe en una pantalla: avatar en grande, tira de avatares y, siempre a la vista, la casilla con «Entrar». Lo de avisarle a TikTok va en esa casilla (sólo para quien llega de ahí), en los términos y en el aviso; antes de aceptar y entrar no se baja nada de ellos, y se puede decir «No avisarle» ahí mismo o en Ajustes. Quién sale primero en la tira: `nucleo/primeros.js`. Ya adentro no hay pantalla de texto: dos dedos dibujados (`interfaz/primeros_pasos.js`). El píxel vive **sólo en la portada**, nunca en `/mundo/`, y no se le manda nombre, correo ni avatar. Todo está en `nucleo/llegada.js` y lo vigila `pruebas/de_tiktok.mjs`. Los avisos: `CustomizeProduct` (escogió avatar), `CompleteRegistration` (aceptó los términos y entró, con o sin cuenta: es lo que buscan los anuncios) y `StartTrial` (además, entró como invitado). Con cuenta = los primeros menos los segundos.

**El aviso promete cosas; el código las tiene que cumplir.** Antes de hacer cualquiera de esto, se cambia el aviso, su fecha y `ACUERDO` en `web/mundo/js/nucleo/acuerdo.js` (así se le vuelve a preguntar a todos):
- poner la llave de Anthropic (`ANTHROPIC_API_KEY`): lo que la gente les escriba a los habitantes pasaría por una empresa de inteligencia artificial;
- agregar otro medidor de visitas (hoy: Google Tag Manager y Google Analytics de CapitalTorreon, desde el 31 de diciembre de 2026), anuncios, bitácoras (`observability`), otro proveedor o un dato nuevo;
- usar los datos para algo más que hacer funcionar la isla.

Lo redactó Claude con lo que hace el sistema y se cotejó con el [texto oficial de la ley](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf) (última reforma del 14 de noviembre de 2025; artículos 7, 15, 16, 19, 24, 28, 31 a 36 y 40). Las letras se sirven desde `web/letras/`: no volver a enlazar fonts.googleapis.com. La medición la pone Cloudflare en todas las páginas del dominio (Google tag gateway, contenedor GTM-TW3DSCTN): no hay que agregar nada en una página nueva, y `no-transform` en `web/_headers` la apagaría. **falta que lo revise un abogado**.

## 8. Cambiar cosas

| Quiero… | Toco… | Corro |
|---|---|---|
| Distancias, cuántos caben, límites | `TOPES` en `src/plaza.js` | `plaza.mjs` y `plaza_ataques.mjs` |
| Qué nombres de usuario se aceptan | `src/nombre.js` | `plaza_ataques.mjs trato` |
| Qué se ve de cada plática y cuándo | `web/mundo/js/social/platica.js` | `plaza.mjs` |
| El candado | `web/mundo/js/social/cifrado.js` | `plaza.mjs` y `plaza_ataques.mjs llaves` |
| La ventana del chat | `web/mundo/js/social/chat.js` y el bloque del chat en `mundo.css` | `visitantes.mjs <carpeta>` |
| Emojis, animados y GIF | `social/paletas.js`, `social/animados.js`, `social/gif.js`; la lista de emojis sale de `herramientas/emojis.py` | `comodo.mjs` y `gif.mjs` |
| La caja donde se escribe | `web/mundo/js/social/caja.js` | `comodo.mjs <carpeta>` |
| Los avatares de cada quien | `avatares` en `social/capa_visitantes.js`; en el servidor, `perfiles` de `src/plaza.js` | `avatares.mjs` y `misavatares.mjs <carpeta>` |
| Lo guardado con habitantes | `anota` e `historia` en `web/mundo/js/gente/capa_charla.js` | `misavatares.mjs <carpeta>` |
| El QR, la liga y la foto | `interfaz/comparte.js`, `social/qr.js`, `social/pintor.js` | `comparte.mjs <carpeta>` |
| Tamaño de las fotos, grabación | `web/mundo/js/social/medios.js` | `visitantes.mjs` |
| Cómo se ven y se mueven los demás | `web/mundo/js/social/capa_visitantes.js` | `juntos.mjs <carpeta> 46 media` |
| Qué hace cada botón del control | `ACCIONES` en `web/mundo/js/nucleo/control.js` | `control.mjs` |
| La hoja de Ajustes | `web/mundo/js/interfaz/ajustes_hoja.js` | `control.mjs` y `visitantes.mjs` |
| El aviso, los términos o qué se acepta | `web/privacidad/`, `web/terminos/` y la fecha en `nucleo/acuerdo.js` | `privacidad.mjs` y `puerta.mjs <carpeta>` |
| Qué se borra cuando alguien se va | `olvida` en `src/plaza.js`; en el navegador, `adios` en `social/capa_visitantes.js` | `privacidad.mjs` y `puerta.mjs` |

**Si cambia lo que guarda `src/plaza.js` después de publicado,** los objetos ya tienen datos: se agrega la columna o tabla nueva sin borrar la anterior.

<!-- RLR · Ricardo López Reyero -->
