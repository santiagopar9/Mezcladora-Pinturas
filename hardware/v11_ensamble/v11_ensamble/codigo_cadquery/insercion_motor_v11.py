# -*- coding: utf-8 -*-
"""Barrido de insercion del motor 28BYJ-48 (marco local del modulo): el motor se desliza en +z desde 25 mm fuera hasta su posicion final.
Comprueba volumen de interseccion con la carcasa en cada paso. v10 solo comprobaba la posicion final."""
import sys, os
sys.path.insert(0, os.getcwd())
import maquina_v8 as W
M = W.M
car = W.carcasa7().val()
mot = M.motor_28byj().val()
res = []
for d in [25 - 1.0 * k for k in range(0, 26)]:      # desplazamiento atras: 25 -> 0
    m = mot.moved(__import__("cadquery").Location(__import__("cadquery").Vector(0, 0, -d)))
    v = car.intersect(m).Volume()
    res.append((round(d, 1), round(v, 3)))
print("max interseccion", max(v for _, v in res), "mm3; pasos con choque:", [d for d, v in res if v > 0.01])
