# -*- coding: utf-8 -*-
"""
pieza_v_01_vaso_comercial.py  -  Vaso comercial SUPUESTO OD70/ID66 (A VERIFICAR).

PIEZA : V-01 vaso_comercial   (comprada (envolvente))
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje, z=0 en el fondo.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: No se imprime (pieza comprada, solo envolvente para el ensamble).
VOLUMEN ESPERADO: 32477.8 mm3 por CadQuery (B-rep) y 32464.3 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-35.00, 35.00] y[-35.00, 35.00] z[0.00, 60.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_v_01_vaso_comercial.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "V-01_vaso_comercial"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 60.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 35.0)]]},
 {'a0': 2.0, 'a1': 61.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 33.0)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-35.0, -35.0, 0.0, 35.0, 35.0, 60.0), 'primera': True, 'vol': 230907.06003884983, 'vol_prev': 0.0},
 {'bbox': (-35.0, -35.0, 0.0, 35.0, 35.0, 60.0), 'primera': False, 'vol': 32477.78485281121, 'vol_prev': 230907.06003884983}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 32477.78485281121, 32464.326255498363)
