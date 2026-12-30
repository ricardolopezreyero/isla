# RLR · Isla La Encantada — Ricardo López Reyero
# Computadoras de trabajo en AWS: crear, mandarles trabajo, ver cómo van, apagarlas y borrarlas. Cómo se usa, paso a paso: LEEME.md, aquí junto.
# En la herramienta `run_script` del conector de AWS se pega completo y al final va la orden:   result = prende(2); result
# (desde la segunda vez basta traerlo del almacén: LEEME.md trae los dos renglones)
# También sirve en una terminal con sesión de AWS:   python3 nube.py estado
# Cada llamada tarda menos de un minuto, que es el tope del conector: lo largo se deja corriendo allá y se pregunta después con `mira`.
# Todo lo que crea lleva la etiqueta proyecto=isla, y sólo toca lo que la lleva: en la cuenta viven cosas de otros proyectos.
import base64, json, time
import boto3
_RLR = "Ricardo López Reyero"
REGION, NOMBRE, ETIQ = "us-east-1", "isla-trabajo", [{"Key": "proyecto", "Value": "isla"}]
TIPO = "m8i.4xlarge"                                       # 16 núcleos y 64 GB: 0.85 USD la hora (diciembre de 2026); con disco, unos 0.87
FILTRO = [{"Name": "tag:proyecto", "Values": ["isla"]}]
ec2, ssm, s3, iam, sts = (boto3.client(k, region_name=REGION) for k in ("ec2", "ssm", "s3", "iam", "sts"))


def almacen():
    return f"{NOMBRE}-{sts.get_caller_identity()['Account']}"


def maquinas(vivas=True):
    """{nombre: (id, estado)} de las computadoras de la isla."""
    estados = ["pending", "running", "stopping", "stopped"] if not vivas else ["pending", "running"]
    r = ec2.describe_instances(Filters=[*FILTRO, {"Name": "instance-state-name", "Values": estados}])["Reservations"]
    return {next((t["Value"] for t in i["Tags"] if t["Key"] == "Name"), i["InstanceId"]): (i["InstanceId"], i["State"]["Name"]) for x in r for i in x["Instances"]}


def imagen():
    """La copia más nueva de una computadora ya lista, o None si no hay."""
    l = [i for i in ec2.describe_images(Owners=["self"], Filters=FILTRO)["Images"] if i["State"] == "available"]
    return max(l, key=lambda i: i["CreationDate"])["ImageId"] if l else None


def cimientos():
    """Lo que hace falta una sola vez en la cuenta: almacén privado, permiso de las máquinas y su muro sin puertas. Si ya está, no hace nada."""
    b, hechos = almacen(), []
    if b not in [x["Name"] for x in s3.list_buckets()["Buckets"]]:
        s3.create_bucket(Bucket=b); hechos.append(b)
        s3.put_public_access_block(Bucket=b, PublicAccessBlockConfiguration=dict(BlockPublicAcls=True, IgnorePublicAcls=True, BlockPublicPolicy=True, RestrictPublicBuckets=True))
        s3.put_bucket_lifecycle_configuration(Bucket=b, LifecycleConfiguration={"Rules": [{"ID": "limpia", "Status": "Enabled", "Filter": {"Prefix": ""}, "Expiration": {"Days": 14}}]})
        s3.put_bucket_tagging(Bucket=b, Tagging={"TagSet": ETIQ})
    try:
        iam.get_role(RoleName=NOMBRE)
    except iam.exceptions.NoSuchEntityException:
        iam.create_role(RoleName=NOMBRE, Tags=ETIQ, AssumeRolePolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}))
        iam.attach_role_policy(RoleName=NOMBRE, PolicyArn="arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore")
        iam.put_role_policy(RoleName=NOMBRE, PolicyName="almacen-isla", PolicyDocument=json.dumps({"Version": "2012-10-17", "Statement": [
            {"Effect": "Allow", "Action": ["s3:GetObject", "s3:PutObject"], "Resource": f"arn:aws:s3:::{b}/*"}, {"Effect": "Allow", "Action": "s3:ListBucket", "Resource": f"arn:aws:s3:::{b}"}]}))
        iam.create_instance_profile(InstanceProfileName=NOMBRE); iam.add_role_to_instance_profile(InstanceProfileName=NOMBRE, RoleName=NOMBRE); time.sleep(10); hechos.append("permiso")
    g = ec2.describe_security_groups(Filters=[{"Name": "group-name", "Values": [NOMBRE]}])["SecurityGroups"]
    if not g:                                              # sin ninguna entrada abierta: se les habla por Systems Manager, desde la cuenta
        vpc = ec2.describe_vpcs(Filters=[{"Name": "is-default", "Values": ["true"]}])["Vpcs"][0]["VpcId"]
        ec2.create_security_group(GroupName=NOMBRE, Description="Isla: computadoras de trabajo, sin entradas", VpcId=vpc, TagSpecifications=[{"ResourceType": "security-group", "Tags": ETIQ}]); hechos.append("muro")
    return hechos or "ya estaba todo"


def prende(cuantas=1, tipo=TIPO, disco=100, rama="main"):
    """Crea computadoras nuevas (isla-5, isla-6…). Con imagen guardada nacen listas en ~2 min; sin ella arrancan vacías y luego va `prepara`."""
    cimientos(); im = imagen(); base = im or ssm.get_parameter(Name="/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id")["Parameter"]["Value"]
    g = ec2.describe_security_groups(Filters=[{"Name": "group-name", "Values": [NOMBRE]}])["SecurityGroups"][0]
    redes = {z["SubnetId"] for z in ec2.describe_subnets(Filters=[{"Name": "vpc-id", "Values": [g["VpcId"]]}, {"Name": "default-for-az", "Values": ["true"]}])["Subnets"]}
    n0, salen, error = max([int(k[5:]) for k in maquinas(False) if k[5:].isdigit()] or [0]), {}, None
    inicio = f"#!/bin/bash\n[ -x /usr/local/bin/isla-al-dia ] && /usr/local/bin/isla-al-dia {rama} > /var/log/isla-al-dia.log 2>&1\n"
    for k in range(cuantas):
        for red in sorted(redes):                          # si en una zona no hay lugar para ese tamaño, se intenta en la siguiente
            try:
                r = ec2.run_instances(ImageId=base, InstanceType=tipo, MinCount=1, MaxCount=1, SubnetId=red, SecurityGroupIds=[g["GroupId"]], IamInstanceProfile={"Name": NOMBRE}, UserData=inicio,
                                      InstanceInitiatedShutdownBehavior="stop", MetadataOptions={"HttpTokens": "required", "HttpPutResponseHopLimit": 2},
                                      BlockDeviceMappings=[{"DeviceName": "/dev/sda1", "Ebs": {"VolumeSize": disco, "VolumeType": "gp3", "Encrypted": True, "DeleteOnTermination": True}}],
                                      TagSpecifications=[{"ResourceType": t, "Tags": [*ETIQ, {"Key": "Name", "Value": f"isla-{n0 + k + 1}"}]} for t in ("instance", "volume")])
                salen[f"isla-{n0 + k + 1}"] = r["Instances"][0]["InstanceId"]; break
            except Exception as e:
                error = str(e)[:300]
                if "Capacity" not in error and "Unsupported" not in error: raise
        else:
            raise RuntimeError(f"no hay lugar en ninguna zona: {error}")
    return {"nuevas": salen, "nacen": "listas" if im else "vacías: sigue prepara(…)"}


def _ids(cuales):
    m = maquinas(); l = list(m) if cuales is None else [cuales] if isinstance(cuales, str) else cuales
    falta = [c for c in l if c not in m]
    if falta: raise ValueError(f"no están prendidas: {falta}; hay {list(m)}")
    return {m[c][0]: c for c in l}


def manda(cuales, orden, espera=40):
    """Corre una orden corta (como root) y devuelve lo que dijo cada una. cuales: "isla-1", ["isla-1", "isla-2"] o None = todas."""
    ids = _ids(cuales); c = ssm.send_command(InstanceIds=list(ids), DocumentName="AWS-RunShellScript", Parameters={"commands": [orden]})["Command"]["CommandId"]
    fin, v = time.time() + espera, []
    while time.time() < fin:
        time.sleep(2); v = ssm.list_command_invocations(CommandId=c, Details=True)["CommandInvocations"]
        if len(v) == len(ids) and all(x["Status"] not in ("Pending", "InProgress", "Delayed") for x in v): break
    return {ids[x["InstanceId"]]: x["CommandPlugins"][0]["Output"][-2400:] or x["Status"] for x in v}


def corre(cual, nombre, orden):
    """Deja un trabajo largo corriendo allá. La orden viaja en base64: así las comillas y los signos llegan intactos."""
    return manda(cual, f"isla-corre {nombre} \"$(echo {base64.b64encode(orden.encode()).decode()} | base64 -d)\"")


def mira(cuales, nombre, renglones=8):
    return manda(cuales, f"tail -n {renglones} /var/log/isla/{nombre}.log | cut -c1-400; uptime")


def prepara(cuales, rama="main"):
    """Instala todo en computadoras vacías (o pone al día una vieja): baja prepara.sh de esa rama y lo corre. Tarda unos 6 min; se ve con `preparadas`."""
    url = f"https://raw.githubusercontent.com/ricardolopezreyero/isla/{rama}/herramientas/maquinas/prepara.sh"
    return manda(cuales, f"curl -fsSL {url} -o /root/prepara.sh && (nohup bash /root/prepara.sh {rama} > /dev/null 2>&1 &) && echo arrancó")


def preparadas(cuales=None):
    return manda(cuales, "tail -n 1 /var/log/isla-prepara.log; tail -n 1 /var/log/isla-al-dia.log 2>/dev/null; uptime")


def guarda_imagen(cual):
    """Copia una computadora ya lista para que las siguientes nazcan iguales. Cuesta ~0.05 USD al mes por GB ocupado (unos 10 GB: 50 centavos). No la reinicia: que no esté trabajando."""
    i = next(iter(_ids(cual))); f = time.strftime("%Y%m%d-%H%M")
    return ec2.create_image(InstanceId=i, Name=f"isla-lista-{f}", NoReboot=True, Description="Isla La Encantada: computadora de trabajo lista",
                            TagSpecifications=[{"ResourceType": t, "Tags": [*ETIQ, {"Key": "Name", "Value": f"isla-lista-{f}"}]} for t in ("image", "snapshot")])["ImageId"]


def estado():
    im = ec2.describe_images(Owners=["self"], Filters=FILTRO)["Images"]
    return {"computadoras": maquinas(False), "imágenes": {i["Name"]: (i["ImageId"], i["State"]) for i in im}}


def apaga(cuales=None):
    """Apagadas no cobran cómputo, sólo su disco (unos 8 USD al mes cada una). Se prenden otra vez con `despierta`."""
    return [x["InstanceId"] for x in ec2.stop_instances(InstanceIds=list(_ids(cuales)))["StoppingInstances"]]


def despierta(cuales):
    m = maquinas(False); return [x["InstanceId"] for x in ec2.start_instances(InstanceIds=[m[c][0] for c in ([cuales] if isinstance(cuales, str) else cuales)])["StartingInstances"]]


def borra(cuales):
    """Definitivo: se va también el disco. Antes, sacar lo bueno con isla-saca. Sólo borra lo que lleve la etiqueta de la isla y se nombre aquí."""
    m = maquinas(False); return [x["InstanceId"] for x in ec2.terminate_instances(InstanceIds=[m[c][0] for c in ([cuales] if isinstance(cuales, str) else cuales)])["TerminatingInstances"]]


if __name__ == "__main__":
    import sys
    if sys.argv[1:] and "ipykernel" not in sys.modules and sys.argv[1] in ("estado", "preparadas", "cimientos"): print(json.dumps(globals()[sys.argv[1]](), indent=1, ensure_ascii=False, default=str))
