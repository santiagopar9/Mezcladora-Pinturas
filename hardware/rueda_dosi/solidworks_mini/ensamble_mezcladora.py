# -*- coding: utf-8 -*-
"""
ensamble_mezcladora.py  -  Ensamble funcional de la mezcladora de pinturas (version mini, ~300 mm de alto) en SolidWorks.

QUE HACE
  1. Crea un ensamble nuevo, inserta las 53 instancias (piezas .SLDPRT de la carpeta 'piezas') y las coloca con la
     transformacion exacta del modelo de referencia (marco de diseno Z arriba -> SolidWorks Y arriba).
  2. FIJA lo que no se mueve (base, patas, postes, cubiertas, carcasas, tapas, tolvas, motores, servos, vasos).
  3. UNE las piezas moviles con relaciones (cada una con su dimension nombrada que la mueve):
        rueda_i    : eje coincidente con la carcasa + plano frontal + angulo       (Ang_rueda_i)
        aspa_i     : eje coincidente con el eje del aspa de la carcasa + angulo    (Ang_aspa_i)  = -Z_G/Z_P * Ang_rueda_i
        compuerta_i: planos Derecha/Planta coincidentes + distancia en Y           (Dist_compuerta_i)
        brazoJ_i   : eje del servo + altura + angulo                               (Ang_J_i)     -> mueve la compuerta (yugo escoces)
        mezclador  : eje del motor TT + altura + angulo                            (Ang_mezclador)
        barra      : planos + distancia a lo largo de X de la cubierta inferior    (Dist_barra)
        brazoJ_barra: eje del servo de la barra + altura + angulo                  (Ang_J_barra)
  4. Anima la mezcla de un color:  mezclar(rojo, verde, azul)  con porcentajes 0-100 -> reparte 50 pepitas con el metodo del mayor resto,
     abre cada compuerta, gira cada rueda 9 grados por pepita (el aspa gira -Z_G/Z_P veces), cierra, agita el mezclador y abre la barra.
  Si una union no se puede crear con verificacion (la pieza no se movio), se registra en el log y ese movil se anima por transformacion directa.

USO (SolidWorks abierto en la pantalla de inicio; la carpeta 'piezas' ya tiene los .SLDPRT):
    python ensamble_mezcladora.py                   -> construye el ensamble
    python ensamble_mezcladora.py 60 30 10          -> construye y mezcla 60 % rojo, 30 % verde, 10 % azul
    (en IDLE:  exec(open(r'ruta\\ensamble_mezcladora.py').read()) ;  mezclar(60, 30, 10)  )
NOTA HONESTA: la colocacion y las relaciones se verifican en tiempo de ejecucion y quedan en 'log_ensamble.txt'; revisa ese log.
"""
import os
import sys
import json
import math
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(globals().get("__file__", os.path.join(os.getcwd(), "x.py"))))
if AQUI not in sys.path:
    sys.path.insert(0, AQUI)
import pythoncom
from win32com.client import VARIANT
import sw_base as B
from sw_base import obtener, conectar, plantilla, cerrar_todo

D = json.load(open(os.path.join(AQUI, "ensamble_datos.json"), encoding="utf-8"))
LOG = []
TOL = 2.0e-6                       # m: una pieza "no se movio" si su transformacion cambia menos de esto


def log(t):
    print(t)
    LOG.append(str(t))
    try:
        with open(os.path.join(AQUI, "log_ensamble.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(LOG) + "\n")
    except Exception:
        pass


# ----------------------------------------------------------------------------- matematica en el marco de diseno
def mm3(A, Bm):
    return [[sum(A[i][k] * Bm[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mv3(A, v):
    return [sum(A[i][k] * v[k] for k in range(3)) for i in range(3)]


def rot_eje(u, grados):
    n = math.sqrt(sum(x * x for x in u))
    ux, uy, uz = [x / n for x in u]
    c, s = math.cos(math.radians(grados)), math.sin(math.radians(grados))
    t = 1.0 - c
    return [[c + ux * ux * t, ux * uy * t - uz * s, ux * uz * t + uy * s],
            [uy * ux * t + uz * s, c + uy * uy * t, uy * uz * t - ux * s],
            [uz * ux * t - uy * s, uz * uy * t + ux * s, c + uz * uz * t]]


CM = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]                          # diseno -> SolidWorks
CMT = [[CM[j][i] for j in range(3)] for i in range(3)]


def array_sw(R, t):
    """ArrayData de MathTransform a partir de R, t (diseno, mm)."""
    Rs = mm3(mm3(CM, R), CMT)
    ts = [x * 1e-3 for x in mv3(CM, t)]
    # rotacion transpuesta: convencion de vector fila de SolidWorks (comprobado midiendo el movimiento de una union)
    return [Rs[0][0], Rs[1][0], Rs[2][0], Rs[0][1], Rs[1][1], Rs[2][1], Rs[0][2], Rs[1][2], Rs[2][2], ts[0], ts[1], ts[2], 1.0, 0.0, 0.0, 0.0]


def cerca(a, b, tol=TOL):
    return all(abs(x - y) <= tol for x, y in zip(a[:12], b[:12]))


def receta(r, g, b, n=50):
    """Reparte n pepitas entre R, G, B (metodo del mayor resto)."""
    tot = float(r + g + b)
    if tot <= 0:
        return (0, 0, 0)
    ex = [n * v / tot for v in (r, g, b)]
    base = [int(math.floor(e)) for e in ex]
    for i in sorted(range(3), key=lambda i: -(ex[i] - base[i]))[:n - sum(base)]:
        base[i] += 1
    return tuple(base)


# ----------------------------------------------------------------------------- el ensamble
class Ensamble:
    def __init__(self, sw):
        self.sw = sw
        cerrar_todo(sw)
        self.asm = sw.NewDocument(plantilla(sw, 9), 0, 0, 0)
        if self.asm is None:
            raise RuntimeError("no se pudo crear el ensamble")
        self.titulo = str(obtener(self.asm, "GetTitle"))
        self.mu = obtener(sw, "GetMathUtility")
        self.comp = {}                  # nombre -> Component2
        self.esperada = {}              # nombre -> ArrayData esperado
        self.datos = {c["nombre"]: c for c in D["componentes"]}
        self.uniones = {}               # nombre de dimension -> nombre de la union (solo las verificadas)
        self.directo = set()            # moviles que se animan por transformacion directa
        self.estado = {}
        self.nombres_union = []        # uniones creadas (en orden)
        self.base = {}                 # dimension -> valor inicial (m o rad)
        self.sgn = {}                  # dimension -> signo verificado por calibracion
        self.uniones_de = {}           # movil -> nombres de sus uniones

    def rebuild(self):
        """Reconstruye el ensamble (en enlace tardio EditRebuild3 puede llegar como propiedad ya evaluada)."""
        for nombre in ("EditRebuild3", "GraphicsRedraw2"):
            try:
                obtener(self.asm, nombre)
            except Exception:
                pass

    # ---- insercion y colocacion
    def transformacion(self, comp, arr):
        """MathTransform del componente con ArrayData nuevo (IMathUtility.CreateTransform no es accesible en enlace tardio)."""
        t = comp.Transform2
        for valor in (VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr), tuple(arr), list(arr)):
            try:
                t.ArrayData = valor
                return t
            except Exception as e:
                ultimo = e
        raise RuntimeError("no se pudo escribir ArrayData: %r" % (ultimo,))

    def leer(self, nombre):
        return list(self.comp[nombre].Transform2.ArrayData)

    def poner(self, nombre, arr):
        c = self.comp[nombre]
        c.Transform2 = self.transformacion(c, arr)

    def abrir_piezas(self):
        """AddComponent solo inserta piezas que estan abiertas en SolidWorks: se abren todas (silencioso), se anota el nombre de su
        configuracion (cambia con el idioma: 'Predeterminada', 'Default'...) y se reactiva el ensamble."""
        self.cfg = {}
        for arch in sorted(set(c["archivo"] for c in D["componentes"])):
            ruta = os.path.join(AQUI, "piezas", arch)
            if not os.path.exists(ruta):
                continue
            try:
                errs = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
                warns = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
                m = self.sw.OpenDoc6(ruta, 1, 1, "", errs, warns)
                if m is None:
                    log("OpenDoc6 devolvio None para %s (errores %s)" % (arch, errs.value))
                    continue
                nombres = obtener(m, "GetConfigurationNames")
                self.cfg[arch] = str(nombres[0]) if nombres else ""
            except Exception as e:
                log("no se pudo abrir %s: %r" % (arch, e))
        log("configuraciones: %s" % sorted(set(self.cfg.values())))
        try:
            errs = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            self.sw.ActivateDoc3(self.titulo, False, 0, errs)
        except Exception as e:
            log("no se pudo reactivar el ensamble: %r" % e)

    def insertar_todo(self):
        t0 = time.time()
        self.abrir_piezas()
        for c in D["componentes"]:
            ruta = os.path.join(AQUI, "piezas", c["archivo"])
            if not os.path.exists(ruta):
                log("FALTA la pieza %s (%s)" % (c["archivo"], c["nombre"]))
                continue
            comp = None
            ultimo = None
            cfg = self.cfg.get(c["archivo"], "")
            for intento in (lambda: self.asm.AddComponent5(ruta, 2, "", False, cfg, 0.0, 0.0, 0.0),
                            lambda: self.asm.AddComponent4(ruta, cfg, 0.0, 0.0, 0.0),
                            lambda: self.asm.AddComponent5(ruta, 0, "", False, "", 0.0, 0.0, 0.0)):
                try:
                    comp = intento()
                    if comp is not None:
                        break
                except Exception as e:
                    ultimo = e
            if comp is None:
                log("no se pudo insertar %s: %r" % (c["nombre"], ultimo))
                continue
            self.comp[c["nombre"]] = comp
            self.esperada[c["nombre"]] = c["array"]
        # el objeto que devuelve AddComponent no siempre expone todos los miembros: se vuelven a tomar de GetComponents (nombre "pieza-n")
        todos = {}
        for x in self.asm.GetComponents(True):
            todos[str(x.Name2)] = x
        cuenta = {}
        for c in D["componentes"]:
            if c["nombre"] not in self.comp:
                continue
            stem = c["archivo"].rsplit(".", 1)[0]
            cuenta[stem] = cuenta.get(stem, 0) + 1
            nom = "%s-%d" % (stem, cuenta[stem])
            if nom in todos:
                self.comp[c["nombre"]] = todos[nom]
            else:
                log("no encontre %s en el ensamble" % nom)
        for c in D["componentes"]:
            n = c["nombre"]
            if n not in self.comp:
                continue
            try:
                self.poner(n, c["array"])
            except Exception as e:
                log("no se pudo colocar %s: %r" % (n, e))
        log("insertados %d de %d componentes en %.0f s" % (len(self.comp), len(D["componentes"]), time.time() - t0))
        mal = [n for n in self.comp if not cerca(self.leer(n), self.esperada[n], 1e-5)]
        log("colocacion verificada (transformacion leida = esperada): %d de %d%s" % (len(self.comp) - len(mal), len(self.comp), "" if not mal else "  FALLAN: %s" % mal[:8]))
        return not mal

    def fijar_estaticos(self):
        fijos = [n for n, c in self.datos.items() if c["rol"] == "fijo" and n in self.comp]
        self.asm.ClearSelection2(True)
        for n in fijos:
            self.comp[n].Select4(True, B.nulo(), False)
        try:
            self.asm.FixComponent()
            log("fijados %d componentes estaticos" % len(fijos))
        except Exception as e:
            log("FixComponent fallo: %r" % e)
        self.asm.ClearSelection2(True)

    # ---- caracteristicas de un componente (planos y ejes)
    def carac(self, nombre):
        """Devuelve {'planos': [Front, Top, Right], 'ejes': {nombre: feature}} tomados del componente (contexto del ensamble)."""
        comp = self.comp[nombre]
        planos, ejes = [], {}
        f = obtener(comp, "FirstFeature")
        while f is not None:
            try:
                tipo = str(obtener(f, "GetTypeName2"))
                if tipo == "RefPlane":
                    planos.append(f)
                elif tipo == "RefAxis":
                    ejes[str(f.Name)] = f
            except Exception:
                pass
            f = obtener(f, "GetNextFeature")
        return {"planos": planos[:3], "ejes": ejes}

    # ---- uniones
    def ultima_union(self):
        """Ultima union creada (recorre MateGroup y su ultima subcaracteristica)."""
        f = obtener(self.asm, "FirstFeature")
        ultimo_grupo = None
        while f is not None:
            try:
                if str(obtener(f, "GetTypeName2")) == "MateGroup":
                    ultimo_grupo = f
            except Exception:
                pass
            f = obtener(f, "GetNextFeature")
        if ultimo_grupo is None:
            return None
        s = obtener(ultimo_grupo, "GetFirstSubFeature")
        ult = None
        while s is not None:
            ult = s
            s = obtener(s, "GetNextSubFeature")
        return ult

    def borrar_ultima_union(self):
        f = self.ultima_union()
        if f is None:
            return
        self.asm.ClearSelection2(True)
        f.Select2(False, 0)
        self.asm.Extension.DeleteSelection2(0)
        self.asm.ClearSelection2(True)

    def unir(self, tipo, A, B_, alinear=0, flip=False, dist=0.0, ang=0.0, afectados=(), nombre=None, solo_rot=False):
        """AddMate5 con seleccion A (marca 0) y B; verifica que los 'afectados' no se hayan movido. True si quedo bien."""
        asm = self.asm
        asm.ClearSelection2(True)
        A.Select2(False, 0)
        B_.Select2(True, 0)
        err = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        m = None
        base = (tipo, alinear, flip, dist, dist, dist, 1.0, 1.0, ang, ang, ang, False)
        for fn, args in ((asm.AddMate5, base + (False, 0, err)), (asm.AddMate4, base + (err,)), (asm.AddMate3, base + (err,))):
            try:
                m = fn(*args)
                break
            except Exception as e:
                ultimo = e
        asm.ClearSelection2(True)
        if m is None:
            return False
        if solo_rot:
            # union de eje: deja libres el giro y el desplazamiento axial; solo se exige que la orientacion no cambie
            # (la posicion axial completa se verifica despues con la union del plano axial y la del angulo)
            quieto = all(cerca(list(self.leer(n))[:9], list(self.esperada[n])[:9]) for n in afectados)
        else:
            quieto = all(cerca(self.leer(n), self.esperada[n]) for n in afectados)
        if not quieto and nombre and nombre.startswith("Axial_Ang_aspa"):
            for n in afectados:
                log("  dbg %s al=%s fl=%s dist=%s | esp %s | act %s" % (nombre, alinear, flip, dist, [round(x, 5) for x in self.esperada[n][:12]], [round(x, 5) for x in self.leer(n)[:12]]))
        if not quieto:
            self.borrar_ultima_union()
            for n in afectados:                         # devolver a su sitio lo que la union haya movido
                self.poner(n, self.esperada[n])
            return False
        if nombre:
            f = self.ultima_union()
            try:
                f.Name = nombre
            except Exception:
                pass
            self.nombres_union.append(nombre)
        return True

    def unir_variantes(self, tipo, A, B_, afectados, nombre, valores=(0.0,), usar="dist", solo_rot=False):
        """Prueba combinaciones de alineacion/flip/valor hasta que la union no mueva nada."""
        for v in valores:
            for al in (0, 1):
                for fl in (False, True):
                    kw = {"dist": v} if usar == "dist" else {"ang": math.radians(v)}
                    if self.unir(tipo, A, B_, al, fl, afectados=afectados, nombre=nombre, solo_rot=solo_rot, **kw):
                        return (v, al, fl)
        return None

    def axis_o_plano(self, nombre, que):
        c = self.carac(nombre)
        if que in ("Front", "Top", "Right"):
            return c["planos"]["Front Top Right".split().index(que)]
        return c["ejes"].get(que)

    def revoluta(self, mov, fijo, eje_m, eje_f, plano_axial, nombre_ang, ang_inicial_deg, dist_axial=0.0, usar_eje_fijo="EJE", plano_ang=("Right", "Right")):
        """Eje coincidente + posicion axial + angulo con nombre. Devuelve True si las tres uniones quedaron verificadas."""
        am = self.axis_o_plano(mov, eje_m)
        af = self.axis_o_plano(fijo, usar_eje_fijo)
        if am is None or af is None:
            log("%s: faltan ejes (%s en %s, %s en %s)" % (nombre_ang, eje_m, mov, usar_eje_fijo, fijo))
            return False
        r1 = self.unir_variantes(0, am, af, (mov,), "Eje_" + nombre_ang, solo_rot=True)
        if r1 is None:
            log("%s: eje coincidente NO verificado" % nombre_ang)
            return False
        # posicion a lo largo del eje: plano de referencia a distancia (el mismo del eje: Front para ejes Y de diseno, Top para ejes Z)
        pm = self.axis_o_plano(mov, plano_axial)
        pf = self.axis_o_plano(fijo, plano_axial)
        r2 = self.unir_variantes(5, pm, pf, (mov,), "Axial_" + nombre_ang, valores=(abs(dist_axial) * 1e-3,), usar="dist") if abs(dist_axial) > 1e-9 else \
            self.unir_variantes(0, pm, pf, (mov,), "Axial_" + nombre_ang)
        if r2 is None:
            log("%s: posicion axial NO verificada" % nombre_ang)
            return False
        # angulo (con candidatos: el valor inicial y sus equivalentes por simetria de los planos)
        a0 = ang_inicial_deg % 360.0
        cand = []
        for v in (a0, 360.0 - a0, a0 + 180.0, 180.0 - a0, a0 - 180.0, 180.0 + (360.0 - a0)):
            v = v % 360.0
            if v not in cand:
                cand.append(v)
        pm2 = self.axis_o_plano(mov, plano_ang[0])
        pf2 = self.axis_o_plano(fijo, plano_ang[1])
        r3 = self.unir_variantes(6, pm2, pf2, (mov,), nombre_ang, valores=cand, usar="ang")
        if r3 is None:
            log("%s: angulo NO verificado" % nombre_ang)
            return False
        log("%s: OK (eje %s, axial %s, angulo %s)" % (nombre_ang, r1[1:], r2[1:], r3))
        self.uniones[nombre_ang] = r3
        self.base[nombre_ang] = math.radians(r3[0])
        return True

    def prismatica(self, mov, fijo, plano_a, plano_b, plano_dist, nombre_dist, dist_a_mm=0.0, dist_b_mm=0.0):
        """Dos planos coincidentes (o a distancia fija) + un tercer plano con distancia nombrada que mueve la pieza."""
        for pl, d, nm in ((plano_a, dist_a_mm, "Plano_%s_a" % nombre_dist), (plano_b, dist_b_mm, "Plano_%s_b" % nombre_dist)):
            pm, pf = self.axis_o_plano(mov, pl), self.axis_o_plano(fijo, pl)
            if abs(d) > 1e-9:
                r = self.unir_variantes(5, pm, pf, (mov,), nm, valores=(abs(d) * 1e-3,), usar="dist")
            else:
                r = self.unir_variantes(0, pm, pf, (mov,), nm)
            if r is None:
                log("%s: union de plano %s NO verificada" % (nombre_dist, pl))
                return False
        pm, pf = self.axis_o_plano(mov, plano_dist), self.axis_o_plano(fijo, plano_dist)
        r = self.unir_variantes(5, pm, pf, (mov,), nombre_dist, valores=(0.0,), usar="dist")
        if r is None:
            log("%s: distancia NO verificada" % nombre_dist)
            return False
        log("%s: OK %s" % (nombre_dist, r[1:]))
        self.uniones[nombre_dist] = r
        self.base[nombre_dist] = 0.0
        return True

    def fijar_dim(self, nombre_union, delta):
        """Pone la dimension de una union en (valor inicial + signo * delta); delta en m o rad."""
        d = self.asm.Parameter("D1@" + nombre_union)
        v = self.base.get(nombre_union, 0.0) + self.sgn.get(nombre_union, 1) * delta
        if nombre_union.startswith("Ang_"):
            v = v % (2.0 * math.pi)                 # el angulo de una union solo admite 0..360 grados; la pose es periodica
        d.SystemValue = v

    # ---- construccion completa
    def construir(self):
        ok = self.insertar_todo()
        self.fijar_estaticos()
        P = D["param"]
        self.movil_ok = {}
        for i in range(3):
            self.movil_ok["rueda_%d" % i] = self.revoluta("rueda_%d" % i, "carcasa_%d" % i, "EJE", "EJE", "Front", "Ang_rueda_%d" % i, 0.0)
            self.movil_ok["aspa_%d" % i] = self.revoluta("aspa_%d" % i, "carcasa_%d" % i, "EJE", "EJE_ASPA", "Front", "Ang_aspa_%d" % i, 0.0, usar_eje_fijo="EJE_ASPA")
            self.movil_ok["compuerta_%d" % i] = self.prismatica("compuerta_%d" % i, "carcasa_%d" % i, "Right", "Top", "Front", "Dist_compuerta_%d" % i)
            self.movil_ok["brazoJ_%d" % i] = self.revoluta("brazoJ_%d" % i, "servo_%d" % i, "EJE", "EJE", "Top", "Ang_J_%d" % i, P["ang_rel_J_deg"],
                                                           dist_axial=-P["h_J"])
        self.movil_ok["mezclador"] = self.revoluta("mezclador", "motor_tt", "EJE", "EJE", "Top", "Ang_mezclador", 0.0, dist_axial=P["h_mezclador"])
        self.movil_ok["barra"] = self.prismatica("barra", "cubierta_inferior", "Front", "Top", "Right", "Dist_barra", 0.0, P["h_barra"])
        self.movil_ok["brazoJ_barra"] = self.revoluta("brazoJ_barra", "servo_barra", "EJE", "EJE", "Top", "Ang_J_barra", P["ang_rel_Jb_deg"], dist_axial=P["h_Jb"])
        dimde = {"mezclador": "Ang_mezclador", "barra": "Dist_barra", "brazoJ_barra": "Ang_J_barra"}
        for n, ok in self.movil_ok.items():
            if not ok:
                self.directo.add(n)
                base, _, idx = n.rpartition("_")
                dim = dimde.get(n) or {"rueda": "Ang_rueda_", "aspa": "Ang_aspa_", "compuerta": "Dist_compuerta_", "brazoJ": "Ang_J_"}[base + "" if idx.isdigit() else n] + idx
                self.quitar_uniones(dim)
                self.poner(n, self.esperada[n])
        self.calibrar()
        log("moviles con union verificada: %d de %d ; por transformacion directa: %s" % (len(self.movil_ok) - len(self.directo), len(self.movil_ok), sorted(self.directo)))
        return self

    # ---- movimiento
    def arreglo_directo(self, nombre, R_delta, punto=None, traslado=(0, 0, 0)):
        """ArrayData que tendria el componente tras aplicar una rotacion R_delta alrededor de 'punto' y un traslado (diseno, mm)."""
        c = self.datos[nombre]
        R0, t0 = c["R"], c["t"]
        if punto is not None:
            t = [a + b for a, b in zip(mv3(R_delta, [t0[i] - punto[i] for i in range(3)]), punto)]
        else:
            t = list(t0)
        t = [t[i] + traslado[i] for i in range(3)]
        return array_sw(mm3(R_delta, R0), t)

    def mover_directo(self, nombre, R_delta, punto=None, traslado=(0, 0, 0)):
        self.poner(nombre, self.arreglo_directo(nombre, R_delta, punto, traslado))

    # ---- dimension -> movimiento esperado (la misma ley que usa la animacion)
    def ley(self, dim, delta):
        """(componente, ArrayData esperado) cuando la dimension 'dim' avanza 'delta' (grados o mm segun el tipo)."""
        I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        t = dim.rsplit("_", 1)
        if dim.startswith("Ang_rueda_") or dim.startswith("Ang_aspa_") or dim.startswith("Dist_compuerta_"):
            i = int(t[-1])
            a = math.radians(D["ang_mod"][i])
            eje_y = (-math.sin(a), math.cos(a), 0.0)
            if dim.startswith("Ang_rueda_"):
                return "rueda_%d" % i, self.arreglo_directo("rueda_%d" % i, rot_eje(eje_y, delta), punto=D["pos_mod"][i])
            if dim.startswith("Ang_aspa_"):
                return "aspa_%d" % i, self.arreglo_directo("aspa_%d" % i, rot_eje(eje_y, delta), punto=self.datos["aspa_%d" % i]["t"])
            return "compuerta_%d" % i, self.arreglo_directo("compuerta_%d" % i, I3, traslado=[delta * eje_y[0], delta * eje_y[1], 0.0])
        if dim.startswith("Ang_J_barra"):
            return "brazoJ_barra", self.arreglo_directo("brazoJ_barra", rot_eje((0, 0, 1), delta), punto=self.datos["brazoJ_barra"]["t"])
        if dim.startswith("Ang_J_"):
            i = int(t[-1])
            return "brazoJ_%d" % i, self.arreglo_directo("brazoJ_%d" % i, rot_eje((0, 0, 1), delta), punto=self.datos["brazoJ_%d" % i]["t"])
        if dim == "Ang_mezclador":
            return "mezclador", self.arreglo_directo("mezclador", rot_eje((0, 0, 1), delta), punto=(0, 0, 0))
        if dim == "Dist_barra":
            ex = D["dir_barra"]
            return "barra", self.arreglo_directo("barra", I3, traslado=[-delta * ex[0], -delta * ex[1], 0.0])
        raise KeyError(dim)

    def quitar_uniones(self, dim):
        """Borra todas las uniones de un movil (las que llevan 'dim' en el nombre) y lo devuelve a su sitio."""
        for n in [x for x in self.nombres_union if dim in x]:
            try:
                self.asm.ClearSelection2(True)
                self.asm.Extension.SelectByID2(n, "MATE", 0, 0, 0, False, 0, B.nulo(), 0)
                self.asm.Extension.DeleteSelection2(0)
                self.nombres_union.remove(n)
            except Exception as e:
                log("no se pudo borrar la union %s: %r" % (n, e))
        self.asm.ClearSelection2(True)

    def calibrar(self):
        """Mueve cada dimension un poco y comprueba que el componente se mueve como dice la ley (valida la regla y fija el signo)."""
        dims = [d for d in self.base]
        for dim in dims:
            if dim.startswith("Eje_") or dim.startswith("Axial_") or dim.startswith("Plano_"):
                continue
            es_ang = dim.startswith("Ang_")
            delta = 6.0 if es_ang else 1.5
            mov, esp = self.ley(dim, delta)
            ok = False
            b0 = self.base.get(dim, 0.0)
            pruebas = [(b0, 1), (b0, -1)] + ([(2 * math.pi, -1)] if es_ang and abs(b0) < 1e-12 else [])
            for b_try, s in pruebas:
                try:
                    self.base[dim] = b_try
                    self.sgn[dim] = s
                    self.fijar_dim(dim, math.radians(delta) if es_ang else delta * 1e-3)
                    self.rebuild()
                    act = self.leer(mov)
                    if cerca(act, esp, 5e-6):
                        ok = True
                        break
                    ini = self.esperada[mov]
                    log("  diag %s s=%d dim=%.6f | ini %s | esp %s | act %s" % (dim, s, self.base.get(dim, 0.0) + s * (math.radians(delta) if es_ang else delta * 1e-3),
                        [round(x, 5) for x in ini[:12]], [round(x, 5) for x in esp[:12]], [round(x, 5) for x in act[:12]]))
                except Exception as e:
                    log("calibrar %s: %r" % (dim, e))
            if not ok:
                self.base[dim] = b0
            try:
                self.sgn[dim] = self.sgn.get(dim, 1)
                self.fijar_dim(dim, 0.0)
                self.rebuild()
            except Exception:
                pass
            log("calibracion %s: %s (signo %s)" % (dim, "OK" if ok else "NO COINCIDE", self.sgn.get(dim)))
            if not ok:
                self.quitar_uniones(dim)
                self.poner(mov, self.esperada[mov])
                self.directo.add(mov)
                self.sgn.pop(dim, None)

    def estado_a_pose(self, e):
        """e: dict con th_w[i] (rueda, grados), phi[i] (servo de la compuerta, grados), th_m (mezclador), th_b (servo de la barra, grados)."""
        P = D["param"]
        I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        for i in range(3):
            ang = D["ang_mod"][i]
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            eje_y = (-sa, ca, 0.0)                                  # eje de la rueda (y local) en el mundo
            pos = D["pos_mod"][i]
            th = e["th_w"][i]
            ta = -(P["Z_G"] / float(P["Z_P"])) * th
            phi = e["phi"][i]
            d = P["R_HORN_C"] * (math.sin(math.radians(phi)) + math.sin(math.radians(P["PHI_C"])))
            ang_j = phi + P["PHI_C"]
            pa = self.datos["aspa_%d" % i]["t"]
            sj = self.datos["brazoJ_%d" % i]["t"]
            if "rueda_%d" % i in self.directo:
                self.mover_directo("rueda_%d" % i, rot_eje(eje_y, th), punto=pos)
            else:
                self.fijar_dim("Ang_rueda_%d" % i, math.radians(th))
            if "aspa_%d" % i in self.directo:
                self.mover_directo("aspa_%d" % i, rot_eje(eje_y, ta), punto=pa)
            else:
                self.fijar_dim("Ang_aspa_%d" % i, math.radians(ta))
            if "compuerta_%d" % i in self.directo:
                self.mover_directo("compuerta_%d" % i, I3, traslado=[d * eje_y[0], d * eje_y[1], 0.0])
            else:
                self.fijar_dim("Dist_compuerta_%d" % i, d * 1e-3)
            if "brazoJ_%d" % i in self.directo:
                self.mover_directo("brazoJ_%d" % i, rot_eje((0, 0, 1), ang_j), punto=sj)
            else:
                self.fijar_dim("Ang_J_%d" % i, math.radians(ang_j))
        if "mezclador" in self.directo:
            self.mover_directo("mezclador", rot_eje((0, 0, 1), e["th_m"]), punto=(0, 0, 0))
        else:
            self.fijar_dim("Ang_mezclador", math.radians(e["th_m"]))
        # barra: th_b = angulo del servo (grados) de +PHI_G (cerrada) a -PHI_G (abierta)
        tb = e["th_b"]
        db = P["R_HORN4"] * (math.sin(math.radians(tb)) - math.sin(math.radians(P["PHI_G"])))      # mm, <= 0 al abrir
        ex = D["dir_barra"]
        if "barra" in self.directo:
            self.mover_directo("barra", I3, traslado=[db * ex[0], db * ex[1], 0.0])
        else:
            self.fijar_dim("Dist_barra", -db * 1e-3)
        wb = self.datos["brazoJ_barra"]["t"]
        if "brazoJ_barra" in self.directo:
            self.mover_directo("brazoJ_barra", rot_eje((0, 0, 1), P["PHI_G"] - tb), punto=wb)
        else:
            self.fijar_dim("Ang_J_barra", math.radians(P["PHI_G"] - tb))
        self.rebuild()

    def pose_inicial(self):
        P = D["param"]
        return {"th_w": [0.0, 0.0, 0.0], "phi": [-P["PHI_C"]] * 3, "th_m": 0.0, "th_b": P["PHI_G"]}

    def mezclar(self, r, g, b, n=50, pasos=12):
        """Anima la dosificacion de una receta (porcentajes). 1 pepita = un alveolo = 360/N_ALV grados de la rueda."""
        P = D["param"]
        nr = receta(r, g, b, n)
        log("receta (%s %% R, %s %% G, %s %% B) -> pepitas R,G,B = %s" % (r, g, b, nr))
        e = self.pose_inicial()
        self.estado_a_pose(e)
        paso_alv = 360.0 / P["N_ALV"]
        for i in range(3):
            if nr[i] == 0:
                continue
            for k in range(pasos + 1):                                       # abrir la compuerta
                e["phi"][i] = -P["PHI_C"] + 2 * P["PHI_C"] * k / float(pasos)
                self.estado_a_pose(e)
            total = nr[i] * paso_alv
            for k in range(1, nr[i] * 2 + 1):                                # girar la rueda pepita a pepita (2 subpasos)
                e["th_w"][i] = total * k / float(nr[i] * 2)
                self.estado_a_pose(e)
            for k in range(pasos + 1):                                       # cerrar
                e["phi"][i] = P["PHI_C"] - 2 * P["PHI_C"] * k / float(pasos)
                self.estado_a_pose(e)
        for k in range(1, 3 * pasos + 1):                                    # agitar el mezclador (3 vueltas)
            e["th_m"] = 360.0 * 3 * k / float(3 * pasos)
            self.estado_a_pose(e)
        for k in range(pasos + 1):                                           # abrir la barra de salida
            e["th_b"] = P["PHI_G"] - 2 * P["PHI_G"] * k / float(pasos)
            self.estado_a_pose(e)
        for k in range(pasos + 1):                                           # cerrar la barra
            e["th_b"] = -P["PHI_G"] + 2 * P["PHI_G"] * k / float(pasos)
            self.estado_a_pose(e)
        log("animacion terminada")
        return nr

    def colorear(self):
        """Colorea los modulos (R, G, B) y deja el resto gris. Es solo visual; si falla no afecta."""
        col = {0: (0.85, 0.12, 0.12), 1: (0.12, 0.65, 0.2), 2: (0.15, 0.3, 0.9)}
        n = 0
        for nombre, comp in self.comp.items():
            idx = nombre.rsplit("_", 1)[-1]
            if idx.isdigit() and int(idx) in col and nombre.split("_")[0] in ("rueda", "tolva", "tubo", "compuerta", "aspa", "tapa"):
                r, g, b = col[int(idx)]
                try:
                    comp.SetMaterialPropertyValues2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [r, g, b, 1.0, 1.0, 0.5, 0.3, 0.0, 0.0]), 1, None)
                    n += 1
                except Exception:
                    try:
                        comp.SetMaterialPropertyValues(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [r, g, b, 1.0, 1.0, 0.5, 0.3, 0.0, 0.0]), 1, None)
                        n += 1
                    except Exception as e:
                        pass
        log("coloreados %d componentes" % n)

    def guardar(self):
        ruta = os.path.join(AQUI, "piezas", "Mezcladora.SLDASM")
        try:
            self.asm.ViewZoomtofit2()
            e = self.asm.SaveAs3(ruta, 0, 1)
            log("ensamble guardado en %s (codigo %s)" % (ruta, e))
        except Exception as e:
            log("no se pudo guardar: %r" % e)


ENS = None


def construir():
    global ENS
    sw = conectar()
    ENS = Ensamble(sw).construir()
    ENS.colorear()
    try:
        ENS.asm.ShowNamedView2("*Isométrica", 7)
        ENS.asm.ViewZoomtofit2()
    except Exception:
        pass
    ENS.guardar()
    return ENS


def mezclar(r, g, b, n=50):
    return ENS.mezclar(r, g, b, n)


if __name__ == "__main__" or "__file__" not in globals():
    try:
        construir()
        if len(sys.argv) >= 4:
            mezclar(float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]))
    except Exception:
        log(traceback.format_exc())
