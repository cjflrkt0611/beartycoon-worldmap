"""광산 입구 시안 검사(광1·3·5~10). python 검사2.py 광N — 정본은 읽기만. 포탈 설 자리·걸어서 닿음·받침 없는 모래·물과 용암 샘·빛·사라지는 블록·흙 옆면"""
import sys,importlib.util; _n=sys.argv[1]; exec(open(_n+'.py',encoding='utf8').read().split("if __name__=='__main__'")[0])
흙옆면(l,V,A); V[:]=orphan(V,A); 뜬것걷기(V,A,O); 뜬것걷기(V,A,O)
Z=np.load(f'새_{_n}.npz',allow_pickle=True); print(_n,'저장본 칸',{k:Z[k].shape for k in Z.files})
S={'광1':(3234,90,3225),'광3':(1140,None,2492),'광5':(1050,None,1240),'광6':(4262,-7,1948),'광7':(4030,None,500),'광8':(3335,None,5215),'광9':(1895,None,4470),'광10':(2861,None,1335)}[_n]
if _n=='광6':
    g=[y for y in range(1,60) if not (TT['air']|TT['plant'])[V[y-1,S[2]-O[2],S[0]-O[0]]] and (TT['air']|TT['plant'])[V[y,S[2]-O[2],S[0]-O[0]]]]; S=(S[0],g[-1]+O[1],S[2])
if S[1] is None:
    c=V[:,S[2]-O[2],S[0]-O[0]]; so=(TT['air']|TT['plant'])[c]; 
    ys=[y for y in range(1,len(c)-2) if not so[y-1] and so[y] and so[y+1] and '_leaves' not in io.REG.names[int(c[y-1])]]; S=(S[0],(min(ys,key=lambda y:abs(y+O[1]-45)) if _n=='광5' else ys[-1] if _n not in('광3','광10') else ys[0])+O[1],S[2])
T={'포탈 자리':l.w(0,0,2),'굴 안쪽':l.w(0,0,8),'앞마당':l.w(0,0,-8)}; POT=l.w(0,0,2); air=TT['air'][V]
f=뜬것(V,A,O); print('뜬 것',len(f))
i=l.idx(0,0,2); print('포탈 자리',POT,'바닥',l.g(0,-1,2)); bad=[(u,h,v,l.g(u,h,v)) for u in range(-2,3) for v in range(0,5) for h in range(0,4) if u*u+(v-2)**2<=1.7**2 and not l.air(u,h,v)]; print('반지름 1.7칸·높이 4칸 안 막힌 칸',bad,'| 머리 위 빈 높이',next(h for h in range(0,12) if not l.air(0,h,2)),'| 빈 바닥',[(u,v) for u in(-1,0,1) for v in(1,2,3) if l.soft(u,-1,v)])
r1,D1=걷기(V,O,S,T); r0,D0=걷기(A,O,S,{}); print('출발',S,'걸음',r1)
E_=lambda D:{k:sum(1 for y,z,x in D if q(y,z,x)) for k,q in dict(서=lambda y,z,x:x<=1,동=lambda y,z,x:x>=V.shape[2]-2,북=lambda y,z,x:z<=1,남=lambda y,z,x:z>=V.shape[1]-2).items()}; print('상자 밖으로 이어지는 칸 전',E_(D0),'후',E_(D1))
ch=V!=A; lost=[k for k in D0 if k not in D1 and not ch[max(0,k[0]-3):k[0]+3,k[1]-1:k[1]+2,k[2]-1:k[2]+2].any()]; print('건드리지 않았는데 못 가게 된 칸',len(lost),[(c+O[0],a+O[1],b+O[2]) for a,b,c in lost[:4]])
N_=names(V); gr=np.isin(N_,['sand','red_sand','gravel']); u=gr[1:]&air[:-1]&(ch[1:]|ch[:-1]); print('받침 없는 모래·자갈',int(u.sum()))
for k in('water','lava'):
    w=N_==k; so=air|TT['plant'][V]; P=np.argwhere(w&ND.binary_dilation(ch,iterations=2)&~np.zeros_like(ch)); L=[]
    for a,b,c in P:
        for i,j,m in((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=(a+i,b+j,c+m)
            if all(0<=s<t for s,t in zip(q,V.shape)) and so[q]: L.append(((c+O[0],a+O[1],b+O[2]),bool(A[a,b,c]==V[a,b,c])))
    print(k,'바뀐 곳 둘레',len(P),'트인 옆·밑',len(L),'그 가운데 원래 있던 물',sum(q[1] for q in L),[q[0] for q in L if not q[1]][:5])
LV={'lantern':15,'soul_lantern':10,'shroomlight':15,'sea_lantern':15,'lava':15,'magma_block':3,'glowstone':15,'torch':14,'wall_torch':14,'amethyst_cluster':5,'ochre_froglight':15,'campfire':15}; pas=(TT['air']|TT['plant']|np.isin(np.array(io.REG.names+['?']).astype(str),['rail','lantern','soul_lantern','iron_chain','barrel','moss_carpet','amethyst_cluster','water']))[V]
lt=np.zeros(V.shape,np.int8); [lt.__setitem__(N_==k,v) for k,v in LV.items()]
for i in range(15):
    m=np.zeros_like(lt)
    for ax in(0,1,2):
        for s in(1,-1): m=np.maximum(m,np.roll(lt,s,ax)-1)
    lt=np.maximum(lt,np.where(pas,m,0))
sky=np.cumprod(pas[::-1],0)[::-1].astype(bool); near=[k for k in D1 if np.hypot(k[2]+O[0]-POT[0],k[1]+O[2]-POT[2])<22]; cn=ND.binary_dilation(ch,iterations=2); near=[k for k in near if cn[k]]; dk=[k for k in near if lt[k]==0 and not sky[k]]; print('바뀐 곳 바닥 가운데 빛 0인 바닥',len(dk),'/',len(near),[(c+O[0],a+O[1],b+O[2]) for a,b,c in dk[:5]])
c=np.argwhere(ch); print('바뀐 범위 X',c[:,2].min()+O[0],c[:,2].max()+O[0],'Y',c[:,0].min()+O[1],c[:,0].max()+O[1],'Z',c[:,1].min()+O[2],c[:,1].max()+O[2],'상자 끝 닿음',bool(ch[:,[0,-1]].any() or ch[:,:,[0,-1]].any() or ch[[0,-1]].any()))
u,k=np.unique(names(A[ch]),return_counts=True); print('사라지는 블록',sorted(zip(k.tolist(),u.tolist()),reverse=True)[:22])
