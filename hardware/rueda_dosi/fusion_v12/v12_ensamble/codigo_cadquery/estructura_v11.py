# -*- coding: utf-8 -*-
"""Masas, centro de masa, vuelco, flexion de postes, lista de materiales y vistas (frente, lado, planta, isometrica, explotada) de la v7.
Supuestos marcados con (S). Salida: resultado_estructura_v11.json, bom_v11.csv, vistas/*.png"""
import os, sys, json, math, csv
import numpy as np
import cadquery as cq
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maquina_v8 as W
V, M, Q = W.V, W.M, W.Q
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "vistas"), exist_ok=True)
ps = W.construir7()

# ---------------- masas ----------------
RHO_PLA = 1.24e-3      # g/mm3 (dato de proyecto)
RELLENO = 0.40         # (S) factor de masa efectiva impresa (paredes + relleno); a verificar pesando una pieza
RHO_MDF = 0.75e-3      # (S) MDF tipico
RHO_ACR = 1.18e-3      # (S) acrilico
COMPRADO = {           # masa fija en g (S: valores tipicos, NO de hoja de datos salvo indicacion)
    "motor28byj": 35.0, "motor_RB04M022": 40.0, "sg90_cuerpo": 9.0, "sg90_brazo": 1.0, "pasador": 0.2,
    "ky003": 2.0, "iman": 0.5, "vaso_final": 10.0,
}
ELEC = {"elec_esp32": 10.0, "elec_uln_R": 5.0, "elec_uln_G": 5.0, "elec_uln_B": 5.0, "elec_puenteH": 8.0, "elec_regulador": 8.0}
PEPITAS_TOLVA = 6.0    # (S) g por tolva llena (~47 pepitas + ~12 en los alveolos = 59 x 0,10 g); masa de pepita no medida
def masa(n, s):
    b = n.rsplit("_", 1)[0] if n[-2:] in ("_R", "_G", "_B") else n
    if b in COMPRADO: return COMPRADO[b]
    if n in ELEC: return ELEC[n]
    if n == "base": return s.Volume() * RHO_MDF
    if n == "cubierta_inferior": return s.Volume() * RHO_ACR
    return s.Volume() * RHO_PLA * RELLENO
filas = []; Mt = 0.0; C = np.zeros(3)
for n, s in ps.items():
    m = masa(n, s); c = s.Center()
    filas.append((n, m, (c.x, c.y, c.z))); Mt += m; C += m * np.array([c.x, c.y, c.z])
# pepitas en las tolvas llenas, en el centro de cada tolva (aprox: centro de la tapa_tolva)
for col in "RGB":
    c = ps["tapa_tolva_" + col].Center(); Mt += PEPITAS_TOLVA; C += PEPITAS_TOLVA * np.array([c.x, c.y, c.z])
C /= Mt
# patas y base: z>0 sobre la cara superior de la base; el suelo esta a -(BASE_T+FEET_H) (+ 0 de la cubierta inferior entre patas)
z_suelo = -(W.BASE_T + W.FEET_H + W.COVER_T)      # v8: la placa inferior es la que apoya en el suelo
h_cm = C[2] - z_suelo
r = {}
r["masa_total_g"] = round(Mt, 1)
r["cm_mm"] = [round(float(v), 1) for v in C]
r["cm_altura_sobre_suelo_mm"] = round(float(h_cm), 1)
r["patas_mm"] = [[round(x, 1), round(y, 1)] for x, y in W.patas_pos()]
# vuelco: el apoyo es el contorno de la cubierta inferior (placa que toca el suelo). Para cada direccion horizontal se mide la distancia del CM
# al borde del contorno y el angulo de vuelco = atan(distancia / altura del CM); se informa el peor caso.
from shapely.geometry import Point, LineString
out = W.contorno_base()
cm = Point(float(C[0]), float(C[1]))
peor = (1e9, None); dmin = 1e9
for th in range(0, 360, 2):
    ray = LineString([(cm.x, cm.y), (cm.x + 1000 * math.cos(math.radians(th)), cm.y + 1000 * math.sin(math.radians(th)))])
    d = ray.intersection(out.exterior)
    dd = cm.distance(d) if not d.is_empty else 1e9
    ang = math.degrees(math.atan(dd / h_cm))
    if ang < peor[0]: peor = (ang, th)
    dmin = min(dmin, dd)
r["contorno_base_area_mm2"] = round(out.area)
r["angulo_vuelco_peor_grados"] = round(peor[0], 1); r["direccion_peor_vuelco_grados"] = peor[1]
h_f = max(s.BoundingBox().zmax for s in ps.values()) - z_suelo
Wt = Mt / 1000.0 * 9.81
r["fuerza_vuelco_N_en_tope"] = round(Wt * dmin / h_f, 2)
r["peso_N"] = round(Wt, 2)
r["altura_tope_sobre_suelo_mm"] = round(h_f, 1)

# ---------------- flexion del poste (viga en voladizo, seccion hueca) ----------------
# seccion a media altura del poste, muestreada con isInside (rejilla 0,5 mm)
P0 = W.poste7().val()
bb = P0.BoundingBox()
zmid = 0.5 * (bb.zmin + bb.zmax) if False else None
# La altura del poste esta en Y local; cortamos con un plano Y = ymid
ymid = bb.ymin + 0.5 * (bb.ymax - bb.ymin)
ptsx = []; ptsz = []
step = 0.5
x = bb.xmin
while x <= bb.xmax:
    z = bb.zmin
    while z <= bb.zmax:
        if P0.isInside(cq.Vector(x, ymid, z)): ptsx.append(x); ptsz.append(z)
        z += step
    x += step
ptsx = np.array(ptsx); ptsz = np.array(ptsz); dA = step * step
A = len(ptsx) * dA
xc, zc_ = ptsx.mean(), ptsz.mean()
Ixx = float(np.sum((ptsz - zc_) ** 2) * dA)   # flexion con carga en direccion X local (radial)
Izz = float(np.sum((ptsx - xc) ** 2) * dA)    # flexion con carga en direccion Z local (eje de rueda)
r["poste_seccion_mm2"] = round(A, 1); r["poste_I_flex_radial_mm4"] = round(Ixx); r["poste_I_flex_axial_mm4"] = round(Izz)
E_PLA = {"E_bajo_1200MPa": 1200.0, "E_alto_2500MPa": 2500.0}   # (S) PLA impreso, anisotropo
# altura libre: de la cara superior de la base al tope; la tolva es parte del modulo, la rigidez la da el poste (modelo conservador:
# todo el modulo como voladizo de longitud H sobre la seccion del poste, sin aportar la zapata ni la base)
H = max(s.BoundingBox().zmax for s in ps.values())
r["H_voladizo_mm"] = round(H, 1)
for k, E in E_PLA.items():
    for nom, I in (("radial", Ixx), ("axial", Izz)):
        for F in (1.0, 5.0):
            d = F * H ** 3 / (3.0 * E * I)
            r["flecha_%s_%s_F%gN_mm" % (nom, k, F)] = round(d, 2)
# esfuerzo en la raiz del poste: sigma = M c / I
cmax = 0.5 * (bb.xmax - bb.xmin)
M5 = 5.0 * H
r["momento_5N_Nmm"] = round(M5)
r["sigma_raiz_5N_MPa_radial"] = round(M5 * 0.5 * (bb.zmax - bb.zmin) / Ixx, 2)
r["sigma_raiz_5N_MPa_axial"] = round(M5 * cmax / Izz, 2)
r["nota_sigma"] = "PLA impreso: resistencia a traccion tipica 40-60 MPa en XY y menor entre capas (S); usar 10 MPa como limite entre capas"
# union pie-poste: 2 M3 a separacion BOLT_PIE z; momento por 5 N en el tope, repartido en un par con brazo = separacion de tornillos
sep = abs(W.BOLT_PIE[1][1] - W.BOLT_PIE[0][1])
r["union_pie_M3_tension_por_tornillo_5N_N"] = round(M5 / sep / 1.0, 1)
r["union_pie_nota"] = "Conservador: sin aportar el espiga (spigot) ni la zapata; el limite real es el hilo en PLA/tuerca atrapada, NO medido"

# ---------------- BOM ----------------
imp = sorted({n.rsplit("_", 1)[0] if n[-2:] in ("_R", "_G", "_B") else n for n in ps
              if n not in ELEC and not n.startswith(("motor", "sg90_cuerpo", "sg90_brazo", "pasador", "ky003", "iman", "vaso_final", "base", "cubierta_inferior"))})
bom = []
for nom in imp:
    sol = [s for n, s in ps.items() if (n == nom or n.rsplit("_", 1)[0] == nom and n[-2:] in ("_R", "_G", "_B"))]
    q = len(sol); v = sol[0].Volume()
    bom.append(("Impresa PLA", nom, q, round(v), round(v * RHO_PLA * RELLENO, 1)))
bom += [
    ("Comprada", "Motor 28BYJ-48 (+ULN2003)", 3, "", "35 c/u (S)"),
    ("Comprada", "Motor DC RB04M022 6 V", 1, "", "40 (S)"),
    ("Comprada", "Servo SG90", 1, "", "9 (S)"),
    ("Comprada", "Sensor Hall KY-003 (A3141/3144)", 3, "", "2 (S)"),
    ("Comprada", "Iman neodimio Ø12 x 1,5-2,0 (disco; bolsillo Ø12,25 x 2,2)", 3, "", "~1,5 (S)"),
    ("Comprada", "Par LED IR + fototransistor (G_in 6, G_out 6)", 12, "", "dimensiones PENDIENTES"),
    ("Comprada", "ESP32 + puente H + regulador + fuente", 1, "", "(envolventes, tamaños tipicos NO confirmados)"),
    ("Hoja", "Base MDF/acrilico 6 mm, contorno ajustado a la huella (%.0f x %.0f mm, %.0f mm2)" % (W.contorno_base().bounds[2] - W.contorno_base().bounds[0], W.contorno_base().bounds[3] - W.contorno_base().bounds[1], W.contorno_base().area), 1, round(ps["base"].Volume()), round(ps["base"].Volume() * RHO_MDF, 1)),
    ("Hoja", "Cubierta inferior 3 mm (mismo contorno que la base)", 1, round(ps["cubierta_inferior"].Volume()), round(ps["cubierta_inferior"].Volume() * RHO_ACR, 1)),
    ("Comprada", "Tope de goma Ø20 (opcional bajo las patas)", len(W.patas_pos()), "", ""),
]
nl = len(Q.lug_pos(M.G)); npat = len(W.patas_pos())
# v11: TODO pasante (Ø3,4), tuerca M3 + arandela en cada union. Largos calculados con las cotas del CAD (ver LEEME_v11).
tor = [("M3x14 tapa-carcasa (cabeza+arandela arriba; tuerca hundida en la cara trasera de la placa)", 3 * nl),
       ("M3x6 orejas 28BYJ (cabeza+arandela detras de la oreja; tuerca hundida en la cara delantera de la placa)", 6),
       ("M3x8 oreja manguito canaleta - orejeta carcasa (tuerca hundida)", 6),
       ("M3x10 brida canaleta - pilar de la tapa del mezclador (tuerca cautiva lateral)", 6),
       ("M3x30 cubierta trasera - boss (tuerca cautiva lateral)", 3 * len(W.BOSS)),
       ("M3x28 pie-poste (+tuerca)", 3 * len(W.BOLT_PIE)), ("M3x16 zapata-base (+tuerca)", 3 * len(W.ZAP_BOLTS)),
       ("M3x16 tambor-base (+tuerca)", 3), ("M3 abrazaderas RB (long. por confirmar, +tuerca)", 4), ("M3 cuna SG90 (long. por confirmar, +tuerca)", 2),
       ("M3x20 cubierta inferior - pata (pasante por toda la pata, +tuerca)", npat), ("M3x? pata-base (+tuerca)", npat)]
nt = sum(q for _, q in tor)
tor.append(("Tuerca M3 (total) = un tornillo M3 pasante cada una", nt))
tor.append(("Arandela M3 (Ø7) bajo cada cabeza", nt))
tor.append(("M2 x 5 autorroscante en el boss del KY-003 (1 por modulo; ES UNA EXCEPCION: M2 en PLA, no M3; agujero de la placa por confirmar)", 3))
for n, q in tor: bom.append(("Tornillo", n, q, "", ""))
with open(os.path.join(HERE, "bom_v11.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["tipo", "elemento", "cant", "volumen_mm3", "masa_g"]); w.writerows(bom)
r["masa_impresa_total_g"] = round(sum(b[2]*b[4] for b in bom if b[0] == "Impresa PLA"), 1)
r["supuestos"] = {"relleno_masa_efectiva": RELLENO, "pepitas_g_por_tolva": PEPITAS_TOLVA, "densidad_PLA": 1.24}
json.dump(r, open(os.path.join(HERE, "resultado_estructura_v11.json"), "w"), indent=1)
print(json.dumps(r, indent=1))

# ---------------- render ----------------
def color(n):
    if n.startswith(("motor", "sg90_cuerpo")): return (70, 70, 80)
    if n.startswith("elec"): return (30, 110, 60)
    if n == "base": return (190, 160, 110)
    if n == "cubierta_inferior": return (150, 190, 220)
    if n.startswith(("pata",)): return (60, 60, 60)
    if n.startswith(("poste", "carcasa")): return {"R": (200, 80, 80), "G": (80, 170, 90), "B": (80, 110, 200)}.get(n[-1], (180, 180, 180))
    if n.startswith(("tapa_tolva", "tapa_", "cubierta_trasera", "canaleta")): return {"R": (225, 140, 140), "G": (140, 205, 150), "B": (140, 165, 225)}.get(n[-1], (200, 200, 205))
    if n.startswith("rueda"): return (235, 200, 70)
    return (205, 205, 210)
def tess(s, tol=0.4):
    v, t = s.tessellate(tol, 0.3)
    return np.array([[p.x, p.y, p.z] for p in v]), np.array(t)
def vecrot(loc, d):
    t = loc.wrapped.Transformation()
    a = cq.Vector(0, 0, 0).transform(cq.Matrix(t)); b_ = cq.Vector(*d).transform(cq.Matrix(t))
    return (b_.x - a.x, b_.y - a.y, b_.z - a.z)
def render(parts, az_deg, el_deg, fn, W_=1400, Hh=1400, fondo=(255, 255, 255)):
    az, el = math.radians(az_deg), math.radians(el_deg)
    # camara ortografica: eje de vista d (de la camara a la escena)
    d = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])   # direccion hacia la camara
    right = np.array([-math.sin(az), math.cos(az), 0.0]); up = np.cross(d, right)
    tris = []
    for n, (vv, tt) in parts.items():
        c = np.array(color(n), float)
        P = vv[tt]                       # (nt,3,3)
        nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ln = np.linalg.norm(nrm, axis=1); ln[ln == 0] = 1; nrm /= ln[:, None]
        luz = np.array([0.4, -0.6, 0.8]); luz /= np.linalg.norm(luz)
        sh = 0.45 + 0.55 * np.abs(nrm @ luz)
        cam = np.stack([P @ right, P @ up], axis=2)   # (nt,3,2)
        dep = (P @ d).mean(axis=1)
        for i in range(len(P)): tris.append((dep[i], cam[i], c * sh[i]))
    allp = np.concatenate([t[1] for t in tris]); mn, mx = allp.min(0), allp.max(0)
    sc = 0.92 * min(W_ / (mx[0] - mn[0]), Hh / (mx[1] - mn[1]))
    img = Image.new("RGB", (W_, Hh), fondo); dr = ImageDraw.Draw(img)
    tris.sort(key=lambda t: t[0])         # pintor: lejos primero
    ox = W_ / 2 - sc * (mn[0] + mx[0]) / 2; oy = Hh / 2 + sc * (mn[1] + mx[1]) / 2
    for dep_, q, c in tris:
        pts = [(ox + sc * p[0], oy - sc * p[1]) for p in q]
        col = tuple(int(max(0, min(255, v))) for v in c)
        dr.polygon(pts, fill=col, outline=tuple(int(v * 0.6) for v in col))
    img.save(os.path.join(HERE, "vistas", fn)); print("vista", fn)
meshes = {n: tess(s) for n, s in ps.items()}
# camara: az mide desde +X hacia +Y; frente = mira hacia +Y (camara en -Y)
render(meshes, -90, 0, "frente.png"); render(meshes, 0, 0, "lado.png"); render(meshes, -90, 89.9, "planta.png"); render(meshes, -50, 28, "isometrica.png")
# ---- explotada ----
off = {}
for i, az in enumerate(M.AZ):
    loc, zc, drop = M.loc_mod(az); col = "RGB"[i]
    rad = (math.cos(math.radians(az)), math.sin(math.radians(az)), 0.0)
    L = lambda d: vecrot(loc, d)
    base_out = tuple(70.0 * v for v in rad)
    sub = {"carcasa": (0, 0, 0), "poste": (0, 0, 0), "rueda": L((0, 0, 30)), "tapa": L((0, 0, 55)), "tapa_tolva": L((0, 0, 85)),
           "canaleta": L((0, 0, 15)), "cubierta_trasera": L((0, 0, -45)), "motor28byj": L((0, 0, -75)), "ky003": L((0, 0, -60)), "iman": L((0, 0, 30))}
    for k, dd in sub.items():
        off["%s_%s" % (k, col)] = tuple(base_out[j] + dd[j] for j in range(3))
for n in ps:
    if n in off: continue
    if n.startswith("pata"): off[n] = (0, 0, -35)
    elif n == "cubierta_inferior": off[n] = (0, 0, -75)
    elif n.startswith("elec"): off[n] = (0, 0, -55)
    elif n in ("tapa_mezclador",): off[n] = (0, 0, 70)
    elif n in ("paleta",): off[n] = (0, 0, 40)
    elif n == "vaso_mezclador": off[n] = (0, 0, 15)
    elif n in ("compuerta_placa", "sg90_brazo", "pasador"): off[n] = (0, 0, 20)
    elif n.startswith(("sg90", "motor_RB", "abrazadera")): off[n] = (0, 0, 10)
    elif n == "vaso_final": off[n] = (0, 0, -20)
    elif n.startswith("anillo_Gout"): off[n] = (0, 0, 55)
    else: off[n] = (0, 0, 0)
mex = {}
for n, (vv, tt) in meshes.items(): mex[n] = (vv + np.array(off.get(n, (0, 0, 0))), tt)
render(mex, -50, 25, "explotada.png", 1800, 1800)
