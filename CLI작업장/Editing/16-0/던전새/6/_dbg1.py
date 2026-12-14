import sys; sys.path.insert(0,'.')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import 칸6 as K
w=K.world(set(K.S.INIT_OPEN)); s,_=w.reach([K.OUT])
print(len(s)); 
g=[p for p in s if 2739<=p[2]<=2743 and p[0]>=503]
print(sorted(g, key=lambda p:-p[0])[:10])
for x in range(503,516):
    print(x, [ (y, K.nm(w.b((x,y,2741)))) for y in range(71,78)])
