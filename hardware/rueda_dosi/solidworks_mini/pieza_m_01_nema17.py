# -*- coding: utf-8 -*-
"""
pieza_m_01_nema17.py  -  NEMA 17 (envolvente): cuerpo 42.3x42.3x40, resalte D22 y eje D5 con plano.

PIEZA : M-01 nema17   (comprada (envolvente))
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro de la rueda; el motor sale hacia -Y.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: No se imprime (pieza comprada, solo envolvente para el ensamble).
VOLUMEN ESPERADO: 72738.6 mm3 por CadQuery (B-rep) y 72738.3 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-21.15, 21.15] y[-56.00, 8.00] z[-21.15, 21.15]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_m_01_nema17.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "M-01_nema17"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': -56.0, 'a1': -16.0, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('r', -21.15, 21.15, -21.15, 21.15)]]},
 {'a0': -16.0, 'a1': -14.0, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 11.0)]]},
 {'a0': -16.0,
  'a1': 8.0,
  'ax': 'y',
  'k': 'e',
  'm': 'add',
  'r': [[('p',
          [(2.0, 0.0), (2.0, 0.48773), (2.0, 0.95671), (2.0, 1.38893), (1.76777, 1.76777), (1.38893, 2.07867), (0.95671, 2.3097),
           (0.48773, 2.45196), (0.0, 2.5), (-0.48773, 2.45196), (-0.95671, 2.3097), (-1.38893, 2.07867), (-1.76777, 1.76777),
           (-2.07867, 1.38893), (-2.3097, 0.95671), (-2.45196, 0.48773), (-2.5, 0.0), (-2.45196, -0.48773), (-2.3097, -0.95671),
           (-2.07867, -1.38893), (-1.76777, -1.76777), (-1.38893, -2.07867), (-0.95671, -2.3097), (-0.48773, -2.45196), (-0.0, -2.5),
           (0.48773, -2.45196), (0.95671, -2.3097), (1.38893, -2.07867), (1.76777, -1.76777), (2.0, -1.38893), (2.0, -0.95671),
           (2.0, -0.48773)])]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-21.15, -56.0, -21.15, 21.15, -16.0, 21.15), 'primera': True, 'vol': 71571.59999999998, 'vol_prev': 0.0},
 {'bbox': (-21.15, -56.0, -21.15, 21.15, -14.0, 21.15), 'primera': False, 'vol': 72331.86542216872, 'vol_prev': 71571.59999999998},
 {'bbox': (-21.15, -56.0, -21.15, 21.15, 8.0, 21.15), 'primera': False, 'vol': 72738.64249619072, 'vol_prev': 72331.86542216872}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 72738.64249619072, 72738.32744680425)
