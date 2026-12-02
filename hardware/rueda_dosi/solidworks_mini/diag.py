# diagnostico: que miembros de la API responden en el enlace tardio
import win32com.client as w32, traceback, io, sys
out = io.StringIO()
def P(*a): print(*a, file=out)
try:
    sw = w32.Dispatch('SldWorks.Application')
    m = sw.ActiveDoc
    P('titulo', m.GetTitle, 'tipo', m.GetType)
    for n in ('FirstFeature','FeatureManager','Extension','SketchManager','GetFeatureCount','GetPartBox','SaveAs3','ClearSelection2','SelectionManager','EditUndo2'):
        try:
            v = getattr(m, n); P(n, 'OK', type(v).__name__)
        except Exception as e:
            P(n, 'NO', e)
    try:
        r = m.FirstFeature(); P('FirstFeature() ->', r)
    except Exception as e: P('FirstFeature() fallo', e)
    try:
        r = m.FirstFeature; P('FirstFeature prop ->', r)
    except Exception as e: P('FirstFeature prop fallo', e)
    try:
        fs = m.FeatureManager.GetFeatures(True); P('GetFeatures(True) ->', type(fs), len(fs) if fs else fs)
        for f in (fs or [])[:6]:
            P('  feat', f.Name, f.GetTypeName2())
    except Exception as e: P('GetFeatures fallo', e)
    try:
        P('GetFeatureCount', m.GetFeatureCount)
    except Exception as e: P('GetFeatureCount fallo', e)
    try:
        f = m.FeatureByPositionReverse(0); P('FeatureByPositionReverse(0)', f.Name)
    except Exception as e: P('FeatureByPositionReverse fallo', e)
    try:
        ext = m.Extension; P('Extension ok', type(ext).__name__)
        mp = ext.CreateMassProperty(); P('mass prop', mp)
    except Exception as e: P('ext fallo', e)
except Exception:
    P(traceback.format_exc())
open(r'C:\Users\Santiago\Downloads\rueda_dosi\solidworks_mini\diag.txt','w',encoding='utf-8').write(out.getvalue())
