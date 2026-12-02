# -*- coding: utf-8 -*-
"""
pieza_j_01_brazo.py  -  Brazo que cubre el brazo de serie del SG90 y lleva el pasador D3 que mueve la compuerta.

PIEZA : J-01 brazo   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje del servo, cara de abajo en z=0.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Pasador D3: imprimir con el eje del pasador horizontal o usar un pasador de acero.
VOLUMEN ESPERADO: 459.6 mm3 por CadQuery (B-rep) y 459.5 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-5.00, 12.00] y[-5.00, 5.00] z[-5.50, 4.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_j_01_brazo.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "J-01_brazo"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 4.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 5.0)]]},
 {'a0': 0.0, 'a1': 4.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 0.0, 12.0, -4.5, 4.5)]]},
 {'a0': -5.5, 'a1': 0.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 10.0, 0, 1.5)]]},
 {'a0': 2.3, 'a1': 4.5, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 3.7)]]},
 {'a0': 2.3, 'a1': 4.5, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('r', 0.0, 11.5, -3.2, 3.2)]]},
 {'a0': -1.0, 'a1': 5.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 1.2)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-5.0, -5.0, 0.0, 5.0, 5.0, 4.0), 'primera': True, 'vol': 314.15926535897927, 'vol_prev': 0.0},
 {'bbox': (-5.0, -5.0, 0.0, 12.0, 5.0, 4.0), 'primera': False, 'vol': 594.9522233672516, 'vol_prev': 314.15926535897927},
 {'bbox': (-5.0, -5.0, -5.5, 12.0, 5.0, 4.0), 'primera': False, 'vol': 633.8294324554253, 'vol_prev': 594.9522233672516},
 {'bbox': (-5.0, -5.0, -5.5, 12.0, 5.0, 4.0), 'primera': False, 'vol': 560.7151466284299, 'vol_prev': 633.8294324554253},
 {'bbox': (-5.0, -5.0, -5.5, 12.0, 5.0, 4.0), 'primera': False, 'vol': 470.017016431434, 'vol_prev': 560.7151466284299},
 {'bbox': (-5.0, -5.0, -5.5, 12.0, 5.0, 4.0), 'primera': False, 'vol': 459.6120615627447, 'vol_prev': 470.017016431434}]

# Ejes de referencia (nombre, definicion) que usa el ensamble para las uniones concentricas.
EJES = [('EJE', 'z')]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 459.6120615627447, 459.5365606155588, EJES)
