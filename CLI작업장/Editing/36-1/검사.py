"""두 시안 검사: 포탈 설 자리, 걸어 들어가기(전·후), 받침 없는 모래·자갈, 물 샘, 어두운 칸, 이웃 잃은 것. 정본은 읽지 않고 새_*.npz 와 A 만 봄"""
import sys; n=sys.argv[1]
if n=='광4': from 광4 import *; S=(4984,-5,2895); T={'포탈':(4974,-5,2863),'굴 안쪽':(4974,-5,2858),'그늘막':(4966,-4,2873),'서쪽 들':(4940,-5,2885),'동쪽 들':(4995,-5,2885)}; POT=(4974,-5,2863)
else: from 던1 import *; S=(3403,74,3176); T={'포탈':(3411,75,3146),'문 안쪽':(3411,75,3143),'서쪽 홀':(3385,74,3155),'동쪽 홀':(3425,74,3160)}; POT=(3411,75,3146)
at=lambda V,x,y,z:io.REG.names[int(V[y-O[1],z-O[2],x-O[0]])]
x,y,z=POT; print('포탈 바닥',at(V,x,y-1,z),'| 위 두 칸',at(V,x,y,z),at(V,x,y+1,z)); bad=[(x+a,y+h,z+b,at(V,x+a,y+h,z+b)) for a in(-2,-1,0,1,2) for b in(-1,0,1) for h in range(0,3) if a*a+b*b<=1.7**2 and not TT['air'][int(V[y+h-O[1],z+b-O[2],x+a-O[0]])]]; print('반지름 1.7칸 안 막힌 칸',bad)
bd=[(x+a,y-1,z+b) for a in(-1,0,1) for b in(-1,0,1) if TT['air'][int(V[y-1-O[1],z+b-O[2],x+a-O[0]])]]; print('포탈 둘레 빈 바닥',bd)
r1,D1=걷기(V,O,S,T); r0,D0=걷기(A,O,S,T); print('걸음 전',r0); print('걸음 후',r1)
ch=V!=A; lost=[k for k in D0 if k not in D1 and not ch[max(0,k[0]-3):k[0]+3,k[1]-1:k[1]+2,k[2]-1:k[2]+2].any()]; print('건드리지 않았는데 못 가게 된 칸',len(lost),[(c+O[0],a+O[1],b+O[2]) for a,b,c in lost[:5]])
back=[]; 
N_=names(V); gr=np.isin(N_,['sand','red_sand','gravel','suspicious_sand']); u=gr[1:]&TT['air'][V[:-1]]&(ch[1:]|ch[:-1]); print('받침 없는 모래·자갈',int(u.sum()),[tuple(int(q) for q in (p[2]+O[0],p[0]+1+O[1],p[1]+O[2])) for p in np.argwhere(u)[:5]])
w=N_=='water'; op=0
for a,b,c in np.argwhere(w&ND.binary_dilation(ch,iterations=2)): op+=sum(TT['air'][int(V[a+i,b+j,c+k])] for i,j,k in((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)))
print('바뀐 곳 물의 트인 옆·밑',op)
# 블록 빛: 등에서 퍼지는 빛(칸마다 1씩 줄어듦)
LV={'lantern':15,'campfire':15,'ochre_froglight':15,'verdant_froglight':15,'cave_vines':14,'cave_vines_plant':14}; pas=(TT['air']|TT['plant']|np.isin(np.array(io.REG.names+['?']).astype(str),['rail','lantern','iron_chain','cave_vines','cave_vines_plant','campfire','barrel','oak_fence','dark_oak_fence','moss_carpet']))[V]
lt=np.zeros(V.shape,np.int8)
for k,v in LV.items():
    m=N_==k; m&=np.array(['berries=false' not in q for q in io.REG.keys]+[True])[V]; lt[m]=v
for i in range(15):
    m=np.zeros_like(lt)
    for ax in(0,1,2):
        for s in(1,-1): m=np.maximum(m,np.roll(lt,s,ax)-1)
    lt=np.maximum(lt,np.where(pas,m,0))
sky=np.cumprod(pas[::-1],0)[::-1].astype(bool)
dk=[k for k in D1 if lt[k]==0 and not sky[k] and np.hypot(k[2]+O[0]-POT[0],k[1]+O[2]-POT[2])<22]; print('포탈 22칸 안 빛 0인 바닥',len(dk),'/',sum(np.hypot(k[2]+O[0]-POT[0],k[1]+O[2]-POT[2])<22 for k in D1),[(c+O[0],a+O[1],b+O[2]) for a,b,c in dk[:6]])
c=np.argwhere(ch); print('바뀐 범위 X',c[:,2].min()+O[0],c[:,2].max()+O[0],'Y',c[:,0].min()+O[1],c[:,0].max()+O[1],'Z',c[:,1].min()+O[2],c[:,1].max()+O[2])
u,k=np.unique(names(A[ch]),return_counts=True); print('사라지는 블록',sorted(zip(k.tolist(),u.tolist()),reverse=True)[:14])
