from 공 import *
import inspect
for f in (pic,Sc,walk): print(inspect.getsourcefile(f)); print(inspect.getsource(f)[:3500]); print('---')
t=CC.C.tables(); print({k:type(v) for k,v in t.items()}); print(inspect.getsource(CC.C.tables)[:3000])
