# -*- coding: utf-8 -*-
"""
pieza_i_01_barra_compuerta.py  -  Barra de salida con orificio D6: cerrada tapa el paso, abierta (carrera 7 mm) lo libera.

PIEZA : I-01 barra_compuerta   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje de la maquina; z=0 en la cara de abajo de la barra; +X hacia el servo. Marco girado 270 grados en el ensamble.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Plana.
VOLUMEN ESPERADO: 4046.0 mm3 por CadQuery (B-rep) y 4046.1 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[12.40, 60.00] y[-6.00, 27.37] z[0.00, 15.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_i_01_barra_compuerta.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "I-01_barra_compuerta"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 5.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 12.4, 60.0, -6.0, 6.0)]]},
 {'a0': -1.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 22.5, 0, 3.0)]]},
 {'a0': 5.0, 'a1': 15.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 46.5, 57.3, -2.0, 2.0)]]},
 {'a0': 11.5, 'a1': 15.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', 46.5, 57.3, -2.0, 27.3674969975976)]]},
 {'a0': 10.5, 'a1': 16.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('r', 50.8, 54.2, 19.8674969975976, 24.8674969975976)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (12.399999999999999, -6.0, 0.0, 60.0, 6.0, 5.0), 'primera': True, 'vol': 2855.9999999999995, 'vol_prev': 0.0},
 {'bbox': (12.399999999999999, -6.0, 0.0, 60.0, 6.0, 5.0), 'primera': False, 'vol': 2714.6283305884594, 'vol_prev': 2855.9999999999995},
 {'bbox': (12.399999999999999, -6.0, 0.0, 60.0, 6.0, 15.0), 'primera': False, 'vol': 3146.6283305884594, 'vol_prev': 2714.6283305884594},
 {'bbox': (12.399999999999999, -6.0, 0.0, 60.0, 27.3674969975976, 15.0),
  'primera': False,
  'vol': 4105.519717097648,
  'vol_prev': 3146.6283305884594},
 {'bbox': (12.399999999999999, -6.0, 0.0, 60.0, 27.3674969975976, 15.0),
  'primera': False,
  'vol': 4046.019717097647,
  'vol_prev': 4105.519717097648}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 4046.019717097647, 4046.0783006611155)
