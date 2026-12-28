from 공 import *
import pathlib,공통 as CC
R=pathlib.Path(__file__).resolve().parents[1]
for p in list(R.glob('31-3/*.npz'))+list(R.glob('32-0/합*.npz'))+list(R.glob('33-0/합*.npz')):
    try: z=np.load(p,allow_pickle=True); c=z['c']
    except Exception: continue
    if c.ndim!=2 or c.shape[1]!=3: continue
    m=((abs(c[:,0]-3228)<=3)&(abs(c[:,2]-3231)<=3)|(abs(c[:,0]-3533)<=3)&(abs(c[:,2]-3086)<=3))&(c[:,1]<125)
    if m.any(): print(p.parent.name,p.name,int(m.sum()),c[m][:3].tolist(),str(z['keys'][z['a'][m][0]])[:60])
def cmp(d,t):
    f=lambda a:CC.C.load_box(pathlib.Path(a),3072,3584,3072,3584,60,160)[:100,:512,:512]
    A=f(d); V=f(CC.L.AR); q=A!=V; print(t,'다른 칸',int(q.sum())); return A,V,q
A,V,q=cmp(R.parent/'백업/15-1/31-3_언덕손질_전/region','31-3 언덕손질 전 → 지금')
B=CC.C.load_box(R.parent/'백업/15-1/33-0_분수깃발_전/region',3072,3584,3072,3584,60,160)[:100,:512,:512]
K=np.array(io.REG.keys+['?']).astype(str)
z=np.load(R/'31-3/합_언덕손질.npz',allow_pickle=True); c=z['c']; m=(c[:,0]>=3072)&(c[:,0]<3584)&(c[:,2]>=3072)&(c[:,2]<3584)&(c[:,1]>=60)&(c[:,1]<160); own=np.zeros(A.shape,bool); own[c[m,1]-60,c[m,2]-3072,c[m,0]-3072]=1
d=(A!=B)&~own; l,n=ND.label(ND.binary_dilation(d,np.ones((3,3,3)))); print('제 목록 밖에서 바뀐 칸(어제 20:06~22:40)',int(d.sum()),'덩이',n)
for i,s in enumerate(ND.find_objects(l),1):
    w=d[s]&(l[s]==i); C=collections.Counter((x.split('[')[0][10:]+'→'+y.split('[')[0][10:]) for x,y in zip(K[A[s][w]],K[B[s][w]])); print('  ',int(w.sum()),'x',s[2].start+3073,s[2].stop+3070,'y',s[0].start+61,s[0].stop+58,'z',s[1].start+3073,s[1].stop+3070,C.most_common(4))
    if i>25: break
print([K[V[y-60,3231-3072,3228-3072]] for y in(122,121,112,104,95,90)]); print([K[V[y-60,3086-3072,3533-3072]] for y in(88,87,85,80,73)])
