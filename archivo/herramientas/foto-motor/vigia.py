# RLR · Isla La Encantada — Ricardo López Reyero
# Vigía del Unreal de las fotos: corre los .py que llegan a $ISLA_UE/cola y deja lo que imprimen en .out. Así el editor se abre una sola vez.
#   Lo carga herramientas/unreal/abre.sh al abrir el editor.
import unreal, os, io, glob, sys, traceback, contextlib
_RLR = "Ricardo López Reyero"
Q = os.environ['ISLA_UE'] + '/cola'
sys.path.insert(0, os.environ['ISLA_UE'] + '/isla2/herramientas/unreal')
def _tick(dt):
    for f in sorted(glob.glob(Q + '/*.py')):
        t = f[:-3]; os.rename(f, t + '.run'); o = io.StringIO()
        try:
            with contextlib.redirect_stdout(o): exec(compile(open(t + '.run').read(), f, 'exec'), {'__name__': '__main__'})
        except BaseException: o.write('\nFALLO\n' + traceback.format_exc())
        open(t + '.tmp', 'w').write(o.getvalue()); os.rename(t + '.tmp', t + '.out')
if not hasattr(unreal, '_vigia'): unreal._vigia = unreal.register_slate_post_tick_callback(_tick); open(Q + '/lista', 'w').write('1')
