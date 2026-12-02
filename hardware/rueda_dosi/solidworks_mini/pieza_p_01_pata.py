# -*- coding: utf-8 -*-
"""
pieza_p_01_pata.py  -  Pata D8 con paso M4 (x4).

PIEZA : P-01 pata   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje, z=0 en la mesa.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir vertical.
VOLUMEN ESPERADO: 2384.1 mm3 por CadQuery (B-rep) y 2383.1 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-4.00, 4.00] y[-4.00, 4.00] z[0.00, 68.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_p_01_pata.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "P-01_pata"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 68.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 4.0)]]},
 {'a0': 0.0, 'a1': 68.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 2.2)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-4.0, -4.0, 0.0, 4.0, 4.0, 68.0), 'primera': True, 'vol': 3418.0528071056933, 'vol_prev': 0.0},
 {'bbox': (-4.0, -4.0, 0.0, 4.0, 4.0, 68.0), 'primera': False, 'vol': 2384.091832956221, 'vol_prev': 3418.0528071056933}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 2384.091832956221, 2383.103879741936)
