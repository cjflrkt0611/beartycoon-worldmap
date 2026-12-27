from 짓기 import *; import collections
def L(f): d=np.load(f); return ids(d['keys'])[d['v']],tuple(int(q) for q in d['o'])
import 지금그림 as J
J.SC['로비']=('새벽녘',(2940,3370,2980,3350,60,215))
for f,sc in(('새벽안.npz','로비'),('동굴안.npz','굴'),('솎은숲_50.npz','큰고목')):
    V,O=L(f); A,OA=J.load(sc); print(f,V.shape,A.shape,O,OA)
    if V.shape!=A.shape: continue
    c=V!=A; print('바뀐',int(c.sum())); n=collections.Counter(NM[V[c]].tolist()); print(n.most_common(90)); o=collections.Counter(NM[A[c]].tolist()); print('없앤',o.most_common(60))
    w=np.argwhere(c); print('끝',[(int(w[:,a].min()),int(w[:,a].max())) for a in range(3)])
