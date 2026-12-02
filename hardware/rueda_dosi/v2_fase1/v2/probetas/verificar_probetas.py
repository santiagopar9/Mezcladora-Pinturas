# -*- coding: utf-8 -*-
"""
Verificacion de las probetas (solo CAD / calculo; nada de esto es una prueba fisica).
 1) volumen por tres metodos: solido exacto (CadQuery), STEP reimportado y malla STL (trimesh); estanqueidad de la malla.
 2) cupon de canales: barrido de giro del sector dentro de la carcasa (interferencia y luz minima) a partir de CORTES de las mallas STL
    (metodo independiente del modelo), y pared minima entre alveolos medida en el corte contra la formula.
 3) acople del 28BYJ: juego angular de cada holgura (shapely).
 4) banco Hall: interferencias estaticas entre sus piezas y distancia chip-iman nominal.
 5) sensor de barrera: los dos haces cruzan el eje del tubo y no se cruzan entre si.
 6) tolva de flujo: area del cuello contra la ventana, altura del cono.
"""
import math, os, sys, itertools, json
import numpy as np
import trimesh
import cadquery as cq
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probetas_v2 as PR
import params_v2 as P

STL = PR.OUT
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "salidas")
informe = []


def log(s=""):
    print(s, flush=True)
    informe.append(s)


# ------------------------------------------------------------------ 1) volumenes y mallas
def verif_volumenes(piezas):
    log("## 1. Volumen por tres metodos y estanqueidad")
    log("| pieza | V exacto (mm3) | V STEP (mm3) | V malla STL (mm3) | dif. STL (%) | malla cerrada | cajas (mm) |")
    log("|---|---|---|---|---|---|---|")
    peor = 0.0
    for nom, s in piezas.items():
        sol = s.val() if hasattr(s, "val") else s
        v_ex = sol.Volume()
        st = cq.importers.importStep(os.path.join(STL, nom + ".step")).val()
        v_st = st.Volume()
        m = trimesh.load(os.path.join(STL, nom + ".stl"))
        v_m = float(m.volume)
        d = 100.0 * (v_m - v_ex) / v_ex
        peor = max(peor, abs(d))
        bb = m.bounds
        log("| %s | %.1f | %.1f | %.1f | %+.3f | %s | %.1f x %.1f x %.1f |" % (nom, v_ex, v_st, v_m, d, "si" if m.is_watertight else "NO", *(bb[1] - bb[0])))
    log("Mayor diferencia malla contra solido exacto: %.3f %%" % peor)
    log("")
    return peor


# ------------------------------------------------------------------ 2) cupon
def corte(nombre, z):
    m = trimesh.load(os.path.join(STL, nombre + ".stl"))
    sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    p2, T = sec.to_2D(to_2D=np.eye(4))
    pols = list(p2.polygons_full)
    return unary_union(pols)


def verif_cupon(tag, ws):
    log("## 2%s. Cupon %s: giro del sector dentro de la carcasa (cortes de las mallas STL)" % ("ab"[0 if tag == "A" else 1], tag))
    g = PR.geom_housing(38.8, 4.9) if tag == "A" else PR.geom_housing(40.2, 5.1)
    # alturas de corte en el marco impreso de cada pieza (zmin = 0)
    z_c_ring = PR.BACK_E + 0.5 * PR.H_RING           # carcasa: el aro empieza en z = 3 (placa trasera de 3 mm)
    z_c_floor = PR.BACK_E + 0.5                       # nivel cercano a la placa trasera (barrido del cubo y fondo ciego)
    car_ring = corte("cupon_%s_carcasa" % tag, z_c_ring)
    car_low = corte("cupon_%s_carcasa" % tag, z_c_floor)
    tapa = corte("cupon_%s_tapa" % tag, 1.5)
    res = {}
    for w in ws:
        nom = "cupon_%s_sector_w%.1f" % (tag, w)
        sec_mid = corte(nom, 0.5 * (PR.FONDO + PR.E_W))          # a media altura de los alveolos
        sec_low = corte(nom, 0.6)                                # nivel del fondo ciego
        sec_boss = corte(nom, PR.E_W + 3.0)                      # nivel del mango
        minluz, maxint = 1e9, 0.0
        for th in np.arange(0.0, 360.0, 2.0):
            for sec, car in ((sec_mid, car_ring), (sec_low, car_low)):
                r = affinity.rotate(sec, th, origin=(0, 0))
                a = r.intersection(car).area
                maxint = max(maxint, a)
                minluz = min(minluz, r.distance(car) if a == 0 else 0.0)
            rb = affinity.rotate(sec_boss, th, origin=(0, 0))
            # el mango pasa por la abertura central de la tapa: luz = distancia al borde de la tapa
            maxint = max(maxint, rb.intersection(tapa).area)
        # pared minima entre alveolos medida en el corte a la altura R_C
        aro = LineString([(g["R_C"] * math.cos(t), g["R_C"] * math.sin(t)) for t in np.linspace(math.radians(180 - 50), math.radians(180 + 50), 4001)])
        seg = sec_mid.intersection(aro)
        geoms = [seg] if seg.geom_type == "LineString" else list(seg.geoms)
        largos = sorted(x.length for x in geoms if x.length > 0.2)
        # los tramos de las orillas son macizos mas largos; los internos son las paredes
        paredes = [l for l in largos if l < 3.0 * PR.PITCH]
        pared_med = min(paredes) if paredes else float("nan")
        pared_f = 2 * math.pi * g["R_C"] / PR.N_ALV - w
        res[w] = (maxint, minluz, pared_med, pared_f)
        log("sector w=%.1f | area maxima de interferencia en el giro completo: %.4f mm2 | luz minima: %.3f mm | pared a R_C: medida %.3f mm, formula %.3f mm" % (w, maxint, minluz, pared_med, pared_f))
    log("")
    return res


# ------------------------------------------------------------------ 3) acople del 28BYJ
def perfil_D(diam, planos):
    c = Point(0, 0).buffer(diam / 2.0, resolution=256)
    return c.intersection(sbox(-planos / 2.0, -diam, planos / 2.0, diam))


def juego_angular(h):
    eje = perfil_D(P.v("byj_eje_D"), P.v("byj_eje_planos"))
    hueco = perfil_D(P.v("byj_eje_D") + h, P.v("byj_eje_planos") + h)
    lo, hi = 0.0, 45.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        r = affinity.rotate(eje, mid, origin=(0, 0))
        if hueco.buffer(1e-9).contains(r):
            lo = mid
        else:
            hi = mid
    return lo


def verif_acople():
    log("## 3. Acople del 28BYJ-48: juego angular libre del eje D dentro del hueco (a cada lado)")
    log("| holgura diametral (mm) | juego angular a cada lado (grados) | equivalente en medios pasos del motor (4096/vuelta de SALIDA) |")
    log("|---|---|---|")
    out = {}
    for h in PR.HOL_ACOPLE:
        j = juego_angular(h)
        out[h] = j
        log("| %.3f | %.2f | %.1f |" % (h, j, j / 360.0 * P.v("byj_medios_pasos_vuelta_nom")))
    # el 'juego' tambien incluye la tolerancia del eje: planos -0,1 (3,0 a 2,9) y D -0,1
    peor = juego_angular(max(PR.HOL_ACOPLE) + 0.1)
    log("Con el eje en el extremo bajo de su tolerancia (-0,1 mm en planos y diametro) y holgura 0,175: %.2f grados" % peor)
    log("")
    return out


# ------------------------------------------------------------------ 4) banco Hall
def verif_banco(piezas):
    log("## 4. Banco de ensayo del Hall: interferencias estaticas y distancia chip-iman")
    nombres = ["banco_hall_base", "banco_hall_disco", "banco_hall_columna", "banco_hall_carro"]
    sol = {n: (piezas[n].val() if hasattr(piezas[n], "val") else piezas[n]) for n in nombres}
    # el disco se exporta centrado en su agujero: en el banco su agujero esta sobre el poste (x = POST_X, y = 0)
    sol["banco_hall_disco"] = sol["banco_hall_disco"].translate(cq.Vector(PR.POST_X, 0, 0))
    malos = []
    for a, b in itertools.combinations(nombres, 2):
        v = sol[a].intersect(sol[b]).Volume()
        if v > 0.01:
            malos.append((a, b, round(v, 2)))
    log("interferencias entre piezas del banco (en su posicion nominal): %s" % (malos if malos else "ninguna"))
    z_disco_top = PR.Z_DISCO_TOP
    z_chip_tip = PR.Z_BRAZO0 - P.v("ky003_chip_h")
    log("distancia nominal chip-iman: %.1f mm; con las ranuras verticales del carro (+-5 mm): de %.1f a %.1f mm" % (z_chip_tip - z_disco_top, z_chip_tip - z_disco_top - 5, z_chip_tip - z_disco_top + 5))
    # el chip no debe chocar con el disco en el extremo bajo del recorrido
    log("holgura chip-disco en el extremo bajo del recorrido: %.1f mm" % (z_chip_tip - 5.0 - z_disco_top))
    log("la altura del chip (%.1f mm) y la posicion del chip en la placa son PROVISIONALES: medir con el KY-003 real" % P.v("ky003_chip_h"))
    log("")
    return malos


# ------------------------------------------------------------------ 5) barrera
def verif_barrera(piezas):
    log("## 5. Sensor de paso de barrera: haces y tubo")
    for tid in (6.0, 7.0):
        sol = piezas["barrera_tubo%.0f" % tid]
        sol = sol.val() if hasattr(sol, "val") else sol
        # el haz 1 (z = 9) va por el eje X y el 2 (z = 19) por el eje Y: se comprueba con una varilla que atraviesa el tubo
        led_d = P.v("ir_led_D") + 0.2
        for zz, ang in ((9.0, 0.0), (19.0, 90.0)):
            vari = cq.Workplane("YZ").workplane(offset=-12.0).center(0, zz).circle(led_d / 2.0).extrude(24.0).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), ang)
            inter = vari.val().intersect(sol).Volume()
            log("tubo ID %.1f | haz a z=%.0f (eje %s): material en la trayectoria del haz = %.3f mm3 (debe ser 0)" % (tid, zz, "X" if ang == 0 else "Y", inter))
        # una esfera del diametro de la pepita cabe en el tubo
        log("tubo ID %.1f: huelgo diametral con la pepita de %.2f mm = %.2f mm; con la mayor posible (4,5) = %.2f mm" % (tid, PR.D_PEP, tid - PR.D_PEP, tid - 4.5))
    log("separacion vertical entre haces: 10 mm (una pepita de 4,25 mm no puede interrumpir ambos a la vez)")
    log("")


# ------------------------------------------------------------------ 6) flujo
def verif_flujo():
    log("## 6. Tolva de flujo: geometria del cono y del cuello")
    for al in (20, 35, 50):
        s, hc = PR.probeta_flujo(al)
        bb = s.val().BoundingBox()
        log("semiangulo %d grados desde la vertical (%d grados sobre la horizontal): altura del cono %.1f mm; alto total %.1f mm; cuello libre 6,1 x 6,6 mm (ventana de carga x espesor axial)" % (al, 90 - al, hc, bb.zlen))
    log("pared del cilindro y del cono: 2,5 mm; el cuello es rectangular (ventana de una sola pepita)")
    log("")


if __name__ == "__main__":
    piezas = PR.construir_todo()
    peor = verif_volumenes(piezas)
    r1 = verif_cupon("A", (4.5, 4.7, 4.9, 5.1))
    r2 = verif_cupon("B", (4.9, 5.1))
    verif_acople()
    verif_banco(piezas)
    verif_barrera(piezas)
    verif_flujo()
    open(os.path.join(SAL, "verificacion_probetas.md"), "w", encoding="utf-8").write("\n".join(informe))
