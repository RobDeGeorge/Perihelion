import os, sys; C = '/home/user/peri_x/cad'; sys.path.insert(0, C); os.chdir(C)
import sheet as K, fire as F
if __name__ == '__main__': K.load(); F.setup(); print('routes', F.routes(), flush=True); print(F.X.get('routed'))
