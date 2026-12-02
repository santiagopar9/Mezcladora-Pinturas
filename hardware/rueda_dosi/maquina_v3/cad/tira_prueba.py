# -*- coding: utf-8 -*-
# K_tira_prueba: pieza de prueba para imprimir ANTES que la maquina (10 min de impresion aprox.).
#  - Fila de bolsillos de la corredera: D4.2, 4.3, 4.4, 4.5, 4.6, rectos, en una barra de 4.4 mm (igual que F_corredera). Sirve para ver cual bolsillo recibe UNA pepita de 4.05 mm
#    sin apretarla y sin dejar que entre una segunda.
#  - Tres tubos de 18 mm de alto con D4.8, 5.0 y 5.2 (el tubo de fila E2/E3 y el del sensor G son D5.0): una fila
#    de pepitas debe bajar sola por el tubo, sin trabarse.
# Numeros grabados: 42 = 4.2 mm, etc.
import os
import cadquery as cq

E = 4.4                     # espesor de la corredera v3
DIAMS = [4.2, 4.3, 4.4, 4.5, 4.6]
PASO = 11.0
D_CH, H_CH = 6.5, 1.0


def tira():
    largo = PASO * len(DIAMS) + 4
    t = cq.Workplane("XY").box(largo, 16, E, centered=(False, True, False))
    for i, dm in enumerate(DIAMS):
        x = 2 + PASO / 2 + i * PASO
        t = t.cut(cq.Workplane("XY").circle(dm / 2).extrude(E + 2).translate((x, -2, -1)))
        rotulo = cq.Workplane("XY").text("%d" % round(dm * 10), 3.5, -0.6, combine=False).translate((x, 5, E))
        t = t.cut(rotulo)
    # tubos del sensor
    for i, dm in enumerate([4.8, 5.0, 5.2]):
        x = 8 + i * 18
        tubo = cq.Workplane("XY").circle(5.5).extrude(18).translate((x, 22, 0)).cut(
            cq.Workplane("XY").circle(dm / 2).extrude(20).translate((x, 22, -1)))
        base = cq.Workplane("XY").box(16, 8, 2, centered=(True, False, False)).translate((x, 8, 0))
        t = t.union(tubo).union(base)
        t = t.cut(cq.Workplane("XY").text("%d" % round(dm * 10), 3.0, -0.6, combine=False).translate((x, 12, 2)))
    return t


if __name__ == "__main__":
    os.makedirs("out_maquina_v3", exist_ok=True)
    p = tira()
    bb = p.val().BoundingBox()
    print("K_tira_prueba: %.1f x %.1f x %.1f mm, volumen %.0f mm3" % (bb.xlen, bb.ylen, bb.zlen, p.val().Volume()))
    cq.exporters.export(p, "out_maquina_v3/K_tira_prueba.stl", tolerance=0.01, angularTolerance=0.1)
