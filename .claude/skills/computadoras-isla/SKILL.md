---
name: computadoras-isla
description: Crea y maneja computadoras de trabajo en AWS para la Isla La Encantada, ya instaladas y con el proyecto adentro. Úsala cuando Ricardo pida prender, agregar, pedir, apagar o borrar computadoras o máquinas de AWS, repartir trabajo pesado entre varias (modelar objetos, fotos, pruebas), o saber cuáles están prendidas y cuánto cuestan.
---

# Computadoras de la isla

Todo vive en `herramientas/maquinas/`: lee `LEEME.md` (órdenes, costos y tropiezos ya resueltos) y usa `nube.py`. No escribas órdenes de AWS a mano: si falta una, agrégala ahí.

## Pasos

1. **Costo primero.** Di cuántas serán y cuánto suman por hora y por día. Si Ricardo ya las pidió, basta con decirlo; no lo hagas esperar.
2. **Pega `nube.py`** en `run_script` (conector SuperLeads_AWS) con la orden al final; para una orden suelta basta el encabezado, `maquinas`, `_ids`, `manda` y esa función. Si el conector pide sesión, dile a Ricardo que lo conecte.
3. `prende(n, rama=…)`. Con copia guardada nacen listas; espera a que `preparadas()` responda. Sin copia: `prepara(…)` hasta ver **LISTO**, y después `guarda_imagen(…)`.
4. **Comprueba de punta a punta** antes de repartir trabajo: una pieza en la fábrica, un retrato con `retrato.cjs` y un `isla-saca` que de verdad se pueda bajar.
5. **Un agente por computadora**, cada uno en su propia copia de trabajo (`isolation: "worktree"`). En su encargo pon: su máquina, la base de la que parte, qué archivos son suyos, qué no puede tocar, cómo se mide y qué entrega. Él hace los commits en su copia; las computadoras no suben nada.
6. **Junta todas las órdenes en una sola llamada** cuando se pueda: cada llamada puede pedirle permiso a Ricardo.
7. **Al terminar**: saca lo bueno, `apaga()` o `borra(…)`, y di cuánto costó.

## Límites

- Sólo se toca lo que lleva la etiqueta `proyecto=isla`. En la cuenta hay cosas de otros proyectos.
- Nada de llaves, contraseñas ni datos de personas en las computadoras, en el almacén ni en la copia guardada.
- `borra` es definitivo: sólo por nombre, y con los resultados ya afuera.
- El repositorio es público: no escribas números de cuenta ni identificadores de máquinas en ningún archivo.
