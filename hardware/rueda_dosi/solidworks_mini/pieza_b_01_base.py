# -*- coding: utf-8 -*-
"""
pieza_b_01_base.py  -  Base 150x150: apoyos del vaso, topes del motor TT, marco de la ESP32, apoyos de la cubierta y agujeros M4.

PIEZA : B-01 base   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro, z=0 en la cara de abajo.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Plana; los apoyos suben desde la placa (imprimir con la placa en la cama).
VOLUMEN ESPERADO: 119996.1 mm3 por CadQuery (B-rep) y 119994.5 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-75.00, 75.00] y[-75.00, 75.00] z[0.00, 36.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_b_01_base.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "B-01_base"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 5.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -75.0, 75.0, -75.0, 75.0)]]},
 {'a0': 5.0,
  'a1': 36.0,
  'ax': 'z',
  'k': 'e',
  'm': 'add',
  'r': [[('c', 12.374368670764582, 12.37436867076458, 3.0)], [('c', -12.37436867076458, 12.374368670764582, 3.0)],
        [('c', -16.444620863753396, -5.985352508199202, 3.0)]]},
 {'a0': 5.0,
  'a1': 22.5,
  'ax': 'z',
  'k': 'e',
  'm': 'add',
  'r': [[('r', -11.0, -6.0, -11.25, -9.25)], [('r', 38.0, 54.0, -11.25, -9.25)], [('r', -8.0, 4.0, 9.25, 11.25)],
        [('r', 38.0, 54.0, 9.25, 11.25)]]},
 {'a0': 5.0, 'a1': 11.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -72.39999999999999, -17.599999999999998, -50.05, -19.95)]]},
 {'a0': 5.0, 'a1': 11.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('r', -70.39999999999999, -19.599999999999998, -48.05, -21.95)]]},
 {'a0': 5.0, 'a1': 25.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 4.0, -64.0, 4.0)], [('c', 34.0, -64.0, 4.0)]]},
 {'a0': -1.0,
  'a1': 6.0,
  'ax': 'z',
  'k': 'e',
  'm': 'cut',
  'r': [[('c', -66.0, -66.0, 2.2)], [('c', -66.0, 66.0, 2.2)], [('c', 66.0, -66.0, 2.2)], [('c', 66.0, 66.0, 2.2)]]},
 {'a0': -1.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', -2.847303808017596e-15, -15.5, 5.9)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 5.0), 'primera': True, 'vol': 112500.0, 'vol_prev': 0.0},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 115129.51305105467, 'vol_prev': 112500.0},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 116844.51305105472, 'vol_prev': 115129.51305105467},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 126741.39305105466, 'vol_prev': 116844.51305105472},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 118786.11305105466, 'vol_prev': 126741.39305105466},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 120846.99783180961, 'vol_prev': 118786.11305105466},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 120542.89166294206, 'vol_prev': 120846.99783180961},
 {'bbox': (-75.0, -75.0, 0.0, 75.0, 75.0, 36.0), 'primera': False, 'vol': 119996.09746158475, 'vol_prev': 120542.89166294206}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 119996.09746158475, 119994.50639709328)
