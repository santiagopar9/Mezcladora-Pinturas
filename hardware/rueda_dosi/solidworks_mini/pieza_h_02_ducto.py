# -*- coding: utf-8 -*-
"""
pieza_h_02_ducto.py  -  Ducto D9.8/D6 que baja del vaso al vaso comercial.

PIEZA : H-02 ducto   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje del ducto, z=0 abajo.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Imprimir vertical.
VOLUMEN ESPERADO: 2428.5 mm3 por CadQuery (B-rep) y 2427.5 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-4.90, 4.90] y[-4.90, 4.90] z[0.00, 51.50]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_h_02_ducto.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "H-02_ducto"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 51.5, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 4.9)]]},
 {'a0': 0.0, 'a1': 51.5, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 3.0)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-4.9, -4.9, 0.0, 4.9, 4.9, 51.5), 'primera': True, 'vol': 3884.626440053584, 'vol_prev': 0.0},
 {'bbox': (-4.9, -4.9, 0.0, 4.9, 4.9, 51.5), 'primera': False, 'vol': 2428.4982451147143, 'vol_prev': 3884.626440053584}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 2428.4982451147143, 2427.491890152217)
