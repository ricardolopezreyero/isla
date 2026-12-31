#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# Las fotos de la galería, formadas: esperan a que el Avatar termine, usan la tarjeta y se quitan si el Avatar vuelve. Una por una; lo que ya salió no se repite.
# La corre un servicio de esa computadora, con CUBO=<cubo privado> en su ambiente.
_RLR="Ricardo López Reyero"; D=/dev/shm/isla-galeria; E=/var/lib/isla-galeria; S=s3://$CUBO/isla-galeria; mkdir -p $D $E; export HOME=/root PATH=/opt/prueba/node-v22.12.0-linux-x64/bin:/usr/local/bin:$PATH VK_ICD_FILENAMES=/etc/vulkan/icd.d/nvidia_icd.json
[ -e $E/listo ] && exit 0
di() { echo "$(date '+%F %T') $*" | tee -a $E/log; }; sube() { aws s3 cp --quiet "$1" "$S/$2" || di "no subió $2"; }
trabaja() { pgrep -f '/opt/prueba/.*python|bash corre\.sh' >/dev/null; }; ocupado() { trabaja && return 0; [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -lt 12000 ]; }
espera() { local n=0; while [ $n -lt "$1" ]; do if ocupado || [ "$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits | head -1)" -gt 25 ]; then n=0; else n=$((n+1)); fi; sleep 15; done; }
di "formada, esperando a que el Avatar termine"; sube $E/log log.txt; espera 40; di "el Avatar lleva 10 minutos quieto: empiezo"; sube $E/log log.txt
cd $D && { [ -d isla ] || git clone -q --depth 1 -b claude/epic-gates-icghm0 https://github.com/ricardolopezreyero/isla isla; } && { [ -d node_modules/playwright-core ] || npm i --silent --no-audit --no-fund playwright-core >/dev/null 2>&1; }; cd isla || { di "no bajó la isla"; sube $E/log log.txt; exit 1; }
export NODE_PATH=$D/node_modules FINA=$D/fina; mkdir -p web/galeria/fotos $FINA; aws s3 sync --quiet $S/fotos web/galeria/fotos
for a in '--use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface --ignore-gpu-blocklist --enable-gpu' '--use-gl=angle --use-angle=gl-egl --ignore-gpu-blocklist --enable-gpu' '--use-gl=egl --ignore-gpu-blocklist --enable-gpu'; do
  export ISLA_CHROME="$a"; g=$(timeout 60 node -e "const{lanza}=require('./herramientas/pruebas/navegador.cjs');(async()=>{const n=await lanza(),p=await n.newPage();console.log(await p.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2');return g?g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL):'nada'}));await n.close()})()" 2>&1 | tail -1); di "tarjeta: $g"; echo "$g" | grep -qi nvidia && break; ISLA_CHROME=; done
[ -n "$ISLA_CHROME" ] || { di "Chrome no vio la tarjeta: no sigo"; sube $E/log log.txt; exit 1; }
for vuelta in 1 2; do for id in $(node -p "JSON.parse(require('fs').readFileSync('data/galeria.json')).fotos.map(f=>f.id).join(' ')"); do
  while [ ! -e web/galeria/fotos/$id.webp ]; do
    ocupado && { di "el Avatar volvió: me quito"; sube $E/log log.txt; espera 40; }
    t=$(date +%s); setsid timeout 900 node herramientas/estudio/galeria.cjs $id > $D/una.log 2>&1 & p=$!; quitada=
    while kill -0 $p 2>/dev/null; do if trabaja; then kill -TERM -- -$p 2>/dev/null; sleep 8; kill -KILL -- -$p 2>/dev/null; quitada=1; break; fi; sleep 3; done; wait $p 2>/dev/null
    [ -n "$quitada" ] && continue
    if [ -e web/galeria/fotos/$id.webp ]; then for f in $id.webp $id.m.webp; do sube web/galeria/fotos/$f fotos/$f; done; sube $FINA/$id.4k.webp 4k/$id.4k.webp; di "$id en $(($(date +%s)-t)) s"; else di "$id falló: $(tail -c 300 $D/una.log | tr '\n' ' ')"; break; fi; sube $E/log log.txt
  done; done; done
n=$(ls web/galeria/fotos | grep -vc '\.m\.webp'); di "terminé: $n de 35"; sube web/galeria/fotos.json fotos.json; sube $E/log log.txt
[ "$n" = 35 ] && touch $E/listo && cd / && rm -rf $D
