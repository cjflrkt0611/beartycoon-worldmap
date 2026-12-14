import sys; sys.path.insert(0,'.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import 칸6 as K
w=K.world(K.opA); Lm=K.light_map(w.b)
z=[p for p in K.sA if p in K.S.A and w.stand(p) and Lm.get(p,0)<1]
print(z)
s,_=w.reach([K.OUT]); print([p in s for p in z])
