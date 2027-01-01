#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# La línea completa de las fotos en Unreal, en la computadora con tarjeta: saca de la isla → prepara → Unreal retrata → revela → sube.
#   ISLA_UE=/dev/shm/isla-ue bash linea.sh villa-01,isla-07 [chica]      chica = prueba rápida (cuarto de tamaño y menos tomas)
#   Antes, una vez: abre.sh. Las vistas ya sacadas no se repiten (borra vistas/<foto> para sacarla otra vez).
export ISLA_UE=${ISLA_UE:-/dev/shm/isla-ue}; cd $ISLA_UE; . ./entorno.sh; A=$ISLA_UE/isla2/herramientas/unreal; PY=$ISLA_UE/py/bin/python; T=(${1//,/ }); mkdir -p vistas cielos sale reveladas
touch ue.log; chown islaue ue.log
[ -f cielos/negro.exr ] || $PY -c "import OpenEXR,numpy as n; OpenEXR.File({},{'RGBA':n.zeros((4,4,4),n.float16)}).write('cielos/negro.exr')"
[ -f cielos/cielos.json ] || $PY $A/cielo.py cielos 8k
F=(); for i in "${T[@]}"; do [ -f vistas/$i/foto.json ] || F+=($i); done
if [ ${#F[@]} -gt 0 ]; then (cd isla2; UNREAL=$ISLA_UE/vistas node herramientas/estudio/galeria.cjs $(IFS=,; echo "${F[*]}") 2>&1 | grep -v "^ \|^\]" | cut -c1-300); fi
for i in "${T[@]}"; do rm -rf vistas/$i/ue; done; printf '%s\n' "${T[@]}" | xargs -P 6 -I{} sh -c "$PY $A/prepara.py vistas/{} || echo 'MAL {}'"
for i in "${T[@]}"; do [ "$2" = chica ] && echo "{\"chica\":3,\"tomas\":${TOMAS:-64}}" > vistas/$i/ue/pide.json; chown -R islaue vistas/$i/ue; mv vistas/$i/ue/casi.json vistas/$i/ue/listo.json; done; chown islaue vistas sale cielos cielos/*
# Abre Unreal (si hace falta) y le da el programa de las fotos
prende() { if ! pgrep -u islaue UnrealEditor >/dev/null; then rm -f atendiendo; bash $A/abre.sh; for s in $(seq 300); do [ -f cola/lista ] && break; sleep 2; done; fi
  if [ ! -f atendiendo ] || [ $A/foto.py -nt atendiendo ]; then cp $A/foto.py cola/_f.tmp; chown islaue cola/_f.tmp; mv cola/_f.tmp cola/f$(date +%s).py; touch atendiendo; fi; touch ue.log; }
# El vigilante: si Unreal se cerró solo, o lleva 8 minutos sin decir nada, lo vuelve a abrir. La foto que traía se intenta otra vez; a la segunda caída se salta y siguen las demás.
cuida() { if pgrep -u islaue UnrealEditor >/dev/null && [ $(($(date +%s) - $(stat -c %Y ue.log))) -lt 480 ]; then return; fi
  echo "$(date +%T) Unreal se cerró: se abre otra vez"; cp editor.log caida-$(date +%s).log; pkill -9 -u islaue UnrealEditor; sleep 3
  for v in vistas/*/ue/va.json; do [ -f "$v" ] || continue; d=${v%/va.json}; [ -f $d/hecho ] && continue; if [ -f $d/cayo ]; then echo False > $d/hecho; echo "SE SALTA $d"; else touch $d/cayo; mv $v $d/listo.json; fi; done; prende; }
prende
for i in "${T[@]}"; do while [ ! -f vistas/$i/ue/hecho ]; do cuida; sleep 2; done; x=$(ls -t sale/$i*.exr 2>/dev/null | head -1); [ -n "$x" ] && $PY $A/revela.py vistas/$i "$x" reveladas || echo "SIN FOTO $i"; done; echo LINEA LISTA
