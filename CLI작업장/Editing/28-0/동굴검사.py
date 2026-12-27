"""화산 속 시안 검사: 걸어 닿기, 새는 용암, 뜬 덩이, 상자 끝 + 집이 가장 많이 보이는 그림 자리"""
from 짓기 import *; import json; from collections import deque; d=np.load('동굴안.npz'); V=ids(d['keys'])[d['v']]; O=tuple(int(q) for q in d['o']); N=NM[V]; g=np.load('_동굴안_길.npz'); G,RD=g['G'],g['RD']; H=json.load(open('_굴집.json')); S=json.load(open('_노점.json')); HH,ZZ,XX=V.shape
PASS=np.isin(N,['air','ladder','lantern','iron_chain','white_carpet','spruce_door']); LAD=N=='ladder'; hot=np.isin(N,['lava','campfire'])
st=np.zeros(V.shape,bool); st[1:-1]=(~PASS[:-2]&~hot[:-2]|LAD[1:-1])&PASS[1:-1]&PASS[2:]; half=np.char.endswith(N.astype(str),'_slab')
def bfs(s,ban=None):
    D=np.full(V.shape,-1,np.int32); D[s]=0; q=deque([s])
    while q:
        y,i,j=q.popleft()
        for a,c in((1,0),(-1,0),(0,1),(0,-1)):
            for dy in(1,0,-1,-2,-3):
                n=(y+dy,i+a,j+c)
                if 0<=n[0]<HH-3 and 0<=n[1]<ZZ and 0<=n[2]<XX and st[n] and D[n]<0:
                    if dy==1 and not PASS[y+2,i,j]: continue
                    if dy<0 and not PASS[n[0]:y+2,n[1],n[2]].all(): continue
                    D[n]=D[y,i,j]+1; q.append(n)
        if LAD[y,i,j]:
            for dy in(1,-1):
                n=(y+dy,i,j)
                if PASS[n] and D[n]<0: D[n]=D[y,i,j]+1; q.append(n)
    return D
p=np.argwhere(RD); a=p[np.hypot(p[:,1]+O[0]-1064,p[:,0]+O[2]-1158).argmin()]; y=int(G[tuple(a)])-O[1]+1
while not st[y,a[0],a[1]]: y+=1
D=bfs((y,a[0],a[1])); near=lambda x,yy,z,r=2:(lambda t:int(t[t>=0].min()) if (t>=0).any() else -1)(D[max(0,yy-O[1]-1):yy-O[1]+3,z-O[2]-r:z-O[2]+r+1,x-O[0]-r:x-O[0]+r+1])
hh=[near(x,yy,z) for x,yy,z,f,l in H]; print('굴집',len(H),'위층',sum(l>0 for *_,l in H),'닿음',sum(q>=0 for q in hh),'못 닿음',[(H[i][:3],H[i][4]) for i,q in enumerate(hh) if q<0]); print('노점 닿음',sum(near(x,yy,z,4)>=0 for x,yy,z in S),'/',len(S)); print('북문까지',near(1075,71,1040,3),'윗굴',near(1122,82,1050,5),'온천',near(1020,75,1052,6),'화덕',near(1008,65,1096,5))
lv=N=='lava'; ail=N=='air'; e=np.zeros(V.shape,bool); e[1:]|=lv[1:]&ail[:-1]
for ax in(1,2):
    for sg in(1,-1): e|=lv&np.roll(ail,sg,ax)
e&=(np.arange(HH)[:,None,None]+O[1]>50); zz,xx=np.mgrid[0:ZZ,0:XX]; e&=(np.hypot(xx+O[0]-1070,zz+O[2]-1102)>9)[None]; A0=np.load('지금_동굴.npz'); A0=NM[ids(A0['keys'])[A0['v'][O[1]+64:O[1]+64+HH,O[2]-780:O[2]-780+ZZ,O[0]-820:O[0]-820+XX]]]; e&=~((A0=='lava')&ND.binary_dilation((A0=='air'))); c=np.argwhere(e); q_=N[72-O[1]:78-O[1],1085-O[2]:1100-O[2],1112-O[0]:1132-O[0]]; print(np.unique(q_,return_counts=True)); print('가운데 줄기 밖 흐를 수 있는 용암 칸',len(c),sorted({(int(k[2])+O[0]>>3<<3,int(k[1])+O[2]>>3<<3) for k in c}))
so=~ail&~lv; l,n=ND.label(so); sz=np.bincount(l.ravel()); sz[0]=0; q=np.nonzero((sz>0)&(np.arange(len(sz))!=sz.argmax()))[0]; print('떨어진 덩이',len(q),'칸',int(sz[q].sum()),'큰 것',[(int(sz[k]),[(s.start+o) for s,o in zip(ND.find_objects((l==k).astype(np.int8))[0],(O[1],O[2],O[0]))]) for k in q[np.argsort(-sz[q])][:6]])
def clear(e,t):
    n=int(np.linalg.norm(np.subtract(t,e))*2); s=np.linspace(0,1,n+1)[:-3,None]; w=np.floor(np.array(e)+s*np.subtract(t,e)-np.array(O)).astype(int); return ail[w[:,1],w[:,2],w[:,0]].all()
EY=[]; T=[(x+.5,yy+2.5,z+.5) for x,yy,z,f,l in H]+[(x+.5,yy+3.5,z+.5) for x,yy,z in S]; r=np.random.default_rng(1); used=[]
for nm,cx,cz in(('장터굴',1124,1093),('남동 살림굴',1106,1141),('대장간굴',1000,1097),('남서 살림굴',1016,1144),('북쪽 어귀와 온천',1040,1044)):
    c=p[np.hypot(p[:,1]+O[0]-cx,p[:,0]+O[2]-cz)<34]; c=c[r.permutation(len(c))[:160]]; best=(-1,)
    for i,j in c:
        for up in(4.6,8):
            e_=(j+O[0]+.5,float(G[i,j])+up,i+O[2]+.5); vis=[t for t in T if 7<np.linalg.norm(np.subtract(t,e_))<48 and clear(e_,t)]
            for an in range(0,360,30):
                u=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))]); sc=0
                for t in vis:
                    v=np.array([t[0]-e_[0],t[2]-e_[2]]); m=np.linalg.norm(v); sc+=(v@u/m>.74)*(1.4 if m<28 else .8)
                f=min([k for k in range(1,14) if not ail[int(e_[1])-O[1],int(e_[2]+u[1]*k)-O[2],int(e_[0]+u[0]*k)-O[0]]]+[14]); sc-=(f<9)*3
                if sc>best[0]: best=(sc,e_,u)
    e_,u=best[1:]; EY.append((nm,[round(q,1) for q in e_],[round(e_[0]+30*u[0],1),round(e_[1]-4,1),round(e_[2]+30*u[1],1)],92)); print(nm,round(best[0],1),EY[-1][1])
EY=[('북쪽 높은 곳에서',(1072,100,1066),(1070,58,1128),98),('못 위 돌다리에서 대장간 쪽',(1062,79,1083),(1000,72,1098),90)]+EY; json.dump(EY,open('_굴눈.json','w',encoding='utf8'),ensure_ascii=False)
