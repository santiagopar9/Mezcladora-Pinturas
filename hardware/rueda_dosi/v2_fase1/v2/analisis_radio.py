# -*- coding: utf-8 -*-
"""
Comparacion de radios de rueda (R_C = radio del fondo del alveolo) 36 / 38,8 / 40,2 mm contra los canales 4,5 / 4,7 / 4,9 / 5,1 mm.

Parte A (calculo): pared minima entre alveolos y radio necesario para la pared imprimible (1,2 mm).
Parte B (modelo CAD de referencia, el del proyecto anterior regenerado con el radio impuesto): altura total, interferencias,
        radio exterior del modulo y luces contra los modulos vecinos y el embudo central.
IMPORTANTE: la parte B usa la arquitectura ANTERIOR (sin camaras de retencion) solo para medir el efecto del radio; no es el
ensamble v2.
"""
import sys, os, math, itertools, time, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "legacy"))
import cadquery as cq
import mini_def as D
import build_cq as B
import ens_cq as E
import params_v2 as P

D_DIS = P.v("pep_D_ext")      # 4.25 provisional
W = P.v("canales_cupon")
RC = P.v("radios_comparados")


def parte_A():
    out = []
    out.append("| R_C (mm) | paso en R_C (mm) | " + " | ".join("pared con w=%.1f" % w for w in W) + " |")
    out.append("|---|---|" + "---|" * len(W))
    for R in RC:
        paso = 2 * math.pi * R / P.v("N_alv")
        cel = []
        for w in W:
            pw = P.pared(R, w)
            cel.append("%.3f%s" % (pw, " (ok)" if pw >= P.v("pared_min") - 0.0051 else " (< 1,2)"))
        out.append("| %.1f | %.3f | %s |" % (R, paso, " | ".join(cel)))
    out.append("")
    out.append("Radio R_C minimo para pared de 1,2 mm: " + ", ".join("w=%.1f -> %.2f mm" % (w, P.R_C_para_pared(w)) for w in W))
    out.append("Canal maximo con pared de 1,2 mm: " + ", ".join("R_C=%.1f -> w<=%.3f mm" % (R, 2 * math.pi * R / P.v("N_alv") - P.v("pared_min")) for R in RC))
    return "\n".join(out)


def interferencias(L):
    malos = []
    for (na, a), (nb, b) in itertools.combinations(L, 2):
        ba, bb = a.BoundingBox(), b.BoundingBox()
        if ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin or bb.zmax < ba.zmin:
            continue
        v = a.intersect(b).Volume()
        if v > 0.05:
            malos.append((na, nb, round(v, 2)))
    return malos


def parte_B(R_C, w):
    p = D.params(D_PEP=D_DIS, A_ALV=w, R_C_FORCE=R_C)
    S = {k: B.construir(v) for k, v in B.piezas(p).items()}
    L = E.mundo(p, S)
    zmax = max(s.BoundingBox().zmax for n, s in L)
    # volumen de la rueda y de la carcasa (dos metodos: volumen del solido y volumen por malla)
    vr = S["rueda"].Volume()
    # radio exterior del modulo (placa) y luz entre modulos adyacentes (distancia entre carcasas vecinas)
    r_out = p.R_ARO_E + 1.5
    sep = 2 * p.R_MOD * math.sin(math.radians(60))          # distancia entre ejes de ruedas vecinas
    luz_vec = sep - 2 * r_out
    luz_centro = p.R_MOD - r_out                            # entre el borde de la placa y el eje de la maquina
    ms = interferencias(L)
    return dict(R_C=R_C, w=w, R_W=p.R_W, Z_P=p.Z_P, DIST_P=p.DIST_P, R_ASPA=p.R_ASPA, R_ARO_E=p.R_ARO_E,
                H=zmax, vol_rueda=vr, masa_rueda_g=vr * 1.24e-3, r_out=r_out, luz_vecino=luz_vec, luz_centro=luz_centro,
                R_embudo_boca=p.R_END, interf=ms)


if __name__ == "__main__":
    print("== A. Pared minima entre alveolos ==")
    print(parte_A())
    print()
    print("== B. Efecto en el ensamble de referencia (arquitectura anterior) ==")
    casos = [(36.0, 4.5), (38.8, 4.9), (40.2, 5.1)]
    res = []
    for R_C, w in casos:
        t0 = time.time()
        r = parte_B(R_C, w)
        res.append(r)
        print("R_C=%.1f w=%.1f | R_W=%.2f Z_P=%d dist=%.2f R_aspa=%.2f | placa R=%.2f | luz vecino=%.2f luz centro=%.2f | altura=%.1f | rueda %.0f mm3 (%.1f g PLA) | interf=%d (%.0f s)"
              % (r["R_C"], r["w"], r["R_W"], r["Z_P"], r["DIST_P"], r["R_ASPA"], r["r_out"], r["luz_vecino"], r["luz_centro"], r["H"], r["vol_rueda"], r["masa_rueda_g"], len(r["interf"]), time.time() - t0))
        for m in r["interf"]:
            print("   INTERF", m)
    json.dump([{k: v for k, v in r.items()} for r in res], open("salidas/comparacion_radio.json", "w"), indent=1)
