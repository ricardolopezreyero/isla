#!/bin/sh
# RLR · Isla La Encantada — Ricardo López Reyero
# Todas las comprobaciones de una vez, una tras otra. Termina en error si alguna falla.
#   ISLA_GPU=1 sh herramientas/pruebas/todo.sh
cd "$(dirname "$0")/../.." || exit 1
mal=0
corre() { echo; echo "── $1"; shift; "$@" || { echo "✗ FALLÓ"; mal=$((mal + 1)); }; }
corre "El plano no tiene choques" python3 herramientas/mundo.py revisa
corre "Las puertas traen todos sus herrajes" node herramientas/pruebas/puertas.cjs
corre "Cortinas, persianas y ventanales con sus dos botoneras" node herramientas/pruebas/vanos.cjs prueba
corre "Los cajones y su tabla van parejos" python3 herramientas/objetos/cajones.py
corre "De cualquier lugar se llega a cualquier otro" node herramientas/pruebas/paseos.cjs
corre "Los yates se recorren enteros a pie" node herramientas/pruebas/yates.cjs
corre "Un cambio se queda en su lugar" node herramientas/pruebas/vecindad.cjs
corre "Cada capa se quita y se pone limpia" node herramientas/pruebas/capas.cjs baja
corre "Nada entra a la isla en frío" node herramientas/pruebas/frio.cjs alta
corre "Abre aunque el internet falle" node herramientas/pruebas/red.cjs baja
corre "El servidor de voz" node herramientas/pruebas/voz.mjs
corre "El servidor de llaves y luces" node herramientas/pruebas/estados.mjs
corre "Ir con alguien, platicar e invitar" node herramientas/pruebas/platica.cjs
corre "Las pláticas están bien escritas" node herramientas/pruebas/platicas.mjs
corre "La gente juega, platica y se mueve" node herramientas/pruebas/convive.cjs
corre "Lo que se puede usar, se usa" node herramientas/pruebas/usos.cjs
corre "Llaves, apagadores y servicio" node herramientas/pruebas/agua_y_luz.cjs
corre "El equipo de buceo funciona" node herramientas/pruebas/buceo.cjs baja
corre "Los números de la portada están al día" node herramientas/censo.cjs revisa
corre "Mariposas, aves y búhos" node herramientas/pruebas/fauna.cjs baja
corre "Computadora" node herramientas/pruebas/mide.cjs alta
corre "Celular (emulado)" node herramientas/pruebas/mide.cjs baja movil
echo; [ $mal -eq 0 ] && echo "TODO BIEN" || echo "FALLARON $mal"
exit $mal
