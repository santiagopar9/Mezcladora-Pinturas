# Ayudante de depuracion para la consola Py de Fusion (Comandos de texto).
# Uso: exec(open(r'...\pasos.py', encoding='utf-8').read())  -> define fijar(), uniones(), probar()
import traceback

A = M.adsk
app = A.core.Application.get()
D = A.fusion.Design.cast(app.activeProduct)
RT = D.rootComponent


def fijar():
    """Fija (ground) toda pieza que no sea movil."""
    mov = set(u["movil"] for u in M.DATOS["uniones"])
    n = 0
    for i in range(RT.allOccurrences.count):
        o = RT.allOccurrences.item(i)
        o.isGrounded = o.component.name not in mov
        n += o.isGrounded
    print("fijas", n, "moviles", RT.allOccurrences.count - n)


def uniones():
    """Crea las uniones una por una e informa cual falla."""
    hechas = {}
    for u in M.DATOS["uniones"]:
        try:
            mov, fij = M.buscar_occ(RT, u["movil"]), M.buscar_occ(RT, u["fija"])
            if u["tipo"] == "rev":
                geo = A.fusion.JointGeometry.createByCurve(M.buscar_circulo(mov, u), A.fusion.JointKeyPointTypes.CenterKeyPoint)
            else:
                geo = A.fusion.JointGeometry.createByPlanarFace(M.buscar_cara(mov, u), None, A.fusion.JointKeyPointTypes.CenterKeyPoint)
            ji = RT.asBuiltJoints.createInput(mov, fij, geo)
            if u["tipo"] == "rev":
                ji.setAsRevoluteJointMotion(A.fusion.JointDirections.ZAxisJointDirection)
            else:
                ji.setAsSliderJointMotion(A.fusion.JointDirections.ZAxisJointDirection)
            j = RT.asBuiltJoints.add(ji)
            j.name = u["nombre"]
            hechas[u["nombre"]] = j
            print("OK  ", u["nombre"])
        except Exception:
            print("FALLA", u["nombre"], traceback.format_exc().splitlines()[-1])
    return hechas


def nombre(ent):
    for f in (lambda e: e.component.name, lambda e: e.assemblyContext.component.name, lambda e: e.parentComponent.name, lambda e: e.name):
        try:
            return f(ent)
        except Exception:
            pass
    return "?"


def reposo(an):
    """Todas las uniones a cero (pose de ensamble)."""
    for j in an.j.values():
        m = j.jointMotion
        if hasattr(m, "rotationValue"):
            m.rotationValue = 0.0
        else:
            m.slideValue = 0.0
    an.ang_rueda = {"R": 0.0, "G": 0.0, "B": 0.0}
    an.ang_mez = 0.0
    an.refrescar()


def interf(filtro):
    """Interferencias (volumen > 0.01 mm3) entre las piezas cuyo nombre cumple filtro(nombre)."""
    col = A.core.ObjectCollection.create()
    for i in range(RT.allOccurrences.count):
        o = RT.allOccurrences.item(i)
        if o.childOccurrences.count == 0 and filtro(o.component.name):
            col.add(o)
    res = D.analyzeInterference(D.createInterferenceInput(col))
    malos = []
    for k in range(res.count):
        r = res.item(k)
        v = r.interferenceBody.volume * 1000.0          # cm3 -> mm3
        if v > 0.01:
            malos.append((nombre(r.entityOne), nombre(r.entityTwo), round(v, 3)))
    print("piezas", col.count, "interferencias", malos)
    return malos


def preparar():
    """Uniones existentes del diseno activo y animador con sus signos."""
    global AN
    AN = M.Animador(app, RT, M.uniones_existentes(RT))
    return AN


def verificar(salida=None):
    """Interferencias de cada modulo y del bloque inferior en varias poses de la animacion."""
    poses = [("reposo", 0.0, 0.0, 0.0, 0.0), ("compuertas a medias, rueda medio alveolo", 0.5, 3.6, 0.5, 20.0),
             ("compuertas abiertas, rueda 13 alveolos", 1.0, 93.6, 1.0, 75.0), ("rueda 37.5 alveolos, cerradas", 0.0, 270.0, 0.0, 200.0)]
    lin = []
    for nom, f, ang, f4, am in poses:
        reposo(AN)
        for c in "RGB":
            AN.compuerta(c, f)
            AN.rueda(c, ang)
        AN.compuerta4(f4)
        AN.rev("Giro_mezclador", am)
        AN.refrescar()
        tot = []
        for c in "RGB":
            tot += interf(lambda n, c=c: n.endswith("_" + c))
        tot += interf(lambda n: n[:2] in ("B_", "C_", "D_", "H_", "H2", "I_", "J_", "se", "mo", "ej", "ho", "F_") and not n.endswith(("_R", "_G", "_B")))
        lin.append("%-45s interferencias: %s" % (nom, tot if tot else "ninguna"))
        print(lin[-1])
    reposo(AN)
    if salida:
        open(salida, "w", encoding="utf-8").write("\n".join(lin) + "\n")
    return lin
