# -*- coding: utf-8 -*-
"""
pieza_r_03_tapa.py  -  Tapa frontal 4 mm (PETG transparente o impresa) con 6 tornillos M3 y ranura de la compuerta.

PIEZA : R-03 tapa   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = centro de la rueda; cara de contacto en y = 3.5, sale hacia +Y.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Plana: imprimir tal cual, sin soportes.
VOLUMEN ESPERADO: 23509.1 mm3 por CadQuery (B-rep) y 23500.3 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-42.75, 42.75] y[3.50, 7.50] z[-42.75, 53.42]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_r_03_tapa.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "R-03_tapa"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 3.5, 'a1': 7.5, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 42.75)]]},
 {'a0': 3.5, 'a1': 7.5, 'ax': 'y', 'k': 'e', 'm': 'add', 'r': [[('c', 14.638462134338628, 40.21884416963688, 13.200000000000001)]]},
 {'a0': 2.5, 'a1': 8.5, 'ax': 'y', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 5.0)], [('c', 14.638462134338628, 40.21884416963688, 1.6)]]},
 {'a0': 2.5,
  'a1': 8.5,
  'ax': 'y',
  'k': 'e',
  'm': 'cut',
  'r': [[('c', 28.814601333351813, 28.81460133335181, 1.6)], [('c', -28.81460133335181, 28.814601333351813, 1.6)],
        [('c', -28.814601333351817, -28.81460133335181, 1.6)], [('c', 28.814601333351806, -28.814601333351817, 1.6)],
        [('c', 40.75, 0.0, 1.6)], [('c', -40.75, 4.990435706525464e-15, 1.6)]]},
 {'a0': -7.3, 'a1': 5.1, 'ax': 'x', 'k': 'e', 'm': 'cut', 'r': [[('r', 2.5, 8.5, 38.85, 40.65)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-42.75, 3.5, -42.75, 42.75, 7.5, 42.75), 'primera': True, 'vol': 22965.827695904787, 'vol_prev': 0.0},
 {'bbox': (-42.75000000000001, 3.5, -42.75000000000001, 42.75000000000001, 7.5, 53.418844169636884),
  'primera': False,
  'vol': 24137.731297665847,
  'vol_prev': 22965.827695904787},
 {'bbox': (-42.75000000000001, 3.5, -42.75000000000001, 42.75000000000001, 7.500000000000001, 53.418844169636884),
  'primera': False,
  'vol': 23791.4021235341,
  'vol_prev': 24137.731297665847},
 {'bbox': (-42.75000000000001, 3.5, -42.75000000000001, 42.75000000000001, 7.500000000000001, 53.418844169636884),
  'primera': False,
  'vol': 23598.382670897554,
  'vol_prev': 23791.4021235341},
 {'bbox': (-42.75000000000001, 3.5, -42.75000000000001, 42.75000000000001, 7.500000000000001, 53.418844169636884),
  'primera': False,
  'vol': 23509.102670897555,
  'vol_prev': 23598.382670897554}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 23509.102670897555, 23500.321412793604)
