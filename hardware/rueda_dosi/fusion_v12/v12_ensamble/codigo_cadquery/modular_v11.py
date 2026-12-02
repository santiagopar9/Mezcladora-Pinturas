# -*- coding: utf-8 -*-
"""v11: particion de la carcasa en PLACA TRASERA (z <= 0) y ARO (z >= 0) para imprimir cada una apoyada en su cara plana (z = 0 hacia la cama) sin soportes.
Ubicacion: el aro lleva un FALDON de 0,8 mm (se imprime como sus primeras capas) que encaja en una ranura de la placa con holgura 0,15 mm por lado.
Union: los 4 tornillos M3 pasantes de los ojales (que ya sujetan la tapa) + el faldon. Marco local del modulo."""
import math
import cadquery as cq
import maquina_v8 as W
Q, M = W.Q, W.M
caja, cyl = Q.caja, Q.cyl
SK_H, SK_HOL = 0.8, 0.15            # altura del faldon y holgura de la ranura

def partir_carcasa(c):
    aro0 = c.intersect(caja(-200, 200, -200, 200, 0.0, 60.0))
    placa0 = c.intersect(caja(-200, 200, -200, 200, -60.0, 0.0))
    # huella del faldon: aro en z 0..0.5, sin ojales, sin pie, sin bloque G_in ni orejetas
    slab = aro0.intersect(caja(-200, 200, -200, 200, 0.0, 0.5))
    for (x, y) in Q.lug_pos(M.G):
        slab = slab.cut(cyl(4.9, -1, 2, x, y))
    slab = slab.cut(caja(W.FOOT_X0 - 1.5, W.FOOT_X1 + 1.5, W.FOOT_Y0 - 1.5, W.FOOT_Y1 + 1.5, -1, 2))
    slab = slab.cut(caja(-16.0, 16.0, -(M.R_O + 23.0), -(M.R_O + 1.0), -1, 2))       # bloque G_in + conducto (zona de sensores): sin faldon
    # el faldon solo en la corona del aro y las paredes de tolva (y < 0 queda fuera por el recorte anterior)
    sk = slab.translate((0, 0, -SK_H)).union(slab.translate((0, 0, -SK_H + 0.4))).union(slab.translate((0, 0, -0.1)))
    sk = sk.intersect(caja(-200, 200, -200, 200, -SK_H, 0.0))                          # prisma z -0,8..0 con la huella
    # barra de union en el extremo abierto de la tolva (z 0..1,6, 2 mm): une las dos mitades del aro (el canal central las separa) en UNA sola pieza
    # y fija el ancho del canal por geometria impresa, no por la ranura de la placa. Queda por debajo de la tapa y fuera de la zona de carga.
    xh = W.HOP_HALF + 2.0
    yt = M.R_O + M.HOP_H
    barra = caja(-xh, xh, yt - 2.0, yt, 0.0, 1.6)
    aro = aro0.union(barra).union(sk)
    # ranura de la placa: huella desplazada +-0,15 (aprox. de offset con 8 copias) y 0,8 + 0,1 de profundidad
    ran = sk
    for k in range(8):
        a = math.radians(45 * k)
        ran = ran.union(sk.translate((SK_HOL * math.cos(a), SK_HOL * math.sin(a), 0)))
    ran = ran.translate((0, 0, 0.0)).union(ran.translate((0, 0, 0.1)))
    placa = placa0.cut(ran)
    return placa, aro

if __name__ == "__main__":
    c = W.carcasa7()
    pl, ar = partir_carcasa(c)
    for n, s in (("placa", pl), ("aro", ar), ("original", c)):
        bb = s.val().BoundingBox()
        print(n, round(s.val().Volume(), 1), len(s.val().Solids()), [round(v, 1) for v in (bb.zmin, bb.zmax)])
    print("interseccion placa-aro", round(pl.val().intersect(ar.val()).Volume(), 4), "volumen perdido", round(c.val().Volume() - pl.val().Volume() - ar.val().Volume() + 0, 2))
