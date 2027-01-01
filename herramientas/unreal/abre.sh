#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# Abre un Unreal SÓLO para las fotos, sin pantalla, con su propio usuario, proyecto y memoria intermedia: no toca el del Avatar.
#   sudo ISLA_UE=/dev/shm/isla-ue bash herramientas/unreal/abre.sh
set -e; export ISLA_UE=${ISLA_UE:-/dev/shm/isla-ue}; A=$ISLA_UE/isla2/herramientas/unreal
id islaue >/dev/null 2>&1 || useradd -M -d $ISLA_UE/casa -s /bin/bash islaue; usermod -aG video,render islaue 2>/dev/null || true
mkdir -p $ISLA_UE/{casa,cola,proyecto/Config,proyecto/Content,ddc,sale,vistas}; cp $A/Isla.uproject $ISLA_UE/proyecto/; cp $A/DefaultEngine.ini $ISLA_UE/proyecto/Config/; rm -f $ISLA_UE/cola/*
chown -R islaue $ISLA_UE/{casa,cola,proyecto,ddc,sale,vistas}
cd $ISLA_UE; [ -f proyecto/Content/Foto/Lugar.umap ] || runuser -u islaue -- env HOME=$ISLA_UE/casa ISLA_UE=$ISLA_UE UE_LocalDataCachePath=$ISLA_UE/ddc /opt/avatar/ue/Engine/Binaries/Linux/UnrealEditor-Cmd $ISLA_UE/proyecto/Isla.uproject -run=pythonscript -script=$A/nivel.py -nullrhi -unattended -nosplash -ddc=NoZenLocalFallback > $ISLA_UE/nivel.log 2>&1 || true
ls -la proyecto/Content/Foto/ || true
# --core=1: si se cae, que no se ponga a guardar su memoria entera (48 GB) en el disco
exec setsid nohup prlimit --core=1:1 runuser -u islaue -- env HOME=$ISLA_UE/casa ISLA_UE=$ISLA_UE UE_LocalDataCachePath=$ISLA_UE/ddc VK_ICD_FILENAMES=/etc/vulkan/icd.d/nvidia_icd.json \
  nice -n 5 /opt/avatar/ue/Engine/Binaries/Linux/UnrealEditor $ISLA_UE/proyecto/Isla.uproject /Game/Foto/Lugar -vulkan -RenderOffscreen -nosplash -nosound -unattended -nop4 -ddc=NoZenLocalFallback -log -ExecCmds="py $A/vigia.py" > $ISLA_UE/editor.log 2>&1 &
