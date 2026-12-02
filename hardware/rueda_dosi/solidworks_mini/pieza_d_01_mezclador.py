# -*- coding: utf-8 -*-
"""
pieza_d_01_mezclador.py  -  Cubo D8 con bolsillo en D para el eje del motor TT y 2 aspas cruzadas.

PIEZA : D-01 mezclador   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje, z=0 en la cara de abajo del cubo.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir con el cubo plano; aspas de 3 mm.
VOLUMEN ESPERADO: 3832.6 mm3 por CadQuery (B-rep) y 3832.2 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-17.50, 17.50] y[-17.50, 17.50] z[0.00, 28.50]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_d_01_mezclador.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "D-01_mezclador"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 28.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 4.0)]]},
 {'a0': -1.0,
  'a1': 9.5,
  'ax': 'z',
  'k': 'e',
  'm': 'cut',
  'r': [[('p',
          [(1.95, 0.0), (1.95, 0.54625), (1.95, 1.07151), (1.95, 1.5556), (1.95, 1.9799), (1.5556, 2.32811), (1.07151, 2.58686),
           (0.54625, 2.7462), (0.0, 2.8), (-0.54625, 2.7462), (-1.07151, 2.58686), (-1.5556, 2.32811), (-1.9799, 1.9799),
           (-2.32811, 1.5556), (-2.58686, 1.07151), (-2.7462, 0.54625), (-2.8, 0.0), (-2.7462, -0.54625), (-2.58686, -1.07151),
           (-2.32811, -1.5556), (-1.9799, -1.9799), (-1.5556, -2.32811), (-1.07151, -2.58686), (-0.54625, -2.7462), (-0.0, -2.8),
           (0.54625, -2.7462), (1.07151, -2.58686), (1.5556, -2.32811), (1.95, -1.9799), (1.95, -1.5556), (1.95, -1.07151),
           (1.95, -0.54625)])]]},
 {'a0': 12.5, 'a1': 28.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -17.5, 17.5, -1.5, 1.5)]]},
 {'a0': 12.5, 'a1': 28.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('r', -1.5, 1.5, -17.5, -1.5)], [('r', -1.5, 1.5, 1.5, 17.5)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-4.0, -4.0, 0.0, 4.0, 4.0, 28.5), 'primera': True, 'vol': 1432.5662500369456, 'vol_prev': 0.0},
 {'bbox': (-4.0, -4.0, 0.0, 4.0, 4.0, 28.5), 'primera': False, 'vol': 1222.1861239642956, 'vol_prev': 1432.5662500369456},
 {'bbox': (-17.5, -4.0, 0.0, 17.5, 4.0, 28.5), 'primera': False, 'vol': 2527.3862117322637, 'vol_prev': 1222.1861239642956},
 {'bbox': (-17.5, -17.5, 0.0, 17.5, 17.5, 28.5), 'primera': False, 'vol': 3832.586299500197, 'vol_prev': 2527.3862117322637}]

# Ejes de referencia (nombre, definicion) que usa el ensamble para las uniones concentricas.
EJES = [('EJE', 'z')]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 3832.586299500197, 3832.2343429201387, EJES)
