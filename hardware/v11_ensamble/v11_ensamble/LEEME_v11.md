# Mezcladora de pinturas - ensamble v11 (rediseno tras la prueba impresa)

Estado: GEOMETRIA verificada en CAD (CadQuery/OpenCascade). Funcion fisica PENDIENTE de imprimir y probar. No es "listo para imprimir" sin las pruebas de la seccion 6.

## 1. Que cambio frente a v10 (los 5 puntos del brief)
1. Iman: bolsillo Ø12,25 (antes 12,15) y 2,2 mm de profundo (antes 2,0). El iman de 2,0 queda hundido 0,2 mm (con 1,5 mm queda 0,7). Pared al alveolo 1,35 mm. Entrehierro al Hall: 1,5 -> 1,7 mm (a calibrar).
2. Motor 28BYJ-48: las ranuras de las orejas en el collar eran de 1,5 mm de profundidad y las orejas chocaban con la pared al presionar el motor (el CAD v10 solo comprobaba la posicion final). Ahora son de TODA la altura (8,6 mm de ancho). Agujeros de oreja oblongos (4,4 x 6,4: +-1 mm en la separacion de 35 mm) con tornillo pasante y tuerca hexagonal hundida en la cara delantera de la placa. Barrido de insercion (26 pasos de 1 mm): v10 choca en 9 pasos (14,4 mm3), v11 0 mm3. IMPORTANTE: mide con calibre la separacion real de los agujeros de tus motores y el desfase del eje (8 mm); si difieren de 35/8 mm avisame.
3. Canaleta -> embudo -> mezclador. Hallazgo: la canaleta estaba 3,55 mm fuera del eje del puerto (tangencial). Corregido desplazando cada modulo H_RING/2 en la tangente. Union nueva:
   - Arriba: el conducto de la carcasa se alarga 5 mm (macho de 8 mm bajo el bloque G_in); la canaleta tiene un manguito hembra (holgura 0,2) con repisa de tope, mas dos orejas traseras atornilladas (M3x8 + tuerca) a dos orejetas de la carcasa. Alivio de 1 mm a 45 grados en la repisa (la prueba de pepitas detecto un roce de 0,1 mm).
   - Abajo: extremo cortado en horizontal sobre el eje del embudo, 0,3 mm sobre su borde, brida con 2 orejas diagonales atornilladas (M3x10 + tuerca cautiva lateral) a 2 pilares de la tapa del mezclador (diagonales a los haces G_out). La canaleta ya no se corta contra la tapa.
   - Altura total: +7 mm (277,96 mm desde el suelo; limite 310).
4. Modularizacion: la carcasa se parte en PLACA TRASERA (z<=0) y ARO (z>=0); cada una se imprime sobre su cara plana z=0 sin soportes grandes. El aro lleva un faldon de 0,8 mm que encaja en una ranura de la placa (holgura 0,15) y una barra de 2 mm en el extremo abierto de la tolva que lo mantiene en una sola pieza. Se unen con los 4 tornillos pasantes de los ojales (los mismos que sujetan la tapa). Voladizo (area de caras inferiores >45 grados fuera de la cama): carcasa v10 6009 mm2 -> aro + placa 2796 mm2 (1626 + 1170), con mucha mas area de contacto.
5. Tornilleria pasante M3: d_M3_pasa 3,2 -> 3,4. Convertidos de rosca en PLA a pasante + tuerca + arandela: ojales de la tapa (tuerca hundida atras), orejas del motor, bosses de la cubierta trasera (tuerca cautiva en ranura lateral, M3x30), patas-cubierta inferior (M3x20, tuerca arriba), y las dos uniones nuevas de la canaleta. Ver bom_v11.csv. EXCEPCION: los 2 tornillos M2 de la placa del KY-003 siguen autorroscantes en PLA (M2, no M3).

## 2. Resultados de verificacion (CAD)
- Choques estaticos del ensamble (60 piezas): 0.
- Barrido de 360 grados de la rueda (240 poses de 1,5 grados): 0 interferencias; holguras minimas rueda-carcasa 0,25, rueda-tapa 0,30, iman-placa 0,5, iman-chip Hall 1,7 mm.
- Insercion del motor: 0 mm3 de interseccion en todo el recorrido.
- Pepitas (esfera Ø4,01 por tolva, arco, conducto, manguito, canaleta, caida al embudo y tubo del puerto): tolva 711 pruebas, arco (primera corrida) y descarga/canaleta/embudo 12 345 pruebas: 0 choques; holgura minima 0,125 mm (igual que v9.1). Es barrido geometrico, NO simulacion de caida ni atascos. La barra del aro resta 2 mm de la altura util de la tolva.
- Acceso a tornillos (herramienta Ø8 x 35): libres los de bosses, canaleta y 2 de 4 ojales de tapa por modulo; los otros 2 ojales rozan la cubierta del modulo vecino (13 mm3): con herramienta Ø8 x 25 o un destornillador de vastago Ø6 quedan libres. Las orejas del motor se atornillan ANTES de cerrar la cubierta trasera.
- Masa total 808,8 g; masa impresa 247,5 g (con 40 % de relleno efectivo, supuesto).

## 3. Orden de montaje de un modulo
1. Poner tuercas en los hexagonos de la placa trasera (orejas del motor en la cara delantera; ojales en la cara trasera) y en las orejetas de la canaleta.
2. Presionar el motor por detras (las orejas entran por las ranuras) y atornillar M3x6 con arandela.
3. Unir aro y placa (faldon en su ranura); poner rueda con el iman en su bolsillo; tapa y 4 tornillos M3x14.
4. Cubierta trasera: tuercas en las ranuras de las 4 bosses, tornillos M3x30 desde afuera.
5. Canaleta: manguito sobre el conducto, M3x8 por las orejas; abajo apoyar la brida en los pilares y M3x10 con tuerca lateral.

## 4. Contenido de la carpeta
- maquina_v11_ensamble_arbol.step: ensamble con arbol de nombres (una pieza por nombre). maquina_v11_ensamble.step: compuesto plano.
- piezas_step/: STEP de cada subpieza en su posicion del ensamble. fabricacion/step: STEP en marco local; fabricacion/stl_impresion: STL orientados; piezas_impresas_v11.csv: orientacion, tamano en cama, voladizo.
- bom_v11.csv: piezas impresas, compradas y tornilleria (tornillos, tuercas, arandelas).
- verificacion/: JSON y logs. corte_junta_v11.png: corte de la union canaleta.
- importar_solidworks_v11.py: NO PROBADO (ver seccion 5).

## 5. SolidWorks
No puedo editar tu .SLDASM existente desde aqui. Ruta fiable: Archivo > Abrir > maquina_v11_ensamble_arbol.step > Opciones > "Importar como ensamblaje" > guardar como .SLDASM. El script pywin32 es un intento automatizado sin probar. Los STEP son solidos sin historial de operaciones (no hay arbol de caracteristicas parametrico).

## 6. Pendiente fisico (no verificado)
Ajuste del iman (pegado/retencion) y comportamiento del Hall con 12 mm y entrehierro 1,7; puenteo del techo del bolsillo del iman al imprimir la rueda con la cara trasera abajo; ajuste del motor real (medir orejas); resistencia de tuercas cautivas y de la barra del aro; tamano de cama (piezas hasta 138 mm en un lado; poste 130 mm de alto); caida real de pepitas y atascos en manguito/embudo; tolerancia del faldon con tu impresora (+-0,15).
