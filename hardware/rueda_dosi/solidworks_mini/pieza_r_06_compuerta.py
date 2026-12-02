# -*- coding: utf-8 -*-
"""
pieza_r_06_compuerta.py  -  Compuerta: placa de 1.5 mm que corre 9 mm en Y; orejeta con ranura para el pasador del brazo del SG90.

PIEZA : R-06 compuerta   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro de la rueda; cerrada = posicion de dibujo, abierta = +9 mm en Y.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Placa de 1.5 mm: imprimir plana, 0.1 mm de capa.
VOLUMEN ESPERADO: 1128.0 mm3 por CadQuery (B-rep) y 1128.0 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-7.00, 4.80] y[-3.30, 32.00] z[39.00, 46.75]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_r_06_compuerta.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "R-06_compuerta"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 39.0, 'a1': 40.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -7.0, 4.8, -3.3, 32.0)]]},
 {'a0': 40.5, 'a1': 46.75, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -6.0, 4.8, 28.0, 32.0)]]},
 {'a0': 43.25, 'a1': 46.75, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -6.0, 4.8, 20.0, 32.0)]]},
 {'a0': 42.25, 'a1': 47.75, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('r', -2.7174648993250297, 2.4, 23.8, 27.2)]]},
 {'a0': -8.0, 'a1': 5.8, 'ax': 'x', 'k': 'e', 'm': 'cut', 'r': [[('p', [(-3.31, 40.51), (-2.1, 40.51), (-3.31, 39.3)])]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-7.0, -3.299999999999999, 39.0, 4.800000000000001, 32.0, 40.5), 'primera': True, 'vol': 624.81, 'vol_prev': 0.0},
 {'bbox': (-7.0, -3.299999999999999, 39.0, 4.800000000000001, 32.0, 46.75), 'primera': False, 'vol': 894.8100000000001, 'vol_prev': 624.81},
 {'bbox': (-7.0, -3.299999999999999, 39.0, 4.800000000000001, 32.0, 46.75),
  'primera': False,
  'vol': 1197.2099999999998,
  'vol_prev': 894.8100000000001},
 {'bbox': (-7.0, -3.299999999999999, 39.0, 4.800000000000001, 32.0, 46.75),
  'primera': False,
  'vol': 1136.3121676980325,
  'vol_prev': 1197.2099999999998},
 {'bbox': (-7.0, -3.3, 39.0, 4.800000000000002, 32.0, 46.75), 'primera': False, 'vol': 1127.9571776980315, 'vol_prev': 1136.3121676980325}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 1127.9571776980315, 1127.9571776980329)
