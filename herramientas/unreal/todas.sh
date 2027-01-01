#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# Todas las fotos en Unreal, a tamaño completo y por tandas (así no se llena la memoria). Lo que ya está en reveladas/ no se repite; lo que falte se intenta una segunda vez.
# Al final, las personas que están en la isla: su lugar ya hecho en Unreal atrás y ellas con el motor de cerca → personas/
#   ISLA_UE=/dev/shm/isla-ue bash todas.sh isla-26,isla-06,…
export ISLA_UE=${ISLA_UE:-/dev/shm/isla-ue}; cd $ISLA_UE; . ./entorno.sh
for vuelta in 1 2; do F=(); for i in ${1//,/ }; do [ -f reveladas/$i.m.webp ] || F+=($i); done
  for ((k = 0; k < ${#F[@]}; k += 12)); do T=("${F[@]:k:12}"); bash isla2/herramientas/unreal/linea.sh $(IFS=,; echo "${T[*]}"); for i in "${T[@]}"; do rm -rf vistas/$i/ue sale/$i*; done; done; done
echo LUGARES LISTOS; mkdir -p personas; P=$(ls reveladas | grep -- "-isla-.*4k" | sed 's/.4k.webp//' | paste -sd,)
[ -n "$P" ] && (cd isla2; FONDO=$ISLA_UE/reveladas SALE=$ISLA_UE/personas FINA=$ISLA_UE/personas node herramientas/estudio/galeria.cjs $P 2>&1 | cut -c1-300); echo TODAS LISTAS
