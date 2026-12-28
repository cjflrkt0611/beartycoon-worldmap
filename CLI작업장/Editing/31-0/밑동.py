"""잎을 잃은 줄기 찾기: 줄기 덩이마다 둘레 잎 수 전 ↔ 지금(지운 뒤)"""
import sys,time; sys.path.insert(0,'../26-0'); from 공통 import *; t=time.time()
d=np.load('_숲후.npz'); o=d['o']; V=ids(d['keys'])[d['v'][:75]]; A=C.load_box(Path('솎기전'),600,1420,2500,3240,-30,45); N=np.array(io.REG.names); S=np.ones((3,3,3),bool)
wd=np.array([a.endswith(('_log','_wood')) and not a.startswith(('dark_oak_wood',)) for a in N]); lf=np.array([a.endswith('_leaves') for a in N]); W=wd[V]; l,k=ndi.label(W,S); z=np.bincount(l.ravel()); LV,LA=lf[V],lf[A]; sl=ndi.find_objects(l); out=[]
import json; H=[(e['자리'],e['크기'],e['이름']) for e in json.load(open(WS/'QA/22-8/건물재기.json',encoding='utf8'))]
for i,s in enumerate(sl,1):
    if z[i]<6: continue
    s=tuple(slice(max(a.start-3,0),a.stop+3) for a in s); m=ndi.binary_dilation(l[s]==i,S,iterations=3); a,b=int(LA[s][m].sum()),int(LV[s][m].sum()); wa=int(wd[A[s]][m].sum()); wv=int(W[s][m].sum())
    x,y,zz=s[2].start+3+600,s[0].start+3-30,s[1].start+3+2500
    nr=[h[2] for h in H if abs(h[0][0]-x-5)<h[1][0]/2+8 and abs(h[0][2]-zz-5)<h[1][2]/2+8]
    if a>40 and b<.35*a or b==0 and z[i]>=6 and a==0: out.append((x,y,zz,[q.stop-q.start-6 for q in(s[2],s[0],s[1])],int(z[i]),'잎',a,'→',b,'나무칸',wa,'→',wv,nr))
print(len(out),round(time.time()-t),'초'); [print(q) for q in sorted(out,key=lambda q:-q[4])[:60]]
