"""꾸민 곳·새 자리마다 지금 정본에서: 서는 자리에서 한 칸 턱으로 걸어 나갈 수 있는 땅 넓이(둘레 70칸 창)와 퍼즐 자리들이 같은 땅인지. 읽기만. python 걸어닿나.py"""
import sys,os; H0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H0,H0+'/../48-0']
from 자리잡기 import *; from 있는것 import 있는; import json; H=H0; R_=70
def 하나(a):
    i,s=a; x,y,z=(int(v) for v in s['보기'][:3]); x0,x1,z0,z1=max(0,x-R_),min(6000,x+R_),max(0,z-R_),min(6000,z+R_); y0,y1=max(-64,y-36),y+36; V=rdw(x0,x1,z0,z1,y0,y1); nm=[str(n).split(':')[-1] for n in io.REG.names]
    ok=np.array([bool(TT['air'][k] or TT['plant'][k]) or n in('light','ladder','vine','snow','leaf_litter','moss_carpet') or n.endswith(('_carpet','_door','_button','_sign','torch','_fence_gate','pressure_plate','rail')) for k,n in enumerate(nm)]); 물=np.array([n in('water','seagrass','tall_seagrass','kelp','kelp_plant','lily_pad','bubble_column') for n in nm]); 나쁜=np.array([n=='lava' or n.endswith(('_fence','_wall','_leaves')) for n in nm])
    F=ok[V]; w=물[V]; W=F.copy(); W[:-1]&=F[1:]; W[1:]&=~F[:-1]&~나쁜[V[:-1]]; W[0]=False; st=np.zeros((3,3,3),bool); st[:,1,1]=[0,1,0]; st[:,0,1]=st[:,2,1]=st[:,1,0]=st[:,1,2]=True; L,n=ND.label(W,st)
    def 몇(p): X,Y,Z=(math.floor(v) for v in p[:3]); q=L[max(0,Y-y0-1):Y-y0+2,Z-z0-1:Z-z0+2,X-x0-1:X-x0+2]; return set(np.unique(q).tolist())-{0} if q.size else set()
    c=np.bincount(L.ravel()); m=max(몇(s['보기']),key=lambda k:c[k],default=0); ps={'곰':[s['곰자리']],**{k:(s[k] if isinstance(s[k][0],(list,tuple)) else [s[k]]) for k in('길','등','북','꽃','더미','돌','그루터기','가운데','본','판','발판','앉는곳','서는자리') if k in s and not(k=='더미' and s.get('모형') in('lily','weed'))}}; s['퍼즐']=='고리' and ps.update(고리=s['고리'])
    if s.get('모형') in('lily','weed'): ps.pop('곰')
    return i,s['퍼즐'],int(c[m]) if m else 0,int((L==m)[:,[0,-1],:].any()|(L==m)[:,:,[0,-1]].any()) if m else 0,[k for k,L_ in ps.items() for p in L_ if m not in 몇(p)]
if __name__=='__main__':
    with Pool(3) as p: R=p.map(하나,list({**있는(),**json.load(open(H+"/자리.json",encoding="utf8"))}.items()),chunksize=3)
    print('본 자리',len(R)); print('둘레가 막힌 땅(창 밖으로 못 나감)',[r[:3] for r in R if not r[3]]); print('퍼즐 자리가 다른 땅',[(r[0],r[1],r[4]) for r in R if r[4]])
