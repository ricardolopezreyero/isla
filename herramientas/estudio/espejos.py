# RLR · Isla La Encantada — Ricardo López Reyero
# Dónde cabe un espejo: recorre un edificio con rayos (muros, muebles y objetos incluidos) y propone los lugares donde cabe uno de cuerpo
# entero con sitio para pararse enfrente: muro liso, sin vidrio, puerta ni mueble que estorbe. Los que se escogen se apuntan en data/mundo.json, «espejos».
#   python3 herramientas/estudio/espejos.py yate 0,-8,3 [0.8x1.95] [cuántos]     los mejores cerca de ese punto (x derecha, y frente, z piso)
#   python3 herramientas/estudio/espejos.py revisa                               ¿los de data/mundo.json siguen cabiendo? (córrelo si cambia un edificio)
import json
import math
import sys
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "herramientas/arte"))
import muros as MU  # noqa: E402

_RLR = "Ricardo López Reyero"
NO_ES_MURO = ("vidrio", "agua", "tela", "velo", "cortina", "espejo", "obj:", "hoja", "flor", "lino", "gasa", "luz", "pantalla")
NO_TAPA = MU.FALSO | MU.VIEJO


class Lugar:
    """Un edificio listo para preguntarle con rayos."""
    def __init__(self, nombre):
        idx = json.loads((MU.MOD / "indice.json").read_text("utf-8")); objs = json.loads((MU.MOD / "objetos/indice.json").read_text("utf-8")); objs = objs.get("conjuntos", objs)
        self.an = idx[nombre].get("anclas", {}); V, F, Q, self.mat, n = [], [], [], [], 0
        for m, v, f in MU.escena(nombre, idx, objs):
            if m in NO_TAPA or "agua" in m: continue
            self.mat.append(m); Q.append(np.full(len(f), len(self.mat) - 1)); V.append(v); F.append(f + n); n += len(v)
        self.V, self.F, self.q = np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.int32), np.concatenate(Q)
        self.sc = MU.rs.EmbreeScene(); MU.TriangleMesh(self.sc, self.V, self.F); self.muro = np.array([not m.startswith(NO_ES_MURO) for m in self.mat])
        arte = json.loads((MU.WEB / "datos/arte.json").read_text("utf-8")); self.cuadros, self.pedestales = arte["cuadros"].get(nombre, []), arte["pedestales"].get(nombre, [])      # lo que cuelga y se para por su cuenta (capa_arte)

    def rayo(self, o, d, L=40.0):
        o = np.atleast_2d(np.float32(o)); d = np.broadcast_to(np.float32(d), o.shape).copy(); r = self.sc.run(o, d, dists=np.full(len(o), L, np.float32), query="INTERSECT", output=1)
        return np.where(r["primID"] >= 0, r["tfar"], L), r["primID"]

    def cabe(self, x, y, z, rz, w, h, pie=False):
        """(cabe, metros libres enfrente, por qué no). (x, y, z) = centro de la luna, pegada al muro; rz = hacia dónde ve, como las anclas."""
        a = math.radians(rz); n = np.float32([-math.sin(a), math.cos(a), 0]); u = np.float32([math.cos(a), math.sin(a), 0]); c = np.float32([x, y, z]); k = 0.05
        P = np.array([c + u * s + np.float32([0, 0, t]) for s in np.linspace(-w / 2 - k, w / 2 + k, 7) for t in np.linspace(-h / 2 + 0.02, h / 2 + k, 11)], np.float32)
        if not pie:
            d, p = self.rayo(P + n * 0.5, -n, 2.0)
            if np.abs(d - 0.5).max() > 0.045: return False, 0, f"el muro no es parejo ({d.min() - 0.5:+.2f} a {d.max() - 0.5:+.2f} m)"
            if not self.muro[self.q[p]].all(): return False, 0, "no es muro: " + ", ".join(sorted({self.mat[i] for i in self.q[p] if not self.muro[i]}))
            if MU.en_puerta(self.an, (x, y, z)): return False, 0, "es una puerta"
        d, _ = self.rayo(P + n * 0.06, n, 12.0); libre = float(np.sort(d)[2])      # nada enfrente: ni un perchero, ni un mueble, ni una escultura
        for px, py, pz, *_ in self.pedestales:
            q = np.float32([px - x, py - y]); ad, la = float(q @ n[:2]), abs(float(q @ u[:2]))
            if abs(pz - z) < 2 and -0.3 < ad < 2.2 and la < w / 2 + 0.45: return False, ad, "hay una escultura enfrente"
        for cx, cy, cz, cr, q, t, *_ in [] if pie else self.cuadros + [[q["x"], q["y"], q["z"], q.get("rz", 0), q["ancho"] / q["alto"], q["alto"]] for q in self.an.get("espejo", [])]:      # ni un cuadro ni otro espejo ahí mismo
            if abs((cr - rz + 180) % 360 - 180) < 20 and math.hypot(cx - x, cy - y) < (q * t + w) / 2 + 0.12 and abs(cz - z) < (t + h) / 2 + 0.05: return False, 0, f"se encima con lo que cuelga en {cx}, {cy}, {cz}"
        if libre < 1.15: return False, libre, f"sólo quedan {libre:.2f} m enfrente"
        for q in [] if pie else self.an.get("apagador", []) + self.an.get("mando", []):
            if abs((q.get("rz", 0) - rz + 180) % 360 - 180) < 20 and abs(float(np.float32([q["x"] - x, q["y"] - y]) @ u[:2])) < w / 2 + 0.16 and abs(float(np.float32([q["x"] - x, q["y"] - y]) @ n[:2])) < 0.15 and abs(q["z"] - z) < h / 2 + 0.1: return False, 0, "ahí hay un apagador"
        return True, libre, ""

    def busca(self, cerca, w, h, R=3.5, abajo=0.12, cuantos=6):
        cx, cy, cz = cerca; G = np.array([(x, y) for x in np.arange(cx - R, cx + R + 0.01, 0.2) for y in np.arange(cy - R, cy + R + 0.01, 0.2)]); sal = {}
        for g in range(0, 360, 90):
            a = math.radians(g); n = np.float32([-math.sin(a), math.cos(a), 0]); o = np.column_stack([G, np.full(len(G), cz + 1.25)]); d, p = self.rayo(o, -n, 6.0)
            for (x, y, _), t, q in zip(o - n * d[:, None], d, p):
                if q < 0 or t > 5.9 or not self.muro[self.q[q]]: continue
                k = (round(float(x), 2), round(float(y), 2), g)
                if k in sal: continue
                piso = cz + 1.25 - float(self.rayo((x + n[0] * 0.7, y + n[1] * 0.7, cz + 1.25), (0, 0, -1), 4.0)[0][0]); si, libre, _ = self.cabe(x, y, piso + abajo + h / 2, g, w, h)
                if si and abs(piso - cz) < 0.35: sal[k] = (math.hypot(x - cx, y - cy) - min(libre, 4) * 0.35, libre, round(piso, 3))
        van = []
        for k, v in sorted(sal.items(), key=lambda q: q[1]):
            if all(math.hypot(k[0] - b[0], k[1] - b[1]) > 0.7 or b[2] != k[2] for b, _ in van): van.append((k, v))
            if len(van) >= cuantos: break
        return van


def de_aqui():
    """Los espejos de data/mundo.json, con sus medidas: [(modelo, e)]."""
    tipo = {p["id"]: p["tipo"] for p in json.loads((RAIZ / "web/mundo/datos/plano.json").read_text("utf-8"))["piezas"]}
    return [(m if m not in tipo else tipo[m], e) for e in json.loads((RAIZ / "data/mundo.json").read_text("utf-8")).get("espejos", []) for m in ([e["en"]] if isinstance(e["en"], str) else e["en"]) if not m.startswith("casa")]


if __name__ == "__main__":
    if sys.argv[1:] == ["revisa"]:
        casas, mal = {}, 0
        for m, e in de_aqui():
            L = casas.setdefault(m, None) or casas.__setitem__(m, Lugar(m)) or casas[m]; s = -1 if m == "villa_b" else 1
            si, libre, por = L.cabe(e["x"] * s, e["y"], e["z"], e["rz"] * s, e["ancho"], e["alto"], e.get("pie", False))
            mal += not si
            print(("✓" if si else "✗"), m, e["x"], e["y"], e["z"], f"{libre:.1f} m enfrente", por)
        sys.exit(1 if mal else 0)
    modelo, cerca = sys.argv[1], tuple(map(float, sys.argv[2].split(","))); w, h = map(float, (sys.argv[3] if len(sys.argv) > 3 else "0.8x1.95").split("x"))
    for (x, y, g), (_, libre, piso) in Lugar(modelo).busca(cerca, w, h, cuantos=int(sys.argv[4]) if len(sys.argv) > 4 else 6):
        print(f"x {x:7.2f}  y {y:7.2f}  piso {piso:6.2f}  rz {g:4d}  libre {libre:4.1f} m")
