"""usage: python rad_outside_picture.py   writes pictures/rad_bank.png, pictures/rad_belly.png"""
import os; os.environ['NOSTEP'] = '1'
import rad_outside as R, engine_picture as EP
A, B = R.main(); M, N = EP.cached(A, .02, .3), EP.cached(B, .02, .3)
EP.shot('rad_bank', lambda r: EP.put(r, M, EP.at(0, 0, 0)), (108, -225, 74), (18, -140, 20), 44)
EP.shot('rad_belly', lambda r: EP.put(r, N, EP.at(0, 0, 0)), (75, -190, -66), (24, -225, -46), 50)
