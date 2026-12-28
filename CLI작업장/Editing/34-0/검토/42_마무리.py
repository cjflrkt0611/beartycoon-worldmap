import importlib.util,os,sys; H=os.path.dirname(os.path.abspath(__file__)); s=importlib.util.spec_from_file_location('g',H+'/7_풀줄기.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g); from 공통검 import *
import glob
k=int(sys.argv[1])
if k==0:
    b=(1650,1950,4660,4990,-30,152); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,['학원바위']); n,nA=names(V),names(A); q=g.bad(n)&~g.bad(nA); T=TT; op=(T['air']|T['plant'])[V]; sky=np.cumprod(op[::-1],0,dtype=np.uint8)[::-1].astype(bool); tr=np.cumprod((T['air']|T['plant']|T['tree'])[V][::-1],0,dtype=np.uint8)[::-1].astype(bool)
    hd=q&(np.char.endswith(n.astype(str),'azalea')|np.isin(n,['bush','firefly_bush'])); print('새 돌 위 풀',int(q.sum()),'하늘 트임',int((q&sky).sum()),'나무 아래까지',int((q&tr).sum())); 
    x,z=np.meshgrid(np.arange(b[0],b[1]),np.arange(b[2],b[3])); c=q.sum(0); 
    for zz in range(b[2],b[3],55): print(zz,[int(c[zz-b[2]:zz-b[2]+55,xx-b[0]:xx-b[0]+50].sum()) for xx in range(b[0],b[1],50)])
elif k==1:
    for f in sorted(glob.glob('합_*.npz')):
        if '학원' in f: continue
        t=os.path.basename(f)[2:-4]; q=np.load(f,allow_pickle=True); c=q['c']; lo,hi=c.min(0),c.max(0); W=rdw(int(lo[0])-1,int(hi[0])+2,int(lo[2])-1,int(hi[2])+2,int(lo[1])-1,int(hi[1])+3); O=(int(lo[0])-1,int(lo[1])-1,int(lo[2])-1); A=before(W,O,[t.lstrip('_')]); n0,n1=g.bad(names(A)),g.bad(names(W)); new=n1&~n0; p=np.argwhere(new)[:3]; print(t,'돌 위 풀 전/후',int(n0.sum()),int(n1.sum()),'새로',int(new.sum()),[(int(v[2]+O[0]),int(v[0]+O[1]),int(v[1]+O[2])) for v in p])
elif k==2:
    b=(5040,5072,2110,2135,120,145); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V).astype(str); m=np.char.startswith(n,'spruce_'); 
    for v in np.argwhere(m): print((int(v[2]+O[0]),int(v[0]+O[1]),int(v[1]+O[2])),n[tuple(v)],end=' ')
    print(); b=(5345,5364,1724,1736,150,172); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V).astype(str)
    for y in(165,166,167,168): 
        print('y',y); [print(z,[n[y-O[1],z-O[2],x-O[0]].replace('stone_brick','sb')[:12] for x in range(5349,5360)]) for z in(1727,1728,1729,1730,1731,1732)]
else:
    b=(4520,4660,1390,1500,-30,120); V=rdw(*b); O=(b[0],b[4],b[2]); eyes(V,O,[('(4586,10,1442) 서쪽에서',(4545,30,1450),(4587,10,1442),75),('남서 위에서',(4555,45,1480),(4587,8,1440),75)],'검토_후보3.png',size=(900,600))
