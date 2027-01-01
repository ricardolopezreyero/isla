#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# Todas las fotos de lugares en Unreal, a tamaño completo y por tandas (así no se llena la memoria). Lo que ya está en reveladas/ no se repite.
#   ISLA_UE=/dev/shm/isla-ue bash todas.sh isla-26,isla-06,…
export ISLA_UE=${ISLA_UE:-/dev/shm/isla-ue}; cd $ISLA_UE; F=(); for i in ${1//,/ }; do [ -f reveladas/$i.m.webp ] || F+=($i); done
for ((k = 0; k < ${#F[@]}; k += 12)); do T=("${F[@]:k:12}"); bash isla2/herramientas/unreal/linea.sh $(IFS=,; echo "${T[*]}"); for i in "${T[@]}"; do rm -rf vistas/$i/ue sale/$i*; done; done; echo TODAS LISTAS
