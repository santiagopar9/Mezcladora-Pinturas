# -*- coding: utf-8 -*-
"""
pieza_r_05_tolva.py  -  Tolva: asiento del tubo D16, cono D12->D7 (deja pasar una pepita), hueco del aspa, ranura de la compuerta y mensula del SG90.

PIEZA : R-05 tolva   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro de la rueda; asienta sobre el aro (cara de abajo en z=R_W-6). Mensula en z = Z_E..Z_E+3 hacia +Y.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir invertida (mensula sobre la cama) o con soportes solo bajo la mensula.
VOLUMEN ESPERADO: 10188.4 mm3 por CadQuery (B-rep) y 10193.3 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-20.00, 16.00] y[-12.00, 42.00] z[39.64, 69.25]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_r_05_tolva.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "R-05_tolva"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 32.25, 'a1': 62.25, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -16.0, 16.0, -12.0, 7.5)]]},
 {'a0': -13.0, 'a1': 8.5, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 42.75)]]},
 {'a0': -13.0, 'a1': 8.5, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 14.638462134338628, 40.21884416963688, 13.600000000000001)]]},
 {'a0': 54.25, 'a1': 63.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 8.15)]]},
 {'a0': 52.25, 'a1': 54.75, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 6.0)]]},
 {'k': 'rev', 'm': 'cut', 'pts': [(0, 46.25), (3.5, 46.25), (6.0, 52.25), (0, 52.25)]},
 {'a0': 37.25, 'a1': 46.75, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 3.5)]]},
 {'a0': 32.25, 'a1': 63.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', -11.5, -9.0, 1.6)], [('c', -11.5, 0.0, 1.6)]]},
 {'a0': 66.25, 'a1': 69.25, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -20.0, 12.0, 7.5, 42.0)]]},
 {'a0': 56.25, 'a1': 66.25, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -2.0, 12.0, 7.5, 11.5)]]},
 {'a0': 54.25, 'a1': 70.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 8.3)]]},
 {'a0': 65.25, 'a1': 70.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('r', -15.7, -3.3, 13.3, 36.1)]]},
 {'a0': 65.25, 'a1': 70.25, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', -9.5, 10.85, 0.9)], [('c', -9.5, 38.55, 0.9)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-16.0, -12.0, 32.25, 16.0, 7.5, 62.25), 'primera': True, 'vol': 18720.0, 'vol_prev': 0.0},
 {'bbox': (-16.0, -12.0, 39.64293758035598, 16.0, 7.5, 62.25), 'primera': False, 'vol': 12804.57245169947, 'vol_prev': 18720.0},
 {'bbox': (-16.0, -12.0, 39.64293758035598, 16.000000000000007, 7.5, 62.25),
  'primera': False,
  'vol': 10027.825553735136,
  'vol_prev': 12804.57245169947},
 {'bbox': (-16.0, -12.0, 39.64293758035598, 16.000000000000007, 7.500000000000001, 62.25),
  'primera': False,
  'vol': 8380.74208490159,
  'vol_prev': 10027.825553735136},
 {'bbox': (-16.0, -12.0, 39.64293758035598, 16.000000000000007, 7.500000000000001, 62.25),
  'primera': False,
  'vol': 8154.5474138431255,
  'vol_prev': 8380.74208490159},
 {'bbox': (-16.0, -12.0000001, 39.64293758035598, 16.00000010000001, 7.5000001, 62.25),
  'primera': False,
  'vol': 7727.07801686289,
  'vol_prev': 8154.5474138431255},
 {'bbox': (-16.0000001, -12.0000001, 39.642937480355975, 16.00000010000001, 7.5000001, 62.25),
  'primera': False,
  'vol': 7617.709140117334,
  'vol_prev': 7727.07801686289},
 {'bbox': (-16.0000001, -12.0000001, 39.642937480355975, 16.00000010000001, 7.5000001, 62.2500001),
  'primera': False,
  'vol': 7278.532452895708,
  'vol_prev': 7617.709140117334},
 {'bbox': (-20.0, -12.0000001, 39.642937480355975, 16.00000010000001, 42.0, 69.25),
  'primera': False,
  'vol': 10590.515209970143,
  'vol_prev': 7278.532452895708},
 {'bbox': (-20.0, -12.0000001, 39.642937480355975, 16.00000010000001, 42.0, 69.25),
  'primera': False,
  'vol': 11150.512331207558,
  'vol_prev': 10590.515209970143},
 {'bbox': (-20.0, -12.0000001, 39.642937480355975, 16.00000010000001, 42.0, 69.25),
  'primera': False,
  'vol': 11051.81833960655,
  'vol_prev': 11150.512331207558},
 {'bbox': (-20.0, -12.0000001, 39.642937480355975, 16.00000010000001, 42.0, 69.25),
  'primera': False,
  'vol': 10203.650862754956,
  'vol_prev': 11051.81833960655},
 {'bbox': (-20.0, -12.0000001, 39.642937480355975, 16.00000010000001, 42.0, 69.25),
  'primera': False,
  'vol': 10188.379782150301,
  'vol_prev': 10203.650862754956}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 10188.379782150301, 10193.280822960038)
