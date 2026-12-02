# -*- coding: utf-8 -*-
"""
pieza_g_01_sensor.py  -  Tubo de una pepita D5 con LED IR y fototransistor D3.2 enfrentados.

PIEZA : G-01 sensor   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro de la boca de arriba, eje Z (el vastago sube a la boquilla de la carcasa).
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir vertical.
VOLUMEN ESPERADO: 1031.1 mm3 por CadQuery (B-rep) y 1030.7 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-5.50, 5.50] y[-5.50, 5.50] z[-14.00, 2.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_g_01_sensor.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "G-01_sensor"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': -14.0, 'a1': 0.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 5.5)]]},
 {'a0': 0.0, 'a1': 2.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 3.2)]]},
 {'a0': -15.0, 'a1': 3.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 2.5)]]},
 {'a0': -7.0, 'a1': 7.0, 'ax': 'x', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, -7.700000000000001, 1.6)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-5.5, -5.5, -14.0, 5.5, 5.5, 0.0), 'primera': True, 'vol': 1330.4644887952775, 'vol_prev': 0.0},
 {'bbox': (-5.5, -5.5, -14.0, 5.5, 5.5, 2.0), 'primera': False, 'vol': 1394.8043063407963, 'vol_prev': 1330.4644887952775},
 {'bbox': (-5.5, -5.5, -14.0, 5.5, 5.5, 2.0), 'primera': False, 'vol': 1080.6450409818171, 'vol_prev': 1394.8043063407963},
 {'bbox': (-5.5000001, -5.5000001, -14.0000001, 5.5000001, 5.5000001, 2.0000001),
  'primera': False,
  'vol': 1031.133952604974,
  'vol_prev': 1080.6450409818171}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 1031.133952604974, 1030.7475851736142)
