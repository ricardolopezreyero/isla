# Computadoras de trabajo (RLR · Isla La Encantada)

Para trabajos pesados —modelar cientos de piezas, tomar fotos, correr pruebas— la isla usa computadoras rentadas en AWS.
Aquí está todo lo necesario para tener una lista en minutos.

| Archivo | Para qué |
|---|---|
| `prepara.sh` | Instala todo en una computadora vacía: Node, navegador, Python con Blender, la copia del proyecto y las órdenes `isla-*`. Se puede repetir sin daño. |
| `nube.py` | Crear, preparar, mandar trabajo, ver avance, apagar, borrar y guardar una copia lista. |

## Lo de siempre

| Quiero… | Orden |
|---|---|
| Ver qué hay | `estado()` |
| Dos computadoras más | `prende(2)` → nacen listas en ~2 min si hay copia guardada (`imagen()`) |
| …si nacieron vacías | `prepara(["isla-5", "isla-6"])` y luego `preparadas()` hasta que diga **LISTO** |
| Mandar algo largo | `corre("isla-5", "fotos", "node herramientas/pruebas/fotos.cjs …")` y luego `mira("isla-5", "fotos")` |
| Mandar algo corto | `manda("isla-5", "isla-al-dia main")` |
| Meter archivos | subir un `.tgz` al almacén y `manda("isla-5", "isla-trae entrada/x.tgz")` |
| Sacar resultados | `manda("isla-5", "isla-saca salida/x.tgz web/mundo/modelos/objetos")` y bajarlo |
| Guardar una copia nueva | `guarda_imagen("isla-5")` después de instalarle algo que las siguientes también deban traer |
| Terminar | `apaga()` (queda el disco) o `borra(["isla-5"])` (definitivo) |

El conector corta a los 60 segundos: nada largo se espera ahí. Se deja corriendo con `corre` y se pregunta con `mira`.
Para no pegar `nube.py` cada vez, se deja en el almacén y se trae así:

```python
import boto3; A = boto3.client("sts").get_caller_identity()["Account"]
exec(boto3.client("s3", region_name="us-east-1").get_object(Bucket=f"isla-trabajo-{A}", Key="entrada/nube.py")["Body"].read().decode())
result = estado(); result
```

## Cuánto cuesta (diciembre de 2026)

| Qué | Costo |
|---|---|
| Cada computadora prendida (16 núcleos, 64 GB) | ~0.87 USD la hora · ~21 USD al día |
| Apagada, sólo su disco | ~8 USD al mes |
| La copia guardada | ~0.50 USD al mes |

Se apagan solas tras 2 horas sin trabajo. **Antes de prender, decirle a Ricardo cuántas y cuánto suman.**

## Cómo quedan protegidas

Sin ninguna puerta abierta a internet: se les habla sólo por la cuenta de AWS. Disco cifrado, almacén privado que se vacía cada 14 días.
No guardan llaves ni contraseñas, y no pueden subir nada a GitHub: los cambios regresan por el almacén y se suben desde la sesión de trabajo.
`nube.py` sólo toca lo que lleva la etiqueta `proyecto=isla`; en la cuenta hay cosas de otros proyectos.

## Tropiezos ya resueltos (para no repetirlos)

- **`meshoptimizer` no se instala**: se compila ahí mismo y necesita `build-essential`. Ya va en `prepara.sh`.
- **Los letreros salen distintos** que en las demás computadoras: faltaban las letras Inter y Liberation. Ya van.
- **Una carpeta `isla` vacía impide clonar**: no crear nada en `~/isla` antes de que termine `prepara.sh`. Ahora revisa `isla/.git`.
- **`page.screenshot` se queda esperando** (no hay tarjeta gráfica): las fotos se toman con `fotos.cjs` y `retrato.cjs`, que leen el lienzo.
- **Una foto de la isla completa en `alta` tarda ~4 min**, casi todo en nubes, mar y selva. Para una pieza, `retrato.cjs` (11 s por 18 piezas).
  Para un cuarto, `media` con `EXTRA='solo=terreno,edificios,luces,objetos,usos'` (menos de 2 min), y varias a la vez: hay 16 núcleos.
- **Las comillas se pierden** al mandar órdenes por Systems Manager: usar `corre`, que las manda en base64.
- **Lo que se mide aquí no es la velocidad de un celular** ni de una computadora con gráfica: esas medidas se toman en la Mac o en un teléfono.
