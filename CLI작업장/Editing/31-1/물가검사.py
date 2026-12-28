"""시안 검사: 걷기(문·지붕·층집), 뜬 조각, 옛 건물·고목 바뀜, 골목 턱, 밤빛"""
import sys,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('안_물가.npz'); d=np.load('_자리.npz'); o=d['o']; X0,Y0,Z0=O; A=ids(d['keys'])[d['v'][:V.shape[0],Z0-o[2]:Z0-o[2]+V.shape[1],X0-o[0]:X0-o[0]+V.shape[2]]]; Q_=np.load('_골목.npz'); LN,ART=Q_['LN'],Q_['ART']; KP=np.unpackbits(Q_['KP'])[:V.size].reshape(V.shape).astype(bool); ch=V!=A
print('고목 바뀐 칸',int((ch&KP).sum()),'옛 건물 자리 바뀐 칸(지면 위)',int((ch&ART[None]).sum()))
c=np.argwhere(LN); nm=Nm(V); 
def start(V,x,z):
    N=NM[V[:60,z-Z0,x-X0]]; ys=[y for y in range(1,57) if N[y-1] not in('air','lantern') and N[y] in PLN and N[y+1] in PLN]; return (ys[0],z-Z0,x-X0)
GR=Q_['GR']; s0=next((int(GR[z-Z0,x-X0])+1-Y0,z-Z0,x-X0) for x,z in((1396,2885),(1405,2905),(1408,2920),(1397,2880)) if NM[V[GR[z-Z0,x-X0]+1-Y0,z-Z0,x-X0]]=='air' and LN[z-Z0,x-X0]); D,st=walk(V,s0); DA,_=walk(A,start(A,1430,2905)); H=json.load(open('_집.json')); bad=[]; rf=[]
class E: pass
for x,z,f,w,l,fl,y,roof,hh,jut in H:
    F_=Fr(E,x,y,z,f); X,Z=F_.w(0,1); X2,Z2=F_.w(0,2); ok=max(D[y+1-Y0,Z-Z0,X-X0],D[y+1-Y0,Z2-Z0,X2-X0])>=0
    if not ok: bad.append((x,y,z,f))
    if fl>1: 
        q=[D[y+1+4*k-Y0,b-Z0,a-X0] for k in range(1,fl) for a,b in(F_.w(0,3),F_.w(0,2),F_.w(-1,2),F_.w(-1,3))]
        ups=[max(q[i:i+4])>=0 for i in range(0,len(q),4)]; 
        if ok and not all(ups): rf.append(('위층',x,y,z,f,ups))
    if roof=='마당' and ok and max(D[y+hh+1-Y0,b-Z0,a-X0] for a,b in(F_.w(0,2),F_.w(0,3),F_.w(-1,2)))<0: rf.append(('지붕',x,y,z,f))
print('집',len(H),'문 못 감',len(bad),bad[:12]); json.dump(sorted(set(map(tuple,(json.load(open('_빼기.json')) if __import__('os').path.exists('_빼기.json') else [])))|{(b[0],b[2],b[3]) for b in bad}|{(b[1],b[3],b[4]) for b in rf}),open('_빼기.json','w')) if len(sys.argv)>1 and len(bad)<15 else 0; print('위층·지붕 못 감',len(rf),rf[:8])
T=json.load(open('_층집.json')); print('층집 문 앞',[(t[0],bool((D[t[0]-Y0:t[0]+4-Y0,t[3][2]-1-Z0:t[3][2]+2-Z0,t[3][0]-1-X0:t[3][0]+2-X0]>=0).any())) for t in T])
lost=(DA>=0)&(D<0)&st; far=(DA>=0)&~ch&(D<0)&st; print('전에 가던 옛 건물 자리 중 못 가게 된 칸',int((far&ART[None]).sum()),'그 밖',int((far&~ART[None]).sum()))
S=np.ones((3,3,3),bool); so=solidmask(V); N=Nm(V); so&=~(N.isin(STAND+['vine','snow'])); l,n=ND.label(so,S); an=np.zeros(n+1,bool); an[0]=1
for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
wl=np.zeros(n+1,bool); wl[np.unique(l[-14-Y0][ND.binary_dilation(N.isin(['water'])[-14-Y0])])]=1; print('물에 뜬 배',int((~an&wl).sum())); an|=wl; f=~an[l]; print('뜬 칸',int(f.sum()),collections.Counter(NM[V[f]].tolist()).most_common(5),[(int(x+X0),int(y+Y0),int(z+Z0)) for y,z,x in np.argwhere(f)[:4]])
GR=Q_['GR']; i,j=np.nonzero(LN); y=GR[i,j]+1-Y0; g=np.where(LN,GR,-99); t=np.concatenate([abs(g[1:]-g[:-1])[(g[1:]>-99)&(g[:-1]>-99)],abs(g[:,1:]-g[:,:-1])[(g[:,1:]>-99)&(g[:,:-1]>-99)]]); print('골목 턱 2칸↑',int((t>1).sum()),'/',len(t),'골목에서 못 가는 칸',int((D[y,i,j]<0).sum()),[(int(b)+X0,int(a)+Z0,NM[V[c,a,b]]) for a,b,c in zip(i,j,y) if D[c,a,b]<0][::9][:12])
L=light(V); q=L[y,i,j]; print('골목 밤빛: 0인 칸',int((q==0).sum()),'/',len(q),'평균',q.mean().round(1)); print('받침 없는 것',support(V.copy(),ch))
