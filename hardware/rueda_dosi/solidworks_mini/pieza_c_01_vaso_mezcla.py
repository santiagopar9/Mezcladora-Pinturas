# -*- coding: utf-8 -*-
"""
pieza_c_01_vaso_mezcla.py  -  Vaso de mezcla D42 con orificio de salida D6 a R15.5.

PIEZA : C-01 vaso_mezcla   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje de la maquina, z=0 en el fondo exterior.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir boca arriba.
VOLUMEN ESPERADO: 8862.4 mm3 por CadQuery (B-rep) y 8858.8 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-21.00, 21.00] y[-21.00, 21.00] z[0.00, 23.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_c_01_vaso_mezcla.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "C-01_vaso_mezcla"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 23.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 21.0)]]},
 {'a0': 3.0, 'a1': 24.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 19.0)]]},
 {'a0': -1.0, 'a1': 4.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 5.0)], [('c', -2.847303808017596e-15, -15.5, 3.0)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-21.0, -21.0, 0.0, 21.0, 21.0, 23.0), 'primera': True, 'vol': 31865.17428536127, 'vol_prev': 0.0},
 {'bbox': (-21.0, -21.0, 0.0, 21.0, 21.0, 23.0), 'primera': False, 'vol': 9182.875326442958, 'vol_prev': 31865.17428536127},
 {'bbox': (-21.0, -21.0, 0.0, 21.0, 21.0, 23.0), 'primera': False, 'vol': 8862.43287577681, 'vol_prev': 9182.875326442958}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 8862.43287577681, 8858.760337275982)
