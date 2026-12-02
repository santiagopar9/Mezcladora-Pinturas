# -*- coding: utf-8 -*-
"""
pieza_s_01_cubierta_superior.py  -  Disco que sostiene los tres modulos y el embudo.

PIEZA : S-01 cubierta_superior   (impresa)
ORIGEN Y ORIENTACION (para el ensamble): Origen = eje, z=0 en la cara de abajo.
Marco de diseno: Z hacia arriba. En SolidWorks queda X_sw = x, Y_sw = z, Z_sw = -y (la vertical de diseno es el eje Y de SolidWorks).
IMPRESION EN PLA: Plano.
VOLUMEN ESPERADO: 122602.7 mm3 por CadQuery (B-rep) y 122551.9 mm3 por malla (divergencia). Compara con Evaluar > Propiedades fisicas.
CAJA ENVOLVENTE ESPERADA (diseno, mm): x[-114.00, 114.00] y[-114.00, 114.00] z[0.00, 6.00]
Uso: abre SolidWorks en la pantalla de inicio y ejecuta  python pieza_s_01_cubierta_superior.py   (o  exec(open(r'ruta').read())  en IDLE).
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import sw_base

NOMBRE = "S-01_cubierta_superior"
SALIDA = os.path.join(AQUI, "piezas", NOMBRE + ".SLDPRT")

# Operaciones (mm). ax = eje de extrusion de diseno; regiones = lazos (el primero exterior, los demas huecos);
# lazos: ('c',u,v,r) circulo | ('r',u0,u1,v0,v1) rectangulo | ('p',[(u,v),...]) poligono.
OPS = [{'a0': 0.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'add', 'r': [[('c', 0, 0, 114.0)]]},
 {'a0': 0.0, 'a1': 6.0, 'ax': 'z', 'k': 'e', 'm': 'cut', 'r': [[('c', 0, 0, 80.35550374981452)]]},
 {'a0': -1.0,
  'a1': 7.0,
  'ax': 'z',
  'k': 'e',
  'm': 'cut',
  'r': [[('c', -66.0, -66.0, 2.2)], [('c', -66.0, 66.0, 2.2)], [('c', 66.0, -66.0, 2.2)], [('c', 66.0, 66.0, 2.2)]]},
 {'a0': -1.0,
  'a1': 7.0,
  'ax': 'z',
  'k': 'e',
  'm': 'cut',
  'r': [[('c', 6.000000000000005, 91.0, 1.6)], [('c', 6.000000000000006, 101.0, 1.6)],
        [('c', -81.80831174438391, -40.303847577293375, 1.6)], [('c', -90.4685657822283, -45.30384757729338, 1.6)],
        [('c', 75.80831174438389, -50.696152422706675, 1.6)], [('c', 84.46856578222828, -55.696152422706675, 1.6)]]}]

# Volumen/caja esperados tras cada operacion (gemelo CadQuery) para la verificacion en lazo cerrado.
ESPERADO = [{'bbox': (-114.0, -114.0, 0.0, 114.0, 114.0, 6.0), 'primera': True, 'vol': 244968.8287563178, 'vol_prev': 0.0},
 {'bbox': (-114.0, -114.0, 0.0, 114.0, 114.0, 6.0), 'primera': False, 'vol': 123257.11454663324, 'vol_prev': 244968.8287563178},
 {'bbox': (-114.0, -114.0, 0.0, 114.0, 114.0, 6.0), 'primera': False, 'vol': 122892.1871439923, 'vol_prev': 123257.11454663324},
 {'bbox': (-114.0, -114.0, 0.0, 114.0, 114.0, 6.0), 'primera': False, 'vol': 122602.65796503754, 'vol_prev': 122892.1871439923}]

if __name__ == "__main__" or "__file__" not in globals():
    sw_base.construir_pieza(NOMBRE, OPS, ESPERADO, SALIDA, 122602.65796503754, 122551.85216622514)
