"""검사.py <목록 npz> <상자> : 이음·받침·뜬 것·물 / 걷기(닿음, 갇힘) / 문·밤빛 / 투어 자리. 결과 검2/_검_<상자>.json"""
from 공용 import *; import re,glob; from scipy.sparse.csgraph import connected_components as CC
lst,n=sys.argv[1:3]; b=BX[n]; t0=time.time(); A,V,O=view(b,lst); ch=A!=V; at=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2]); N=np.array(io.REG.names); R={}
SC.get=lambda w,q:(A if q=='전' else V,{}); SC.org=lambda w:O
print('=====',n,V.shape,'바뀐 칸',int(ch.sum()),f'{time.time()-t0:.0f}s',flush=True); o=SC.run(n)
for k,v in o.items():
    if k in('엔티티 유령','엔티티 겹침','엔티티 종류 다름') or not v: continue
    if k=='엔티티 빠짐': v=[q for q in v if ch[q[0][1]-O[1],q[0][2]-O[2],q[0][0]-O[0]]]; R['be']=[[*map(int,q[0]),str(q[1])] for q in v]; print('  새 엔티티',len(v)); continue
    R[k]=v; print(f'  {k}: {len(v)}',v[:6])
print(f'상태 {time.time()-t0:.0f}s',flush=True)
def home(U):
    G,idx,st,h=K.graph(U); k,l=CC(G,directed=True,connection='strong'); s=int(np.bincount(l).argmax()); seed=int(np.nonzero(l==s)[0][0]); F,B=K.reach(G,idx,seed); return F,B,st
F0,B0,s0=home(A); F,B,st=home(V); w=ND.binary_dilation(ch.any(0),iterations=2); print('설 자리',int(s0.sum()),int(st.sum()),'닿음',int(F0.sum()),'→',int(F.sum()),'갇힘',int((F0&~B0).sum()),'→',int((F&~B).sum()))
def groups(q,t,top=12):
    l,k=ND.label(q,np.ones((3,3,3))); z=np.bincount(l.ravel(),minlength=k+1); ob=ND.find_objects(l); L_=[]
    for i in np.argsort(-z[1:])[:400]+1:
        if k==0: break
        m=np.argwhere(l[ob[i-1]]==i)+[s.start for s in ob[i-1]]; c=m[len(m)//2]; L_.append((int(z[i]),at(c),str(N[V[c[0]-1,c[1],c[2]]])))
    print(f'  {t}: 칸 {int(q.sum())} 곳 {k}',L_[:top]); R[t]=L_
groups(F&~B&~(F0&~B0)&w[None],'새로 갇힘'); groups(st&~F&~s0&w[None],'새로 생긴 못 닿는 자리',10); groups(F0&B0&st&~(F&B),'전엔 다니던 자리')
dr=K.tab(lambda n,p:n.endswith('_door') and p['half']=='lower'); d=dr[V]; print('  문',int(d.sum()),'닿음',int((d&F).sum()),'전',int((dr[A]&F0).sum()))
ld=K.tab(lambda n,p:n=='ladder')[V]&ch; print('  새 사다리',int(ld.sum()),'닿음',int((ld&F).sum())); cp=K.tab(lambda n,p:n.endswith('_carpet') and n!='moss_carpet')[V]&ch; print('  새 카펫',int(cp.sum()),'닿음',int((cp&F).sum()),[at(p) for p in np.argwhere(cp&~F)][:6])
# 새 흙·돌 열이 둘레보다 솟음 / 땅속 빈칸
sol=~K.tabs()['pas'][V]; nat=K.tab(lambda n,p:n in('dirt','grass_block','coarse_dirt','sand','red_sand','podzol','rooted_dirt'))[V]&ch; q=np.argwhere(nat); 
g=lambda U:(lambda s:np.where(s.any(0),s.shape[0]-1-np.argmax(s[::-1],0),0))(K.tab(lambda n,p:n in('dirt','grass_block','coarse_dirt','sand','red_sand','podzol','rooted_dirt','stone','andesite','terracotta','sandstone','gravel','moss_block','orange_terracotta','packed_mud'))[U]); gv=g(V); md=ND.median_filter(gv,9); up=np.zeros(gv.shape,bool); up[q[:,1],q[:,2]]=1; tl=up&(gv-md>=3)&nat[gv,np.arange(gv.shape[0])[:,None],np.arange(gv.shape[1])[None]]; ga=g(A); tl&=(ga-ND.median_filter(ga,9)<3); print('  솟은 새 흙 열',int(tl.sum()),[(int(x)+O[0],int(gv[z,x])+O[1],int(z)+O[2]) for z,x in np.argwhere(tl)[::max(1,int(tl.sum())//8)]][:8]); R['솟은 흙']=[(int(x)+O[0],int(gv[z,x])+O[1],int(z)+O[2]) for z,x in np.argwhere(tl)]
hol=~sol&~K.is_('water','lava')[V]; hol[1:]&=True; cov=np.zeros(V.shape,bool); s2=np.maximum.accumulate((sol&~K.tab(lambda n,p:n.endswith(('_leaves','_wool','_log','_wood'))) [V])[::-1],0)[::-1]; under=hol&s2&ch&~st; l,k=ND.label(under); print('  가려진 새 빈칸(못 서는)',int(under.sum()),k)
print(f'걷기 {time.time()-t0:.0f}s',flush=True)
hi=min(V.shape[0],int(np.nonzero(ch.any((1,2)))[0].max())+4); lo=max(0,int(np.nonzero(ch.any((1,2)))[0].min())-4); z_=ND.binary_dilation(ch.any(0),iterations=2)[None]; full_=K.tabs()['full']; air=K.tab(lambda n,p:n in('air','short_grass','short_dry_grass','fern','leaf_litter') or n.endswith('_carpet'))
def dark(U,F_): U=U[lo:hi]; L1=LI.light(U); sp=np.zeros(U.shape,bool); sp[1:-1]=full_[U[:-2]]&air[U[1:-1]]&air[U[2:]]; q=sp&F_[lo:hi]&z_; return L1,sp,q
if n in('돌무지','마을','호수','서','북서','북동','남동','남'):
    L0,sp0,q0=dark(A,F0); L1,sp1,q1=dark(V,F); print('  빛0',f'{(q0&(L0==0)).sum()/max(1,q0.sum()):.0%} → {(q1&(L1==0)).sum()/max(1,q1.sum()):.0%}')
    man=K.tab(lambda n,p:n.endswith(('_wool','_planks','_log','_slab','_stairs','bricks')) or n in('smooth_sandstone','terracotta'))[V[lo:hi]]&ch[lo:hi]; cv=np.maximum.accumulate(man[::-1],0)[::-1]; k=q1&cv&(L1==0); l,m=ND.label(ND.binary_dilation(k,iterations=2)); print('  지붕 밑 빛0',int(k.sum()),'곳',m,[(lambda p:(int(p[2])+O[0],int(p[0])+lo+O[1],int(p[1])+O[2]))(np.argwhere((l==i)&k)[0]) for i in range(1,min(m,10)+1)])
# 투어·사당 자리
T_=set(); SV=AR.parents[3]
for f in glob.glob(str(SV/'datapacks/**/*.mcfunction'),recursive=True)+glob.glob(str(SV/'datapacks/**/*.json'),recursive=True):
    for m in re.finditer(r'\b(?:tp|teleport)\s+(?:@\w(?:\[[^\]]*\])?\s+)?(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)',open(f,encoding='utf8',errors='ignore').read()): T_.add((tuple(float(q) for q in m.groups()),Path(f).parent.name+'/'+Path(f).name))
bad=[]; c=0
for (x,y,z),f in sorted(T_,key=str):
    if not(b[0]+2<=x<b[1]-2 and b[2]+2<=z<b[3]-2 and b[4]+2<y<b[5]-3): continue
    c+=1; i,j,k=int(np.floor(y+.01))-O[1],int(np.floor(z))-O[2],int(np.floor(x))-O[0]; s_=lambda S:bool(S[i-1:i+2,j,k].any())
    if s_(s0) and not s_(st) or (F0[i-1:i+2,j,k].any() and not F[i-1:i+2,j,k].any()): bad.append(((x,y,z),f,[str(N[V[i+d,j,k]]) for d in(-1,0,1)]))
print('  투어 자리',c,'나빠진 것',bad); R['투어']=bad; json.dump(R,open(f'검2/_검_{n}.json','w',encoding='utf8'),ensure_ascii=False,default=str); print(f'끝 {time.time()-t0:.0f}s')
