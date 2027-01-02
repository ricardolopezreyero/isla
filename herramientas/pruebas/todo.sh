#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# Todas las comprobaciones de una vez. Termina en error si alguna falla.
#   ISLA_GPU=1 bash herramientas/pruebas/todo.sh      una tras otra (en la Mac: así los tiempos son de verdad)
#   VARIAS=5 bash herramientas/pruebas/todo.sh        cinco a la vez (en una computadora de 16 núcleos); cada una deja lo suyo en $SALIDA
#   SOLO='yates|usos' bash …                          sólo las que digan eso
cd "$(dirname "$0")/../.." || exit 1
mal=0; n=0; VARIAS=${VARIAS:-1}; SALIDA=${SALIDA:-$(mktemp -d)}; mkdir -p "$SALIDA"; rm -f "$SALIDA"/*.log "$SALIDA"/*.mal
una() { que=$1; a=$2; shift 2; t=$(date +%s); "$@" > "$a.log" 2>&1 || : > "$a.mal"; echo; echo "── $que · $(($(date +%s) - t)) s"; tail -n 12 "$a.log" | cut -c1-400; [ ! -e "$a.mal" ] || echo "✗ FALLÓ"; }
corre() {
  if [ -n "$SOLO" ] && ! echo "$*" | grep -qE "$SOLO"; then return; fi
  n=$((n + 1)); que=$1; shift; a="$SALIDA/$(printf %02d $n)"
  if [ "$VARIAS" -le 1 ]; then una "$que" "$a" "$@"; return; fi
  while [ "$(jobs -r | wc -l)" -ge "$VARIAS" ]; do sleep 1; done
  una "$que" "$a" "$@" &
}
corre "El plano no tiene choques" python3 herramientas/mundo.py revisa
corre "Las puertas traen todos sus herrajes" node herramientas/pruebas/puertas.cjs
corre "Cortinas, persianas y ventanales con sus dos botoneras" node herramientas/pruebas/vanos.cjs prueba
corre "Los cajones y su tabla van parejos" python3 herramientas/objetos/cajones.py
corre "De cualquier lugar se llega a cualquier otro" node herramientas/pruebas/paseos.cjs
corre "Los yates se recorren enteros a pie" node herramientas/pruebas/yates.cjs
corre "La ropa le queda a cualquier cuerpo" node herramientas/pruebas/ajuste.cjs
corre "Ninguna pierna atraviesa la falda, caminando o sentada" node herramientas/pruebas/faldas.cjs
corre "Las costuras aguantan: pantalones, cuellos y solapas" node herramientas/pruebas/costuras.cjs
corre "Al vestirse, mira a los ojos" node herramientas/pruebas/mirada.cjs
corre "Un cambio se queda en su lugar" node herramientas/pruebas/vecindad.cjs
corre "Cada capa se quita y se pone limpia" node herramientas/pruebas/capas.cjs baja
corre "Ninguna luz mira al cielo" node herramientas/pruebas/luces.cjs baja
corre "Los espejos en su muro, sin estorbos" python3 herramientas/estudio/espejos.py revisa
corre "Todos los espejos reflejan, con 1 a 20 personas" node herramientas/pruebas/espejos.cjs media todos gente
corre "Los espejos en calidad de celular" node herramientas/pruebas/espejos.cjs baja todos gente "solo=*"
corre "Nada entra a la isla en frío" node herramientas/pruebas/frio.cjs alta
corre "La primera visita abre pronto y todo aparece" node herramientas/pruebas/telon.cjs baja
corre "Se llega, se viaja por el mapa y se vuelve al mismo punto" node herramientas/pruebas/llegada.cjs baja
corre "Abre aunque el internet falle" node herramientas/pruebas/red.cjs baja
corre "La medición del aparato y la calidad que le toca" node herramientas/pruebas/aparato.cjs
corre "Lo guardado en el aparato: segunda visita, cambios y vaciar" node herramientas/pruebas/alacena.cjs
corre "Se oye, y el primer paso no congela la imagen" node herramientas/pruebas/oye.cjs baja
corre "El servidor de llaves y luces" node herramientas/pruebas/estados.mjs
corre "Ir con alguien, platicar e invitar" node herramientas/pruebas/platica.cjs
corre "La plaza: verse, platicar en privado, borrar, 50 juntos" node herramientas/pruebas/plaza.mjs
corre "La plaza contra gente mañosa: llaves" node herramientas/pruebas/plaza_ataques.mjs llaves
corre "La plaza contra gente mañosa: bloqueos, nombres y ruido" node herramientas/pruebas/plaza_ataques.mjs trato
corre "La plaza contra gente mañosa: cortes, sesiones y topes" node herramientas/pruebas/plaza_ataques.mjs red
corre "El chat en pantalla, con tres personas" node herramientas/pruebas/visitantes.mjs
corre "Varios avatares, cada uno con su historia" node herramientas/pruebas/avatares.mjs
corre "Los avatares y lo platicado con habitantes, en pantalla" node herramientas/pruebas/misavatares.mjs
corre "El aviso, los términos y borrar todo lo de uno" node herramientas/pruebas/privacidad.mjs
corre "La puerta pide aceptar, y en Ajustes uno se puede ir" node herramientas/pruebas/puerta.mjs
corre "Los primeros pasos en celular" node herramientas/pruebas/pasos.cjs
corre "Los avatares de la portada, variados" node herramientas/pruebas/primeros.mjs
corre "Recibimientos, botones por visita y guarda tu lugar" node herramientas/pruebas/recibe.cjs
corre "Lo que espera al vuelo" node herramientas/pruebas/despues.cjs
corre "Quien llega de TikTok: invitado, permiso y nada sin su sí" node herramientas/pruebas/de_tiktok.mjs
corre "La lista de precios está al día y todo tiene su foto" node herramientas/precios.mjs revisa
corre "Contratar: el servidor y el libro" node herramientas/pruebas/cuentas.mjs
corre "Lo que se contrata llega a la mesa, y cada lugar tiene su precio" node herramientas/pruebas/servir.cjs
corre "Contratar en pantalla, y la facturación" node herramientas/pruebas/contrata.mjs
corre "Sugerencias y comentarios: la hoja, los correos y el resumen del mes" node herramientas/pruebas/comentarios.mjs
corre "Emojis, reacciones, buscar y teclear" node herramientas/pruebas/comodo.mjs
corre "Los GIF" node herramientas/pruebas/gif.mjs
corre "La galería: filtros, abrir, pasar y automático" node herramientas/pruebas/galeria.cjs
corre "El código QR y la foto de la pantalla" node herramientas/pruebas/comparte.mjs
corre "Los controles de juegos" node herramientas/pruebas/control.mjs
corre "Dos visitantes en la isla de verdad, y luego 46" node herramientas/pruebas/juntos.mjs "$SALIDA/juntos"
corre "Las pláticas están bien escritas" node herramientas/pruebas/platicas.mjs
corre "La gente juega, platica y se mueve" node herramientas/pruebas/convive.cjs
corre "Con poca gente, completas; en el gentío, ligeras; y el equipo, de uniforme" node herramientas/pruebas/gentio.cjs "$SALIDA/fotos" alta
corre "Lo que se puede usar, se usa" node herramientas/pruebas/usos.cjs
corre "La comida se come, se acaba y se recoge" node herramientas/pruebas/platillos.cjs
corre "Las bebidas se toman, se acaban y se recogen" node herramientas/pruebas/bebidas.cjs baja
corre "Cada techo y cada máquina, completos y conectados" node herramientas/pruebas/servicios.cjs
corre "Los frutales: 594 árboles, 33 frutas, y vuelven a salir" node herramientas/pruebas/frutales.cjs baja
corre "Los objetos: finos de cerca, normales de lejos" node herramientas/pruebas/finos.cjs alta
corre "Llaves, apagadores y servicio" node herramientas/pruebas/agua_y_luz.cjs
corre "Se llama a alguien del servicio: llega, atiende y regresa" node herramientas/pruebas/llama.cjs
corre "El equipo de buceo funciona" node herramientas/pruebas/buceo.cjs baja
corre "Los números de la portada están al día" node herramientas/censo.cjs revisa
corre "Mariposas, aves y búhos" node herramientas/pruebas/fauna.cjs baja
corre "Computadora" node herramientas/pruebas/mide.cjs alta
corre "Celular (emulado)" node herramientas/pruebas/mide.cjs baja movil
wait; mal=$(ls "$SALIDA"/*.mal 2>/dev/null | wc -l | tr -d ' ')
echo; [ $mal -eq 0 ] && echo "TODO BIEN" || echo "FALLARON $mal"
exit $mal
