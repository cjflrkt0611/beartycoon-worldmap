"""저장된 세계에서 다시 잼: 바위 위 풀·뜬 칸·다리 끝·계단 조각"""
from 공 import *
k=sys.argv[1]; T=TT
PL=['short_grass','fern','bush','tall_grass','large_fern','dandelion','poppy','azure_bluet','oxeye_daisy','cornflower','allium','lily_of_the_valley','firefly_bush','sweet_berry_bush','spruce_sapling']; OK=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','mud','moss_block','farmland','clay','muddy_mangrove_roots','mycelium']
def pl(V): n=names(V); b=np.zeros_like(n); b[1:]=n[:-1]; return np.isin(n,PL)&~np.isin(b,OK+PL)
def flo(V): s=~(T['air']|T['plant']|T['fluid'])[V]; l,_=ND.label(s,np.ones((3,3,3))); e=np.unique(np.concatenate([l[0].ravel(),l[:,0].ravel(),l[:,-1].ravel(),l[:,:,0].ravel(),l[:,:,-1].ravel()])); return s&~np.isin(l,e)
def soil(V,m): n=names(V); E=(T['air']|T['plant'])[V]; s=np.zeros(E.shape,bool); s[:,1:]|=E[:,:-1]; s[:,:-1]|=E[:,1:]; s[:,:,1:]|=E[:,:,:-1]; s[:,:,:-1]|=E[:,:,1:]; return [int((np.isin(n,a)&s&m).sum()) for a in(['dirt','coarse_dirt','rooted_dirt','packed_mud'],['grass_block'])]
if k=='학원':
    b=(1622,1930,4630,4966,-30,130); V=rdw(*b); O=(b[0],b[4],b[2]); A=put(V.copy(),O,['고침학원'],'b'); put(A,O,['학원바위'],'b')
    print('바위 위 풀',int(pl(A).sum()),'→',int(pl(V).sum())); f=flo(V)&~flo(A); print('새로 뜬 칸',int(f.sum()),[(str(names(V[tuple(q)][None])[0]),int(q[2]+O[0]),int(q[0]+O[1]),int(q[1]+O[2])) for q in np.argwhere(f)[:6]])
    m=np.zeros(V.shape[1:],bool)
    for z0,z1,x0,x1 in((4680,4966,1672,1930),(4810,4917,1640,1700),(4650,4684,1791,1889)): m[z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]]=True
    print('드러난 [흙, 잔디] 옆면 처음→지금',soil(A,m[None]),'→',soil(V,m[None]))
    W=V.copy(); g=hmap(V,O); print('자리',[(x,int(g[z-O[2],x-O[0]])+1,z,str(names(V[g[z-O[2],x-O[0]]-O[1],z-O[2],x-O[0]][None])[0])) for x,z in((1868,4915),(1795,4905),(1880,4668),(1650,4850),(1907,4824))])
if k=='절벽':
    for t,b in (('가운데 고원 남서',(4780,4970,1915,2040,40,190)),('남 고원',(4930,5030,2280,2360,-10,150)),('가운데 고원 북',(5110,5180,1550,1610,30,160))):
        V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); A=put(V.copy(),O,['고침_절벽'],'b'); f=flo(V)&~flo(A); print(t,'돌벽돌 계단',int((names(A)=='stone_brick_stairs').sum()),'→',int((n=='stone_brick_stairs').sum()),'새로 뜬 칸',int(f.sum()),'바위 위 풀 새로',int((pl(V)&~pl(A)).sum()))
if k=='다리':
    b=(5325,5385,1700,1765,100,185); V=rdw(*b); O=(b[0],b[4],b[2]); g=hmap(V,O); print('북동-가운데 끝 앞 z1731 높이',[int(g[1731-O[2],x-O[0]]) for x in range(5350,5360)]); V[names(V)=='cave_air']=AIR; print('다리 끝줄 7칸에서 고원까지',[bool((walk(V,(int(g[1730-O[2],x-O[0]])-O[1]+1,1730-O[2],x-O[0]))[0][:,50:,:15]>=0).any()) for x in range(5352,5357,2)])
    for t,b in (('북서-서·서-가운데',(4600,4760,1850,1920,80,190)),('북서-가운데',(4740,4810,1540,1700,90,190)),('가운데-남',(5030,5080,1990,2140,90,190)),('가운데-남동',(5250,5310,1900,2110,90,190)),('남-남동',(5180,5270,2150,2200,80,180))):
        V=rdw(*b); O=(b[0],b[4],b[2]); A=put(V.copy(),O,['고침_다리'],'b'); f=flo(V)&~flo(A); print(t,'새로 뜬 칸',int(f.sum()),'바위 위 풀 새로',int((pl(V)&~pl(A)).sum()))
if k=='옛절벽풀':
    for f in('절벽_가','절벽_다','절벽_라','옛길3'):
        c=np.load(f'합_{f}.npz')['c']; b=(int(c[:,0].min())-2,int(c[:,0].max())+3,int(c[:,2].min())-2,int(c[:,2].max())+3,int(c[:,1].min())-2,int(c[:,1].max())+3); V=rdw(*b); O=(b[0],b[4],b[2]); q=pl(V); print(f,'바위 위 풀',int(q.sum())); W=V.copy(); W[q]=AIR; lst(f'합_풀_{f}',V,W,O) if q.any() else 0
