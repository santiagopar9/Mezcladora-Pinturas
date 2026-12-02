# -*- coding: utf-8 -*-
"""
pieza_h_01_cubierta_inferior.py  -  Cubierta inferior: aloja el SG90 de la barra, guia la barra con 2 rieles y sostiene el ducto.

PIEZA : H-01 cubierta_inferior   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje de la maquina, z=0 en la cara de abajo. Marco girado 270 grados en el ensamble.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Plana.
VOLUMEN ESPERADO: 14101.3 mm3 por CadQuery (B-rep) y 14101.4 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[11.30, 70.00] y[-10.00, 42.00] z[0.00, 10.50]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_h_01_cubierta_inferior.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "H-01_cubierta_inferior"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 5.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 11.3, 70.0, -10.0, 42.0)]]},
 {'a0': -1.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('r', 42.8, 55.2, 6.8999999999999995, 29.7)]]},
 {'a0': -1.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 49.0, 4.450000000000001, 0.9)], [('c', 49.0, 32.15, 0.9)]]},
 {'a0': -1.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 15.5, 0, 4.9)]]},
 {'a0': 5.0, 'a1': 10.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 19.0, 37.0, -9.5, -6.25)]]},
 {'a0': 5.0, 'a1': 10.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 19.0, 37.0, 6.25, 9.5)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (11.299999999999997, -10.0, 0.0, 70.0, 42.0, 5.0), 'primera': True, 'vol': 15262.0, 'vol_prev': 0.0},
 {'bbox': (11.299999999999997, -10.0, 0.0, 70.0, 42.0, 5.0), 'primera': False, 'vol': 13848.399999999998, 'vol_prev': 15262.0},
 {'bbox': (11.299999999999997, -10.0, 0.0, 70.0, 42.0, 5.0), 'primera': False, 'vol': 13822.95309950592, 'vol_prev': 13848.399999999998},
 {'bbox': (11.299999999999997, -10.0, 0.0, 70.0, 42.0, 5.0), 'primera': False, 'vol': 13457.762295784301, 'vol_prev': 13822.95309950592},
 {'bbox': (11.299999999999997, -10.0, 0.0, 70.0, 42.0, 10.5), 'primera': False, 'vol': 13779.512295784301, 'vol_prev': 13457.762295784301},
 {'bbox': (11.299999999999997, -10.0, 0.0, 70.0, 42.0, 10.5), 'primera': False, 'vol': 14101.2622957843, 'vol_prev': 13779.512295784301}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 14101.2622957843, 14101.400486517208)
