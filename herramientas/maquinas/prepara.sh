#!/bin/bash
# RLR · Isla La Encantada — Ricardo López Reyero
# Deja una computadora con Ubuntu 24.04 lista para trabajar en la isla: Node, navegador, Python con Blender, la copia del proyecto y las órdenes isla-*.
# Lo corre la propia computadora como root (nube.py se lo manda). Se puede repetir: lo que ya está no se vuelve a instalar.
#   avance: /var/log/isla-prepara.log · termina en «LISTO» o en «FALLÓ en la línea N»
set -euo pipefail
exec > /var/log/isla-prepara.log 2>&1
trap 'echo "FALLÓ en la línea $LINENO"' ERR
RAMA="${1:-main}"; REPO=https://github.com/ricardolopezreyero/isla.git
cloud-init status --wait || true
export DEBIAN_FRONTEND=noninteractive

# ── Programas del sistema ── (build-essential: meshoptimizer se compila aquí; sin él falla con un error muy largo y poco claro)
apt-get -o DPkg::Lock::Timeout=300 update -q
apt-get -o DPkg::Lock::Timeout=300 install -y -q build-essential curl git unzip xz-utils jq libxrender1 libxi6 libxkbcommon0 libsm6 libgl1 libegl1 libxxf86vm1 libxfixes3 fonts-dejavu fonts-liberation fonts-inter
command -v node >/dev/null || curl -fsSL https://nodejs.org/dist/v22.24.0/node-v22.24.0-linux-x64.tar.xz | tar -xJ -C /usr/local --strip-components=1
command -v aws >/dev/null || { curl -fsSL "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o /tmp/aws.zip; (cd /tmp && unzip -q -o aws.zip && ./aws/install --update); }

# ── Navegador para fotos y pruebas ── (/opt para que lo encuentren root y ubuntu por igual)
export PLAYWRIGHT_BROWSERS_PATH=/opt/navegadores
[ -d /usr/local/lib/node_modules/playwright ] || npm i -g playwright@1.63.0
npx playwright install --with-deps chromium
chmod -R a+rX /opt/navegadores
cat > /etc/profile.d/isla.sh <<'E'
export PLAYWRIGHT_BROWSERS_PATH=/opt/navegadores
export NODE_PATH=/usr/local/lib/node_modules
export PATH=/home/ubuntu/py/bin:$PATH
E

# ── Python con Blender (bpy), y la copia del proyecto ──
sudo -u ubuntu -i bash -euo pipefail -s "$RAMA" "$REPO" <<'E'
[ -x ~/.local/bin/uv ] || curl -LsSf https://astral.sh/uv/install.sh | sh
[ -x ~/py/bin/python ] || ~/.local/bin/uv venv --python 3.13 ~/py
~/.local/bin/uv pip install -q --python ~/py/bin/python --extra-index-url https://download.blender.org/pypi/ bpy==5.3.1 numpy==2.5.3 pillow opencv-python-headless meshoptimizer==0.2.30a0 scipy
[ -d ~/isla/.git ] || git clone -q --depth 1 -b "$1" "$2" ~/isla
E

# ── Órdenes propias ──
cat > /usr/local/bin/isla-al-dia <<'E'
#!/bin/bash
# isla-al-dia [rama]: deja la copia igual a lo último de esa rama en GitHub. Tira lo que se haya cambiado aquí: lo bueno se saca antes con isla-saca.
sudo -u ubuntu -i bash -euo pipefail -s "${1:-main}" <<'F'
cd ~/isla; git fetch -q --depth 1 origin "$1"; git checkout -q -f --detach FETCH_HEAD; git clean -fdq; git log --oneline -1
F
E
cat > /usr/local/bin/isla-trae <<'E'
#!/bin/bash
# isla-trae <llave>: baja un .tgz del almacén y lo abre sobre la copia de la isla
set -euo pipefail; B="isla-trabajo-$(aws sts get-caller-identity --query Account --output text)"
aws s3 cp --quiet "s3://$B/$1" /tmp/trae.tgz; tar -xzf /tmp/trae.tgz -C /home/ubuntu/isla; chown -R ubuntu:ubuntu /home/ubuntu/isla; echo "traído $1"
E
cat > /usr/local/bin/isla-saca <<'E'
#!/bin/bash
# isla-saca <llave> <rutas…>: empaca rutas de la copia de la isla y las deja en el almacén (se borran solas a los 14 días)
set -euo pipefail; B="isla-trabajo-$(aws sts get-caller-identity --query Account --output text)"; k="$1"; shift
cd /home/ubuntu/isla; tar -czf /tmp/saca.tgz "$@"; aws s3 cp --quiet /tmp/saca.tgz "s3://$B/$k"; echo "sacado $k $(du -h /tmp/saca.tgz | cut -f1)"
E
cat > /usr/local/bin/isla-corre <<'E'
#!/bin/bash
# isla-corre <nombre> <órdenes…>: las corre como ubuntu, dentro de la isla y en segundo plano. Avance en /var/log/isla/<nombre>.log; acaba en «FIN <código> · <segundos> s»
n="$1"; shift; mkdir -p /var/log/isla; chown ubuntu:ubuntu /var/log/isla; f=/var/log/isla/$n.log; printf '%s\n' "$*" > /var/log/isla/$n.sh; chmod a+r /var/log/isla/$n.sh
nohup sudo -u ubuntu -i bash -c ". /etc/profile.d/isla.sh; cd ~/isla; s=\$(date +%s); bash /var/log/isla/$n.sh; echo \"FIN \$? · \$(( \$(date +%s) - s )) s\"" > "$f" 2>&1 < /dev/null &
echo "corriendo $n → $f"
E

# ── Se apaga sola ── (2 horas seguidas sin trabajo: 24 revisiones de 5 minutos con la carga abajo de 0.5)
cat > /usr/local/bin/apaga-si-ociosa <<'E'
#!/bin/bash
f=/run/ociosa; n=$(cat $f 2>/dev/null || echo 0)
if awk '{exit !($3 < 0.5)}' /proc/loadavg; then n=$((n + 1)); else n=0; fi
echo $n > $f; [ "$n" -ge 24 ] && shutdown -h now || true
E
printf '[Unit]\nDescription=Apaga la computadora si lleva 2 h sin trabajo\n[Service]\nType=oneshot\nExecStart=/usr/local/bin/apaga-si-ociosa\n' > /etc/systemd/system/apaga-si-ociosa.service
printf '[Timer]\nOnBootSec=5min\nOnUnitActiveSec=5min\n[Install]\nWantedBy=timers.target\n' > /etc/systemd/system/apaga-si-ociosa.timer
chmod +x /usr/local/bin/isla-* /usr/local/bin/apaga-si-ociosa; systemctl daemon-reload; systemctl enable -q --now apaga-si-ociosa.timer

# ── Comprobación: si algo de esto falta, no dice LISTO ──
sudo -u ubuntu -i bash -euo pipefail <<'E'
. /etc/profile.d/isla.sh; cd ~/isla
python -c 'import bpy, meshoptimizer, scipy, cv2, PIL; print("python bien")'
node -e 'require("playwright").chromium.launch().then(n => n.close()).then(() => console.log("navegador bien"))'
python herramientas/objetos/fabrica_objetos.py --lista > /dev/null; echo "fábrica bien"
E
echo LISTO
