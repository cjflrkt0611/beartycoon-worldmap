from 공 import *; import datetime
S=AR.parent
for d in('region','entities','poi'):
    fs=sorted((S/d).glob('*.mca'),key=lambda f:-f.stat().st_mtime)[:4]; print(d,[(f.name,datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime('%m/%d %H:%M')) for f in fs])
r=(AR/'r.9.3.mca').read_bytes(); q=(BK/'r.9.3.mca').read_bytes()
def info(raw,i):
    c=io.parse(io.payload(raw,i))[1]; return c.get('isLightOn'),c.get('Status'),sum('BlockLight' in s for s in c['sections'][1][1]),sum('SkyLight' in s for s in c['sections'][1][1]),len(c['sections'][1][1])
for x,z in((4938,1938),(4911,1941),(4900,1900),(4880,1990),(5100,2000)): i=((z&511)>>4)*32+((x&511)>>4); print(x,z,'후',info(r,i),'전',info(q,i))
V,O=load(12); A,_=load(12,'전'); N=names(); T=tabs(); ch=A!=V
# 나무
tr=tab(lambda n,p:n.endswith(('_leaves','_log','_wood')) and not n.startswith('stripped'))
print('나무 칸 바뀜',[(int(x+O[0]),int(y+O[1]),int(z+O[2]),N[A[y,z,x]],N[V[y,z,x]]) for y,z,x in np.argwhere(tr[A]&ch)])
print('나무 덩이 전/후',ND.label(tr[A],np.ones((3,3,3)))[1],ND.label(tr[V],np.ones((3,3,3)))[1])
# 묻힌 줄기: 줄기 칸 옆 칸(4방)이 새로 땅이 된 높이
lg=tab(lambda n,p:n.endswith(('_log','_wood')) and not n.startswith('stripped')); l,k=ND.label(tr[V],np.ones((3,3,3)))
so=~T['air'][V]&~T['pas'][V]&~tr[V]; so0=~T['air'][A]&~T['pas'][A]&~tr[A]
for t,o in enumerate(ND.find_objects(l),1):
    m=l[o]==t; q=np.argwhere(m&lg[V[o]])
    if not len(q): continue
    lo=q[q[:,0]==q[:,0].min()][0]; y,z,x=lo[0]+o[0].start,lo[1]+o[1].start,lo[2]+o[2].start
    sl=np.s_[:,max(0,z-2):z+3,max(0,x-2):x+3]; 
    if ch[sl].any():
        def gr(so_): 
            r=[]
            for dz,dx in((-2,0),(2,0),(0,-2),(0,2)):
                zz,xx=z+dz,x+dx
                if 0<=zz<V.shape[1] and 0<=xx<V.shape[2]: c=np.nonzero(so_[:,zz,xx])[0]; r.append(int(c.max())+O[1] if len(c) else None)
            return r
        lv=np.argwhere(m&~lg[V[o]]); print('나무',(x+O[0],y+O[1],z+O[2]),'줄기 맨 위',int(q[:,0].max()+o[0].start+O[1]),'잎 맨 아래',int(lv[:,0].min()+o[0].start+O[1]) if len(lv) else None,'둘레 땅 전',gr(so0),'후',gr(so),'밑',N[V[y-1,z,x]])
# 덮인 풀 빼고 덮인 자연 아님
ex=ch&~np.isin(N,['air','grass_block','dirt','short_grass','tall_grass','dandelion','oak_leaves','oak_wood'])[A]; print('그 밖 덮인 칸',int(ex.sum()))
# 상태검사
import 상태검사 as SC
def ents(w): return {}
print('뜬·받침·이음은 3_')
