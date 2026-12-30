import sys; _n=sys.argv[1]; exec(open('검토/공.py',encoding='utf8').read())
from collections import Counter
P,f,b,O,V,A,l=싣기(_n,42,45,20); F=lambda t:tuple(map(float,t)); S=(840,540); NV=names(V); NA=names(A); ch=V!=A; KS=lambda i:io.REG.keys[int(i)]
W=lambda q:(int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2])
def g(t,e,k,fv):
    i=[int(e[1])-O[1],int(e[2])-O[2],int(e[0])-O[0]]; a=TT['air']|TT['plant']
    while not a[V[tuple(i)]]: i[0]+=1
    if i[0]+O[1]!=e[1]: i[0]+=2
    e=(e[0],i[0]+O[1],e[2]); return (t+str(e),F(e),F(k),fv)
# 평평한 면: 바뀐 칸 가운데 바깥으로 드러난 같은 평면 덩이
so=(TT['air']|TT['plant']|TT['fluid'])[V]; r=[]
for nm,ax,sg in(('동',2,1),('서',2,-1),('남',1,1),('북',1,-1)):
    ex=ch&~so&np.roll(so,-sg,ax)
    for k in range(ex.shape[ax]):
        s=np.take(ex,k,ax)
        if s.sum()<30: continue
        lb,c=ND.label(s)
        for i,sl in enumerate(ND.find_objects(lb),1):
            m=lb[sl]==i
            if m.sum()>=45:
                q=np.argwhere(lb==i); h=m.shape[0]; w=m.shape[1]; T=Counter(np.take(NV,k,ax)[lb==i].tolist()).most_common(2); lo,hi=q.min(0),q.max(0); o2=O[2] if ax==2 else O[0]; r.append((int(m.sum()),nm,('X' if ax==2 else 'Z')+str(k+(O[0] if ax==2 else O[2])),f'Y{lo[0]+O[1]}~{hi[0]+O[1]}',('Z' if ax==2 else 'X')+f'{lo[1]+o2}~{hi[1]+o2}',T))
print('==',_n,'넓은 평면(45칸↑)'); [print('  ',x) for x in sorted(r,reverse=True)[:7]]
if _n=='광9': 
    찍기(V,O,[g('뒤 땅에서 ',(1832,0,4478),(1862,6,4466),75),g('뒤 북쪽 ',(1838,0,4436),(1864,6,4464),75),g('북쪽 땅에서 ',(1870,0,4426),(1868,6,4460),75),g('남쪽 땅에서 ',(1862,0,4508),(1866,6,4474),75)],'검_광9_라.jpg',cols=2,size=S)
    s=~(TT['air']|TT['plant']|TT['fluid'])[V]; lb,c=ND.label(s,np.ones((3,3,3))); n=np.bincount(lb.ravel()); 
    for i in np.where((n<200)&(n>0))[0][:8]: q=np.argwhere(lb==i); print('  떨어진 덩이',int(n[i]),W(q[0]),NV[tuple(q[0])],'새 칸',int(ch[lb==i].sum()))
if _n=='광7': 찍기(V,O,[g('북쪽 끝 ',(4032,-6,484),(4052,-6,488),75),g('남쪽 위 ',(4040,8,530),(4052,-6,516),75)],'검_광7_라.jpg',cols=2,size=S)
if _n=='광6': 찍기(V,O,[g('마당 밑 벽 ',(5012,36,2006),(5027,41,2005),80),g('마당 끝 ',(5030,46,1994),(5027,44,2010),85)],'검_광6_라.jpg',cols=2,size=S)
if _n=='광1':
    z=(TT['air']|TT['plant'])[V]; q=np.isin(NV,['dirt','coarse_dirt','rooted_dirt']); e=np.zeros_like(q)
    for a in(1,2):
        for s in(1,-1): e|=np.roll(z&ch,s,a)
    m=q&e; L=[W(p) for p in np.argwhere(m)]; print('  새로 판 곳 옆에 드러난 흙',len(L),L)
    c0=np.argwhere((NA=='candle')&(NV!='candle')); print('  없어진 촛불',[(W(p),KS(A[tuple(p)])) for p in c0],'남은 촛불',int((NV=='candle').sum()))
# 높이 지도
import struct; bad=0; tot=0; none=0; lit=Counter()
for cx in range(b[0]>>4,(b[1]>>4)+1):
    for cz in range(b[4]>>4,(b[5]>>4)+1):
        R_=io.parse(io.payload((AR/f'r.{cx>>5}.{cz>>5}.mca').read_bytes(),(cx&31)+(cz&31)*32))[1]; v=io.chunk_volume(R_); lit[repr(R_.get('isLightOn'))]+=1; hm=R_['Heightmaps'][1]
        if 'WORLD_SURFACE' not in hm: none+=1; continue
        a=hm['WORLD_SURFACE'][1]; a=np.frombuffer(a,'>i8') if isinstance(a,(bytes,bytearray)) else np.array(a); a=a.astype(np.int64).view(np.uint64); hs=np.array([(int(a[i//7])>>(9*(i%7)))&511 for i in range(256)]).reshape(16,16); s=~np.isin(np.array(io.REG.names+['?']).astype(str)[v],['air','cave_air','void_air']); t=np.where(s.any(0),384-np.argmax(s[::-1],0),0); tot+=256; bad+=int((hs!=t).sum())
print('  높이 지도 어긋난 열',bad,'/',tot,'없는 청크',none,'빛 표시',dict(lit))
