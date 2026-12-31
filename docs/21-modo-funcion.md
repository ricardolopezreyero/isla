<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# 21 · Modo función: miles de personas el mismo día

Qué pasa si un día llegan 20,000 personas, y cómo se prepara la isla para un concierto. **Es un plan: todavía no está construido.** Los precios no van aquí.

## 1. Qué pasa hoy

- La página abre para todos: los archivos los reparte Cloudflare, sin límite ni costo por visita ([precios](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/)).
- Se ven y platican entre sí **400 a la vez** (`TOPES.conexiones` en `src/plaza.js`). Los demás caminan con los habitantes de siempre, sin ver a otros visitantes.
- Con la cuenta gratuita de Cloudflare hay además un tope de 100 mil peticiones al día. Para una función hace falta el plan de paga.

**Lo que se atora es la plaza**, porque es un solo objeto y le avisa a cada quien de cada paso de los demás. Con el doble de gente junta, el trabajo es cuatro veces mayor.

Medido el 31 de diciembre de 2026 con `herramientas/pruebas/multitud.mjs`, en una máquina de prueba (no en la nube), todos a menos de 100 m y con un aviso por segundo cada uno:

| Juntos | Un paso tarda en verse | El peor 5 % | |
|---:|---:|---:|---|
| 100 | 5 ms | 11 ms | fluido |
| 150 | 12 ms | 35 ms | fluido, cerca del límite |
| 200 | 870 ms | 2,560 ms | la gente brinca |
| 300 | 1,800 ms | 4,060 ms | atorado; entrar tardó 18 s |

El techo ahí fue de unos 20 mil avisos repartidos por segundo.

## 2. La idea: repartir, no agrandar

**20,000 personas = 200 salones de 100.** Cada salón es su propio objeto. Todos ven la misma función en el mismo segundo.

| Pieza | Qué hace | Dónde iría |
|---|---|---|
| **Ficha de la función** | Título, horario, lugar, cupo y zonas. Cambiarla cambia todo lo demás | `data/funciones.json` |
| **Taquilla** | Un boleto por persona, con cupo. La revisa el servidor, nunca la página | objeto nuevo, con su prueba de ataques |
| **Fila** | Lugar y tiempo de espera. Deja pasar al ritmo que ya se ensayó | el mismo objeto de la taquilla |
| **Salones** | Hasta 100 por salón. Quien llega con invitación entra al de su amigo | `src/plaza.js`, partido en dos: dónde anda cada quien (salón) y el chat |
| **Avisos en paquete** | Un paquete con todos, cinco veces por segundo, en vez de un aviso por persona | `mueve` en `src/plaza.js` |
| **Reloj común** | Todos oyen el mismo segundo; quien entra tarde cae donde va la canción | `web/mundo/js/nucleo/` |
| **Multitud de lejos** | El resto del público, dibujado de una sola vez, con el número real de asistentes | capa nueva, con `nucleo/lotes.js` |
| **Aplausos** | Cada salón suma los suyos y se juntan para todos | salones → función |

Cloudflare tiene una fila ya hecha (Waiting Room), pero pide [plan Business o Enterprise](https://developers.cloudflare.com/waiting-room/); por eso se propone una propia.

**La isla de siempre sigue abierta.** La función ocurre en su propia copia, con boleto. Si algo falla ahí, la isla no se cae.

## 3. El día de la función

1. Una hora antes abren las puertas. Mientras se espera, el aparato va guardando el escenario y la música.
2. 20,000 personas en 30 minutos son 11 por segundo.
3. El escenario flota frente al Club de Playa.
4. En cuanto empieza, baja solo el detalle de lo que queda a espaldas del público.
5. Si cae un salón, sus 100 pasan a otro sin volver a formarse.
6. Al terminar hay repetición, y cada quien puede volver a la isla de siempre donde estaba.

## 4. Lo que costaría la tecnología

Calculado con las listas de precios de diciembre de 2026, para 20,000 personas. No es una factura.

| Qué | Cuenta | Dólares |
|---|---|---:|
| Salones, 3 horas | 200 salones × 3 h, y 216 millones de avisos que [se cobran a 20 por 1](https://developers.cloudflare.com/durable-objects/platform/pricing/) | ≈ 20, con la mensualidad de 5 |
| Archivos de la isla | Sin cobro por bajada | 0 |
| Artista como avatar, con su música guardada | Archivos de la isla | 0 |
| Artista en video en vivo, 2 horas | 2.4 millones de minutos a [1 dólar el millar](https://developers.cloudflare.com/stream/pricing/) | ≈ 2,400 |

El artista como avatar cuesta menos y se ve mejor en 3D. Aun así, **nada de gente real sin su permiso por escrito**.

## 5. Los ensayos mandan

**No se venden más boletos de los que ya se ensayaron.**

| Ensayo | Quién | Se pasa si… |
|---|---|---|
| 100 | Un salón, en la nube | un paso se ve en menos de 0.2 s |
| 1,000 | 10 salones de robots | nadie se queda afuera y todos van en el mismo segundo |
| 300 reales | Primera función, gratis, con invitados | 9 de cada 10 se quedan hasta el final |
| 5,000 | Robots, y luego una función con boleto | entran todos en 30 minutos |
| 20,000 | Robots un día antes, y la función | — |

Los ensayos con robots se hacen contra una copia aparte, nunca contra la isla en vivo.

## 6. Antes del primer boleto

- Permiso de la música y contrato con el artista.
- Términos de compra, devoluciones y factura, revisados por un abogado. Cambian el aviso de privacidad y `ACUERDO` ([docs/20](20-visitantes-chat-y-controles.md), sección 7).
- Una persona pendiente todo el tiempo que dure, con un botón para detener la entrada.
- Probarlo en celulares de verdad: uno emulado no dice cuánto aguanta.

<!-- RLR · Ricardo López Reyero · rev 181218 -->
