"""던전 시안 검사: python 던검사.py 던N — 포탈 자리 빈칸·바닥, 상자 끝에서 걸어 닿음, 못 가게 된 칸, 물, 빛, 지워지는 것"""
import sys; _n=sys.argv[1]; exec(open(_n+'.py',encoding='utf8').read().split("if __name__=='__main__'")[0])
if _n=='던1': POT=(3411,75,3146)
else: V[:]=np.where((V!=A)|~TT['plant'][A],V,A); 뜬것걷기(V,A,O); 뜬것걷기(V,A,O)
Z=np.load('새_'+_n+'.npz',allow_pickle=True); f=뜬것(V,A,O); ch=V!=A; print('==',_n,'바뀐 칸',int(ch.sum()),'뜬 것',len(f),f[:4])
px,py,pz=POT; ax=PO[4] if PO else 'z'; nn=np.array([ax[0],ax[1]],float) if not isinstance(ax,str) else np.array([0,1.] if ax=='z' else [1.,0]); so=TT['air'][V]|TT['plant'][V]|np.isin(names(V),['moss_carpet','pale_moss_carpet','vine'])
rr=np.array([nn[1],-nn[0]]); bad=[]; fl=[]
for a in range(-5,6):
    for b in range(-5,6):
        for h in range(0,8):
            s=np.array([a,b])@rr; t=np.array([a,b])@nn; x,y,z=px+a,py+h,pz+b
            if abs(t)<=1. and (s/2.6)**2+((h+.5-3.8)/3.8)**2<=1 and not so[y-O[1],z-O[2],x-O[0]]: bad.append((x,y,z,io.REG.names[V[y-O[1],z-O[2],x-O[0]]]))
            if h==0 and abs(t)<=1.2 and abs(s)<=1.6 and so[y-1-O[1],z-O[2],x-O[0]]: fl.append((x,z))
print('포탈 자리',POT,'타원(폭 5.2·높이 7.6) 안 막힌 칸',len(bad),bad[:4],'빈 바닥',fl)
g=lambda D:dict(서=sum(k[2]<=1 for k in D),동=sum(k[2]>=V.shape[2]-2 for k in D),북=sum(k[1]<=1 for k in D),남=sum(k[1]>=V.shape[1]-2 for k in D))
_,D1=걷기(V,O,POT,{}); print('포탈에서 걸어 이어지는 칸',len(D1),'상자 끝',g(D1))
def rev(V_,E): # 상자 끝에서 들어올 수 있는지: 끝 칸 가운데 하나에서 출발해 포탈까지
    out=None
    for k in E[:12]:
        q,D=걷기(V_,O,(k[2]+O[0],k[0]+O[1],k[1]+O[2]),{'p':POT})
        if q['p'] is not None and (out is None or q['p']<out[0]): out=(q['p'],(k[2]+O[0],k[0]+O[1],k[1]+O[2]),D)
    return out
E=[k for k in D1 if k[1]<=1 or k[2]<=1 or k[1]>=V.shape[1]-2 or k[2]>=V.shape[2]-2]; E=[E[i] for i in np.linspace(0,len(E)-1,min(12,len(E))).astype(int)] if E else [max(D1,key=D1.get)]
o=rev(V,E); print('밖에서 포탈까지 걸음',o and o[:2])
if o:
    _,D0=걷기(A,O,o[1],{}); lost=[k for k in D0 if k not in o[2] and not ch[max(0,k[0]-3):k[0]+3,k[1]-1:k[1]+2,k[2]-1:k[2]+2].any()]; print('건드리지 않았는데 못 가게 된 칸',len(lost),[(c+O[0],a+O[1],b+O[2]) for a,b,c in lost[:3]])
N_=names(V); air=TT['air'][V]; gr=np.isin(N_,['sand','red_sand','gravel']); u=gr[1:]&air[:-1]&(ch[1:]|ch[:-1]); print('받침 없는 모래',int(u.sum()),end=' ')
for k in('water','lava'):
    w=N_==k; L=[]
    for a,b,c in np.argwhere(w&ND.binary_dilation(ch,iterations=1)):
        for i,j,m in((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=(a+i,b+j,c+m)
            if all(0<=s<t for s,t in zip(q,V.shape)) and so[q] and not (TT['air'][A[q]] and A[a,b,c]==V[a,b,c]): L.append((c+O[0],a+O[1],b+O[2])); break
    print('| 새로 샐',k,len(L),L[:3],end=' ')
print(); LV={'lantern':15,'soul_lantern':10,'shroomlight':15,'sea_lantern':15,'lava':15,'glowstone':15,'pearlescent_froglight':15,'verdant_froglight':15,'ochre_froglight':15,'crying_obsidian':10,'amethyst_cluster':5,'end_rod':14,'cave_vines':14,'candle':3,'torch':14,'wall_torch':14}
pas=(TT['air']|TT['plant']|np.isin(np.array(io.REG.names+['?']).astype(str),['lantern','soul_lantern','iron_chain','amethyst_cluster','water','purple_stained_glass','ladder','dark_oak_fence','pale_oak_fence','spruce_slab']))[V]; lt=np.zeros(V.shape,np.int8)
for k,v in LV.items(): lt[N_==k]=v
for i in range(15):
    m=np.zeros_like(lt)
    for ax_ in(0,1,2):
        for s in(1,-1): m=np.maximum(m,np.roll(lt,s,ax_)-1)
    lt=np.maximum(lt,np.where(pas,m,0))
sky=np.cumprod(pas[::-1],0)[::-1].astype(bool); cn=ND.binary_dilation(ch,iterations=2); nr=[k for k in D1 if cn[k]]; dk=[k for k in nr if lt[k]==0 and not sky[k]]; print('새 바닥 가운데 빛 0',len(dk),'/',len(nr),[(c+O[0],a+O[1],b+O[2]) for a,b,c in dk[:4]])
c=np.argwhere(ch); print('범위 X',c[:,2].min()+O[0],c[:,2].max()+O[0],'Y',c[:,0].min()+O[1],c[:,0].max()+O[1],'Z',c[:,1].min()+O[2],c[:,1].max()+O[2],'상자 끝 닿음',bool(ch[:,[0,-1]].any() or ch[:,:,[0,-1]].any() or ch[[0,-1]].any()))
u,k=np.unique(names(A[ch]),return_counts=True); print('사라지는 것',[(int(a),b) for a,b in sorted(zip(k.tolist(),u.tolist()),reverse=True)[:14]],'| 상자류',[(b,int(a)) for a,b in zip(k,u) if b in('chest','barrel','lectern','spawner','command_block','sign') or 'command' in b])
