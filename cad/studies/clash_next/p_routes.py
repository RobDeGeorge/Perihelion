import os, sys; C = '/home/user/peri_x/cad'; sys.path.insert(0, C); os.chdir(C)
import sheet as K, plumb as PL
if __name__ == '__main__': K.load(); PL.setup(); print('routes', PL.routes(), flush=True); print('bad', PL.X.get('routed'))
