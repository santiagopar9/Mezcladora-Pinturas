# -*- coding: utf-8 -*-
"""Archivos de fabricacion v9: STL (y STEP) de cada pieza IMPRESA, una vez, en su marco local (modulos) o mundo (resto), mas una
copia ORIENTADA para imprimir (menor voladizo, cara plana en la cama) y la tabla de dimensiones para compararla con la cama.
Estado: GEOMETRIA verificada en CAD; funcion fisica pendiente."""
import os, sys, json, csv
import numpy as np, trimesh, cadquery as cq
from trimesh.transformations import rotation_matrix as R
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import maquina_v8 as W
M = W.M
ps = W.construir7()
OUT = os.path.join(HERE, "fabricacion_v11")
for d in ("stl_modelo", "stl_impresion", "step"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
imp = {}
for l in csv.DictReader(open(os.path.join(HERE, "bom_v11.csv"), encoding="utf-8")):
    if l["tipo"] == "Impresa PLA": imp[l["elemento"]] = int(l["cant"])
loc_R = M.loc_mod(M.AZ[0])[0]

ORI = {"tal_cual": np.eye(4), "X+90": R(np.pi / 2, [1, 0, 0]), "X-90": R(-np.pi / 2, [1, 0, 0]),
       "X180": R(np.pi, [1, 0, 0]), "Y+90": R(np.pi / 2, [0, 1, 0]), "Y-90": R(-np.pi / 2, [0, 1, 0])}
FORZADO = {"carcasa_aro": "tal_cual", "carcasa_placa": "X180"}   # v11: cada mitad apoya su cara plana z = 0 en la cama (aro: faldon z=-0,8; placa: volteada)
def medir(m):
    n, a, c = m.face_normals, m.area_faces, m.triangles_center
    zmin = m.bounds[0][2]
    cama = (c[:, 2] < zmin + 0.05) & (n[:, 2] < -0.99)
    abajo = (n[:, 2] < -np.cos(np.radians(45))) & ~cama
    alto = abajo & (c[:, 2] > zmin + 7.0)
    return dict(voladizo=float(a[abajo].sum()), voladizo_alto=float(a[alto].sum()), cama=float(a[cama].sum()), altura=float(m.extents[2]))

filas = []
for base, cant in sorted(imp.items()):
    cand = [n for n in ps if n == base or n.startswith(base + "_")]
    if not cand: print("SIN PIEZA", base); continue
    n = (base + "_R") if (base + "_R") in cand else sorted(cand)[0]; s = ps[n]
    if n.endswith("_R"): s = s.moved(loc_R.inverse)                           # modulo en su marco local (eje de la rueda = Z)
    bb = s.BoundingBox()
    raw = os.path.join(OUT, "stl_modelo", base + ".stl")
    for tol, ang in ((0.02, 0.1), (0.05, 0.3), (0.01, 0.05), (0.03, 0.2)):          # la teselacion puede dejar aristas abiertas con ciertas tolerancias: se prueba hasta que la malla sea estanca
        cq.exporters.export(cq.Workplane(obj=s), raw, tolerance=tol, angularTolerance=ang)
        if trimesh.load(raw).is_watertight: break
    cq.exporters.export(cq.Workplane(obj=s), os.path.join(OUT, "step", base + ".step"))
    # orientacion de impresion
    m0 = trimesh.load(raw); res = {}
    for k, T in ORI.items():
        m = m0.copy(); m.apply_transform(T); res[k] = medir(m)
    if base in FORZADO: k = FORZADO[base]
    else:
        cmax = max(r["cama"] for r in res.values())
        cand_o = {k_: r for k_, r in res.items() if r["cama"] >= 0.15 * cmax}
        k = min(cand_o, key=lambda q: cand_o[q]["voladizo"] + 5 * cand_o[q]["voladizo_alto"] + 2 * cand_o[q]["altura"])
    m = m0.copy(); m.apply_transform(ORI[k]); b = m.bounds
    m.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2]])
    m.export(os.path.join(OUT, "stl_impresion", base + ".stl"))
    filas.append([base, cant, k, round(m.extents[0], 1), round(m.extents[1], 1), round(m.extents[2], 1), round(res[k]["voladizo"]), round(s.Volume(), 0), s.isValid(), bool(m.is_watertight)])
with open(os.path.join(OUT, "piezas_impresas_v11.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["pieza", "cantidad", "giro_de_impresion", "x_cama_mm", "y_cama_mm", "alto_mm", "voladizo_mm2", "volumen_mm3", "solido_valido", "malla_estanca"]); w.writerows(filas)
for f in filas: print(f)
