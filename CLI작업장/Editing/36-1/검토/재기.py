import sys; _n=sys.argv[1]; exec(open('검토/공.py',encoding='utf8').read())
START={'광1':(3234,90,3225),'광3':(1140,-8,2492),'광4':(4984,-5,2895),'광5':(1050,41,1240),'광6':(5008,24,2010),'광7':(4030,-14,500),'광8':(3335,-13,5215),'광9':(1895,-10,4470),'광10':(2861,3,1335)}
P,f,b,O,V,A,l=싣기(_n); ch=V!=A; NV,NA=names(V),names(A); W=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2])
from collections import Counter
EW=lambda a,t:np.logical_or.reduce([np.char.endswith(a,k) for k in t])
print('==',_n,'바뀐 칸',int(ch.sum()))
solid0=~(TT['air']|TT['plant'])[A]
print('없앤 것(바뀌기 전)',Counter(NA[ch].tolist()).most_common(45))
print('놓은 것',Counter(NV[ch].tolist()).most_common(60))
# 포탈
px,py,pz=P; bad=[];hh=[]
for dx in range(-3,4):
    for dz in range(-3,4):
        d=np.hypot(max(abs(dx)-.5,0),max(abs(dz)-.5,0))
        if d<1.7:
            i,j=pz+dz-O[2],px+dx-O[0]; k=py-O[1]
            bot=NV[k-1,i,j]
            if not (높이표()[0][V[k-1,i,j]]==1): bad.append(('바닥',dx,dz,bot))
            c=0
            while c<12 and TT['air'][V[k+c,i,j]]: c+=1
            hh.append((c,dx,dz,NV[k+c,i,j]))
print('포탈: 바닥 문제',bad,'| 낮은 빈 높이',sorted(hh)[:8])
# 걸음
D1,E1=걸음판(V,O,[START[_n]],3); D0,E0=걸음판(A,O,[START[_n]],3)
pk=[k for k in D1 if k[0]==pz-O[2] and k[1]==px-O[0] and abs(k[2]-(py-O[1]))<.6]; print('포탈까지 걸음(3칸까지 내려감)',[D1[k] for k in pk])
B=역(E1,[k for k in D1 if D1[k]==0]); print('포탈에서 되돌아 나옴',[k in B for k in pk])
lost=[k for k in D0 if k not in D1]; near=ND.binary_dilation(ch,iterations=2)
def at(k): return min(int(k[2]),V.shape[0]-1),k[0],k[1]
l2=[k for k in lost if not near[at(k)]]; print('전에 닿다 못 닿는 자리',len(lost),'그 가운데 바뀐 곳에서 2칸 밖',len(l2),[(k[1]+O[0],round(k[2]+O[1],1),k[0]+O[2]) for k in l2[:10]])
# 함정: 아무 높이로 떨어짐
D2,E2=걸음판(V,O,[START[_n]],99); B2=역(E2,[k for k in D2 if D2[k]==0]); D3,E3=걸음판(A,O,[START[_n]],99); B3=역(E3,[k for k in D3 if D3[k]==0])
edge=lambda k:k[0]<2 or k[1]<2 or k[0]>V.shape[1]-3 or k[1]>V.shape[2]-3
B2|=역(E2,[k for k in D2 if edge(k)]); B3|=역(E3,[k for k in D3 if edge(k)])
tr=[k for k in D2 if k not in B2]; old={k for k in D3 if k not in B3}; new=[k for k in tr if k not in old]
m=np.zeros(V.shape[1:],bool); [m.__setitem__((k[0],k[1]),1) for k in new]; lb,c=ND.label(m,np.ones((3,3))); print('빠지면 못 나오는 자리(새로)',len(new),'덩이',c)
for i in range(1,c+1):
    K=[k for k in new if lb[k[0],k[1]]==i]; k=min(K,key=lambda k:k[2]); 
    if i<=14: print('   ',len(K),'칸, 밑',(k[1]+O[0],round(k[2]+O[1],2),k[0]+O[2]),'발밑',NV[max(int(k[2])-(k[2]==int(k[2])),0),k[0],k[1]],'물' if k[3]==1 else '')
# 용암 밟음
lv=NV=='lava'; tl=[k for k in D2 if lv[at(k)] or lv[max(int(k[2])-1,0),k[0],k[1]]]
# 유체 새기
for fl in('water','lava'):
    w=(NV==fl)|((np.char.find(np.array(io.REG.keys+['?']).astype(str),'waterlogged=true')>=0)[V] if fl=='water' else False); L=[]
    soft=(TT['air']|TT['plant'])[V]
    for a,bb,c in np.argwhere(w&ND.binary_dilation(ch,iterations=2)):
        for i,j,m_ in((-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=(a+i,bb+j,c+m_)
            if all(0<=s<t for s,t in zip(q,V.shape)) and soft[q]:
                was=(A[a,bb,c]==V[a,bb,c]) and (TT['air']|TT['plant'])[A[q]]
                L.append((W((a,bb,c)),io.REG.keys[int(V[a,bb,c])],NV[q],'원래' if was else '새로'))
    nn=[x for x in L if x[3]=='새로']; print(fl,'둘레 칸',int((w&ND.binary_dilation(ch,iterations=2)).sum()),'새로 놓은 것',int((w&ch).sum()),'트인 곳 원래',len(L)-len(nn),'새로',len(nn),nn[:10])
# 용암 옆 타는 블록
burn=EW(NV,('_log','_wood','_planks','_leaves','_wool','_carpet','_slab','_stairs','_fence'))&~np.isin(NV,['crimson_planks'])
wood=('oak','spruce','birch','jungle','acacia','dark_oak','mangrove','cherry','bamboo','pale_oak'); burn&=np.array([any(q.startswith(k) or q.startswith('stripped_'+k) for k in wood) or q.endswith(('_wool','_carpet')) for q in np.array(io.REG.names+['?'])])[V]
if lv.any():
    nr=np.zeros_like(lv)
    for a in(-1,0,1,2):
        s=np.roll(ND.binary_dilation(lv,np.ones((1,3,3))),a,0); nr|=s
    u=burn&nr&ch; print('용암 가까이(3×3, 아래1~위2) 타는 새 블록',int(u.sum()),[(W(p),NV[tuple(p)]) for p in np.argwhere(u)[:8]])
# 뜬 것
s=~(TT['air']|TT['plant']|TT['fluid'])[V]; s6,_=ND.label(s); cn=np.bincount(s6.ravel()); bg=cn[1:].argmax()+1; fl_=s&(s6!=bg); 
touch=set(np.unique(s6[ch&s]))-{bg,0}; r=[]
for i in touch:
    q=np.argwhere(s6==i); 
    if (q.min(0)<=0).any() or (q[:,1].max()>=V.shape[1]-1) or q[:,2].max()>=V.shape[2]-1: continue
    r.append((len(q),W(q[0]),Counter(NV[tuple(q.T)].tolist()).most_common(3)))
print('면으로 이어지지 않은 덩이(새 블록 포함)',len(r),sum(a[0] for a in r)); [print('    ',a) for a in sorted(r,key=lambda a:-a[0])[:12]]
lonely=[]
for p in np.argwhere(ch&s):
    y,z,x=p; k=sum(s[y+i,z+j,x+m_] for i,j,m_ in((-1,0,0),(1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)))
    if k==0: lonely.append((W(p),NV[y,z,x]))
print('이웃 여섯 면이 다 빈 새 블록',len(lonely),lonely[:8])
# 떨어지는 블록
gr=np.isin(NV,['sand','red_sand','gravel','suspicious_sand','suspicious_gravel'])|np.char.endswith(NV,'_concrete_powder'); u=gr[1:]&(TT['air']|TT['plant']|TT['fluid'])[V[:-1]]&(ch[1:]|ch[:-1]); print('받침 없는 모래·자갈',[W((a+1,bb,c)) for a,bb,c in np.argwhere(u)[:8]],int(u.sum()))
# 맨 흙 옆면
so=(TT['air']|TT['plant'])[V]; q=np.isin(NV,['dirt','rooted_dirt','coarse_dirt'])&ND.binary_dilation(ch,iterations=1); sd=np.zeros_like(q)
for a,ax in((1,1),(-1,1),(1,2),(-1,2)): sd|=np.roll(so,a,ax)
q&=sd; q2=q.copy(); q2[1:]&=q[:-1]; q2[0]=0; print('드러난 흙 옆면 칸',int(q.sum()),'두 칸 이상 겹친',int(q2.sum()),[W(p) for p in np.argwhere(q2)[:8]])
# 잎 시듦
lf=np.char.endswith(NV,'_leaves'); ks=np.array(io.REG.keys+['?']).astype(str); lg=EW(NV,('_log','_wood')); d=np.where(lg,0,99)
for _ in range(7):
    e=d.copy()
    for ax in(0,1,2):
        for sgn in(1,-1): e=np.minimum(e,np.roll(d,sgn,ax)+1)
    d=np.where(lf|lg,np.minimum(d,e),99)
np_=(np.char.find(ks,'persistent=true')<0)[V]; nb=ND.binary_dilation(ch,iterations=9); wl=lf&np_&(d>6)&nb
d0=np.where(EW(NA,('_log','_wood')),0,99); lfa=np.char.endswith(NA,'_leaves'); lga=d0==0
for _ in range(7):
    e=d0.copy()
    for ax in(0,1,2):
        for sgn in(1,-1): e=np.minimum(e,np.roll(d0,sgn,ax)+1)
    d0=np.where(lfa|lga,np.minimum(d0,e),99)
wl0=lfa&(np.char.find(ks,'persistent=true')<0)[A]&(d0>6); print('시들 잎(persistent 아님, 통나무 6칸 밖): 새로',int((wl&~wl0).sum()),[W(p) for p in np.argwhere(wl&~wl0)[:4]],'원래',int((wl&wl0).sum()))
print('자작',int((np.char.find(NV,'birch')>=0)[ch].sum()))
