# -*- coding: utf-8 -*-
"""
sw_base.py - libreria comun de los scripts de pieza de la mezcladora MINI (SolidWorks 2025, Python + pywin32).

Convenciones
  * Todas las medidas de los scripts estan en MILIMETROS; esta libreria las convierte a METROS (la API de SolidWorks usa metros).
  * Marco de cada pieza = marco "de diseno" (X, Y, Z con Z hacia arriba).  En SolidWorks se guarda con
        X_sw = x ,  Y_sw = z ,  Z_sw = -y       (la vertical de diseno queda como el eje Y de SolidWorks).
  * Planos base por ORDEN en el arbol (no por nombre, porque SolidWorks esta en espanol): 1 = Alzado (Front), 2 = Planta (Top), 3 = Vista lateral (Right).
  * Cada operacion (extrusion / revolucion) se verifica en lazo cerrado: tras crearla se mide el volumen y la caja envolvente reales y se
    comparan con los esperados (calculados con el gemelo CadQuery). Si no coinciden se deshace y se prueba otra variante
    (signo de los ejes del boceto, sentido de la extrusion, sentido del desfase). La variante que funciona queda en sw_cache.json.
"""
import os
import sys
import json
import math
import time

import pythoncom
import win32com.client as w32
from win32com.client import VARIANT

MM = 1.0e-3                                   # mm -> m
AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(AQUI, "sw_cache.json")
PLA_G_CM3 = 1.24                              # densidad tipica del PLA (a verificar con tu filamento)


# ----------------------------------------------------------------------------- utilidades COM
def obtener(obj, nombre, *args):
    """Lee un miembro que puede ser metodo o propiedad segun la version/enlace (ver error RevisionNumber)."""
    v = getattr(obj, nombre)
    # En el enlace tardio: los METODOS llegan como 'method'; las PROPIEDADES (incluidas las que devuelven objetos COM) ya traen el valor.
    if type(v).__name__ == "method":
        return v(*args)
    return v


def nulo():
    """Argumento 'Nothing' para parametros de tipo objeto (Callout, etc.) en enlace tardio."""
    return VARIANT(pythoncom.VT_DISPATCH, None)


def llamar(fn, args, minimo):
    """Llama fn con la lista completa de argumentos; si SolidWorks rechaza la cantidad, prueba con menos (hasta 'minimo')."""
    ultimo = None
    for n in range(len(args), minimo - 1, -1):
        try:
            r = fn(*args[:n])
            return r, n
        except pythoncom.com_error as e:
            ultimo = e
            if e.args and e.args[0] in (-2147352562, -2147352561):      # DISP_E_BADPARAMCOUNT / PARAMNOTOPTIONAL
                continue
            raise
        except TypeError as e:
            ultimo = e
            continue
    raise RuntimeError("ninguna cantidad de argumentos funciono: %r" % (ultimo,))


def conectar():
    sw = w32.Dispatch("SldWorks.Application")
    sw.Visible = True
    try:
        rev = obtener(sw, "RevisionNumber")
    except Exception:
        rev = "?"
    print("SolidWorks conectado, version", rev)
    return sw


def plantilla(sw, tipo):
    """Ruta de la plantilla de pieza (tipo 8) o ensamble (tipo 9) segun las preferencias; si no hay, la busca en disco."""
    ruta = ""
    try:
        ruta = sw.GetUserPreferenceStringValue(tipo)
    except Exception:
        pass
    if ruta and os.path.exists(ruta):
        return ruta
    ext = ".prtdot" if tipo == 8 else ".asmdot"
    base = r"C:\ProgramData\SolidWorks"
    if os.path.isdir(base):
        for raiz, _d, fich in os.walk(base):
            for f in fich:
                if f.lower().endswith(ext) and ("templates" in raiz.lower() or "plantillas" in raiz.lower()):
                    if f.lower() in ("part" + ext, "pieza" + ext, "assembly" + ext, "ensamblaje" + ext, "ensamble" + ext):
                        return os.path.join(raiz, f)
    raise RuntimeError("no encontre la plantilla; define la plantilla predeterminada en Opciones > Ubicaciones de archivos")


def cerrar_todo(sw):
    try:
        sw.CloseAllDocuments(True)
    except Exception:
        pass


# ----------------------------------------------------------------------------- cache de variantes
def _leer_cache():
    try:
        with open(CACHE_PATH, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def _guardar_cache(c):
    try:
        with open(CACHE_PATH, "w") as f:
            json.dump(c, f, indent=1)
    except Exception:
        pass


# ----------------------------------------------------------------------------- pieza
class Pieza:
    """Una pieza de SolidWorks que se construye operacion por operacion con verificacion en lazo cerrado."""

    def __init__(self, sw, nombre):
        self.sw, self.nombre = sw, nombre
        self.cache = _leer_cache()
        self.log = []
        self.model = sw.NewDocument(plantilla(sw, 8), 0, 0, 0)
        if self.model is None:
            raise RuntimeError("NewDocument devolvio None")
        self.sm = self.model.SketchManager
        self.fm = self.model.FeatureManager
        self.ext = self.model.Extension
        self.planos = self._buscar_planos()
        self.vol_prev = 0.0
        # Velocidad: sin relaciones automaticas ni redibujado por cada entidad (los bocetos de la rueda tienen ~800 segmentos).
        for nombre, valor in (("AddToDB", True), ("DisplayWhenAdded", False)):
            try:
                setattr(self.sm, nombre, valor)
            except Exception:
                pass
        try:
            self.sw.CommandInProgress = True
        except Exception:
            pass

    # ---- arbol
    def _buscar_planos(self):
        res = []
        f = obtener(self.model, "FirstFeature")
        while f is not None and len(res) < 3:
            if obtener(f, "GetTypeName2") == "RefPlane":
                res.append(f)
            f = obtener(f, "GetNextFeature")
        if len(res) < 3:
            raise RuntimeError("no encontre los 3 planos base")
        return res                                   # [Alzado(XY_sw), Planta(XZ_sw), Vista lateral(YZ_sw)]

    def _ultimo(self, tipo):
        f = obtener(self.model, "FirstFeature")
        ult = None
        while f is not None:
            if obtener(f, "GetTypeName2") == tipo:
                ult = f
            f = obtener(f, "GetNextFeature")
        return ult

    def _contar(self):
        n = 0
        f = obtener(self.model, "FirstFeature")
        while f is not None:
            n += 1
            f = obtener(f, "GetNextFeature")
        return n

    # ---- medidas
    def volumen(self):
        """Volumen real en mm3 (propiedades fisicas de SolidWorks)."""
        for nombre in ("CreateMassProperty2", "CreateMassProperty"):
            try:
                mp = obtener(self.ext, nombre)
                return float(obtener(mp, "Volume")) * 1.0e9
            except Exception:
                pass
        v = obtener(self.model, "GetMassProperties", 1.0)
        return float(v[3]) * 1.0e9

    def caja(self):
        """Caja envolvente [xmin,ymin,zmin,xmax,ymax,zmax] en mm, en el marco de SolidWorks."""
        try:
            b = self.model.GetPartBox(True)
        except Exception:
            b = obtener(self.model, "GetPartBox", True)
        return [float(v) * 1000.0 for v in b]

    @staticmethod
    def caja_sw_desde_diseno(bb):
        """(xmin,ymin,zmin,xmax,ymax,zmax) de diseno -> marco SolidWorks (x, z, -y)."""
        return [bb[0], bb[2], -bb[4], bb[3], bb[5], -bb[1]]

    # ---- bocetos
    def _plano_de(self, ax):
        return {"y": 0, "z": 1, "x": 2}[ax]

    def _dibujar(self, regiones, su, sv, extra=None):
        sm = self.sm
        for reg in regiones:
            for lz in reg:
                if lz[0] == "c":
                    sm.CreateCircleByRadius(su * lz[1] * MM, sv * lz[2] * MM, 0.0, lz[3] * MM)
                else:
                    if lz[0] == "r":
                        u0, u1, v0, v1 = lz[1], lz[2], lz[3], lz[4]
                        pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                    else:
                        pts = lz[1]
                    n = len(pts)
                    for k in range(n):
                        a, b = pts[k], pts[(k + 1) % n]
                        sm.CreateLine(su * a[0] * MM, sv * a[1] * MM, 0.0, su * b[0] * MM, sv * b[1] * MM, 0.0)

    def _abrir_boceto(self, plano):
        self.model.ClearSelection2(True)
        plano.Select2(False, 0)
        self.sm.InsertSketch(True)

    def _cerrar_boceto(self):
        self.sm.InsertSketch(True)
        self.model.ClearSelection2(True)

    def _ultima_caracteristica(self):
        f = obtener(self.model, "FirstFeature")
        ult = None
        while f is not None:
            ult = f
            f = obtener(f, "GetNextFeature")
        return ult

    def _borrar_ultima(self, opciones=0):
        """Borra la ultima caracteristica del arbol (0 = solo ella, el boceto absorbido queda libre; 2 = tambien lo absorbido)."""
        f = self._ultima_caracteristica()
        self.model.ClearSelection2(True)
        f.Select2(False, 0)
        self.ext.DeleteSelection2(opciones)

    def _deshacer(self, cantidad_antes):
        """Quita todo lo creado desde que habia 'cantidad_antes' elementos en el arbol (sin usar EditUndo, que puede deshacer de mas)."""
        for _ in range(12):
            if self._contar() <= cantidad_antes:
                break
            try:
                self._borrar_ultima(2)
            except Exception:
                break

    # ---- verificacion de una operacion
    def _verificar(self, op, esperado, tol_caja=0.8):
        """Compara volumen (delta) y caja con lo esperado. Devuelve (ok, texto)."""
        vol = self.volumen()
        dv_real, dv_esp = vol - self.vol_prev, esperado["vol"] - esperado["vol_prev"]
        tol_v = max(0.03 * abs(dv_esp), 0.4)
        ok_v = abs(dv_real - dv_esp) <= tol_v
        ok_c = True
        txt = "dV real %.2f esperado %.2f" % (dv_real, dv_esp)
        if op["m"] == "add" or esperado["primera"]:
            bx = self.caja()
            be = self.caja_sw_desde_diseno(esperado["bbox"])
            dif = max(abs(a - b) for a, b in zip(bx, be))
            ok_c = dif <= tol_caja
            txt += " | caja dif max %.2f mm" % dif
        return ok_v and ok_c, txt, vol

    # ---- extrusion / corte
    def _clave(self, ax, corte, a0):
        return "%s|%s|%s" % (ax, "cut" if corte else "add", "n" if a0 < -1e-9 else ("p" if a0 > 1e-9 else "z"))

    def extruir(self, op, esperado, indice):
        ax, a0, a1, corte = op["ax"], op["a0"], op["a1"], (op["m"] == "cut")
        plano = self.planos[self._plano_de(ax)]
        clave = self._clave(ax, corte, a0)
        base_dir = {"z": False, "y": True, "x": False}[ax]               # sentido supuesto de la extrusion respecto a la normal
        pref = self.cache.get(clave)
        signos = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
        if pref:
            signos.remove(tuple(pref["s"]))
            signos.insert(0, tuple(pref["s"]))
        hay_desfase = abs(a0) > 1e-9
        n_antes = self._contar()
        prof = (a1 - a0) * MM
        for su, sv in signos:
            combos = []
            if pref and tuple(pref["s"]) == (su, sv):
                combos.append((pref["d"], pref["f"]))
            for d in (base_dir, not base_dir):
                for fo in ((False, True) if hay_desfase else (False,)):
                    if (d, fo) not in combos:
                        combos.append((d, fo))
            self._abrir_boceto(plano)
            self._dibujar(op["r"], su, sv)
            self._cerrar_boceto()
            sk = self._ultimo("ProfileFeature")
            if sk is None:
                self._anotar("   no aparecio el boceto")
                self._deshacer(n_antes)
                continue
            n_con_boceto = self._contar()
            for (d, fo) in combos:
                self.model.ClearSelection2(True)
                sk.Select2(False, 0)
                t0 = 3 if hay_desfase else 0
                off = abs(a0) * MM
                r, n = None, 0
                try:
                    if corte:
                        args = [True, False, d, 0, 0, prof, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False,
                                False, True, True, True, True, False, t0, off, fo, False]
                        r, n = llamar(self.fm.FeatureCut4, args, 24)
                    else:
                        args = [True, False, d, 0, 0, prof, 0.0, False, False, False, False, 0.0, 0.0, False, False, False, False,
                                True, True, True, t0, off, fo]
                        r, n = llamar(self.fm.FeatureExtrusion2, args, 20)
                except Exception as e:
                    self._anotar("   intento s=%s dir=%s fl=%s: excepcion %r" % ((su, sv), d, fo, e))
                if r is None:
                    self._anotar("   intento s=%s dir=%s fl=%s: la funcion devolvio None" % ((su, sv), d, fo))
                    while self._contar() > n_con_boceto:
                        self._borrar_ultima(0)
                    continue
                ok, txt, vol = self._verificar(op, esperado)
                if ok:
                    self.cache[clave] = {"s": [su, sv], "d": d, "f": fo}
                    _guardar_cache(self.cache)
                    self.vol_prev = vol
                    self._anotar("op %02d %s eje %s [%.2f,%.2f]: OK (%s) variante s=%s dir=%s fl=%s args=%d" %
                                 (indice, "corte" if corte else "bloque", ax, a0, a1, txt, (su, sv), d, fo, n))
                    return True
                self._anotar("   intento s=%s dir=%s fl=%s args=%d: no coincide (%s)" % ((su, sv), d, fo, n, txt))
                while self._contar() > n_con_boceto:
                    self._borrar_ultima(0)
            self._deshacer(n_antes)
        self._anotar("op %02d %s eje %s [%.2f,%.2f]: FALLO con todas las variantes" % (indice, "corte" if corte else "bloque", ax, a0, a1))
        return False

    # ---- revolucion (perfil (r,z) alrededor del eje de diseno Z = eje Y de SolidWorks)
    def revolver(self, op, esperado, indice):
        corte = (op["m"] == "cut")
        plano = self.planos[0]
        n_antes = self._contar()
        pts = op["pts"]
        zmax = max(p[1] for p in pts)
        for variante in (0, 1):
            self._abrir_boceto(plano)
            n = len(pts)
            for k in range(n):
                a, b = pts[k], pts[(k + 1) % n]
                self.sm.CreateLine(a[0] * MM, a[1] * MM, 0.0, b[0] * MM, b[1] * MM, 0.0)
            eje = self.sm.CreateCenterLine(0.0, (zmax + 10.0) * MM, 0.0, 0.0, -10.0 * MM, 0.0)
            self._cerrar_boceto()
            sk = self._ultimo("ProfileFeature")
            self.model.ClearSelection2(True)
            sk.Select2(False, 0)
            try:
                sd = self.model.SelectionManager.CreateSelectData()
                sd.Mark = 16
                eje.Select4(True, sd)
            except Exception:
                pass
            try:
                args = [True, True, False, corte, bool(variante), False, 0, 0, 2.0 * math.pi, 0.0, False, False, 0.0, 0.0, 0, 0.0, 0.0, True, True, True]
                r, nn = llamar(self.fm.FeatureRevolve2, args, 17)
            except Exception:
                r, nn = None, 0
            if r is None:
                self._deshacer(n_antes)
                continue
            ok, txt, vol = self._verificar(op, esperado)
            if ok:
                self.vol_prev = vol
                self._anotar("op %02d revolucion %s: OK (%s) args=%d" % (indice, "corte" if corte else "bloque", txt, nn))
                return True
            self._deshacer(n_antes)
        self._anotar("op %02d revolucion: FALLO" % indice)
        return False

    def agregar_ejes(self, ejes):
        """Crea ejes de referencia con nombre (para las uniones del ensamble). Un eje de diseno sale de la interseccion de dos
        planos base; ('cil', (x, y, z)) toma el eje de la cara cilindrica que pasa por ese punto (coordenadas de diseno, mm)."""
        pares = {"y": (1, 2), "z": (0, 2), "x": (0, 1)}
        for nombre, spec in ejes:
            try:
                self.model.ClearSelection2(True)
                if isinstance(spec, str):
                    a, b = pares[spec]
                    self.planos[a].Select2(False, 0)
                    self.planos[b].Select2(True, 0)
                else:
                    x, y, z = spec[1]
                    ok = self.model.Extension.SelectByID2("", "FACE", x * MM, z * MM, -y * MM, False, 0, nulo(), 0)
                    if not ok:
                        self._anotar("eje %s: no se pudo seleccionar la cara en %s" % (nombre, spec[1]))
                        continue
                n0 = self._contar()
                self.model.InsertAxis2(True)
                if self._contar() == n0:
                    self._anotar("eje %s: InsertAxis2 no creo nada" % nombre)
                    continue
                f = self._ultima_caracteristica()
                f.Name = nombre
                self._anotar("eje %s: OK (%s)" % (nombre, obtener(f, "GetTypeName2")))
            except Exception as e:
                self._anotar("eje %s: error %r" % (nombre, e))
        self.model.ClearSelection2(True)

    def _anotar(self, t):
        self.log.append(t)
        print(t)

    # ---- guardado
    def guardar(self, ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        if os.path.exists(ruta):
            try:
                os.remove(ruta)
            except Exception:
                pass
        try:
            self.model.ShowNamedView2("*Isométrica", 7)
            self.model.ViewZoomtofit2()
        except Exception:
            pass
        e = self.model.SaveAs3(ruta, 0, 1)
        self._anotar("guardado %s (codigo %s)" % (ruta, e))
        return e


def construir_pieza(nombre, ops, esperado, salida, vol_cq, vol_malla, ejes=()):
    """Punto de entrada de cada script de pieza."""
    sw = conectar()
    cerrar_todo(sw)
    p = Pieza(sw, nombre)
    fallos = 0
    for i, (op, ex) in enumerate(zip(ops, esperado), 1):
        ok = p.extruir(op, ex, i) if op["k"] == "e" else p.revolver(op, ex, i)
        fallos += 0 if ok else 1
        if not ok:
            break
    vol = p.volumen()
    print("-" * 70)
    print("VOLUMEN SolidWorks %.1f mm3 | CadQuery (B-rep) %.1f | malla (teorema de la divergencia) %.1f" % (vol, vol_cq, vol_malla))
    print("diferencia SW-CQ: %.3f %%   masa PLA %.2f g (a %.2f g/cm3)" % (100.0 * (vol - vol_cq) / vol_cq, vol * PLA_G_CM3 / 1000.0, PLA_G_CM3))
    print("Compara tambien en Evaluar > Propiedades fisicas.")
    if fallos == 0:
        if ejes:
            p.agregar_ejes(ejes)
        p.guardar(salida)
    else:
        print("NO se guardo: hubo operaciones fallidas (ver arriba). Pega el texto completo para depurar.")
    try:
        with open(os.path.join(AQUI, "log_%s.txt" % nombre), "w", encoding="utf-8") as f:
            f.write("\n".join(p.log) + "\nVOL SW %.2f CQ %.2f malla %.2f\n" % (vol, vol_cq, vol_malla))
    except Exception:
        pass
    return p
