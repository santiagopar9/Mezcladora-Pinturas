# Mezcladora-Pinturas (Ecomoda)

Sistema de mezcla de pinturas: dosifica tres pigmentos (rojo, verde, azul) por tandas de pepitas con ruedas
dosificadoras y mezcla en un vaso con un motor DC, controlado por un microcontrolador ESP32 y una maquina de estados.
Practica 6 de Digitales y Laboratorio, Ingenieria Mecatronica, Universidad Militar Nueva Granada (2026-II).

## Estructura

```
simulacion/   Proyecto Ecomoda: requerimientos, logica (FSM), electronica y pruebas
hardware/     CAD de todas las versiones (rueda_dosi v1 a v12), STL listos para imprimir (STL_mezcladora_v12),
              ensamble v11, vistas CAD v12b, renders v7
firmware/     codigo_mezcladora (Arduino/ESP32)
docs/         manual de ensamble v12 y guia de programacion y simulacion v12
```

## Version actual

La version vigente es la **v12**: STL en `hardware/STL_mezcladora_v12`, manual en `docs/manuales/Manual_ensamble_mezcladora_v12.pdf`
y ensamble en `hardware/rueda_dosi/fusion_v12`. Las versiones anteriores se conservan como historial en `hardware/rueda_dosi`.

## Impresion 3D

Piezas impresas de la v12: `tapa_mezclador` y `vaso_mezclador`
(lista en `hardware/STL_mezcladora_v12/STL_mezcladora_v12/00_impresion_orientados/piezas_impresas_v12.csv`).

## Estado

- [x] CAD v12 y STL
- [x] Manual de ensamble v12
- [x] Simulacion del proyecto
- [ ] Firmware consolidado para la v12 (hoy hay versiones por maquina en `hardware/rueda_dosi/maquina_v2` a `v4`)

## Licencia

Codigo: MIT (`LICENSE`). Hardware y documentacion: CC BY-SA 4.0 (`LICENSE-HARDWARE.md`).

Autor: santiagopar9.
