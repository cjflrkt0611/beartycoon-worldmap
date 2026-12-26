"""정본을 다시 읽어 설계와 대조, 지면 위 바이옴 기온, 이동 자리 판독"""
from 공통 import *; import collections
b=BOX['쌍둥이']; A=C.load_box(Path(L.AR),*b); V=load('두산손질2')[0]; V0=snap('쌍둥이'); print('설계와 다른 칸',int((A!=V).sum())); G=ground(A)-40; ch=(V!=V0).any(0)
cold={'windswept_hills','windswept_forest','windswept_gravelly_hills','taiga','snowy_plains','snowy_taiga','grove','snowy_slopes','frozen_peaks','jagged_peaks','old_growth_spruce_taiga'}
o=collections.Counter(); bad=[]
for rz in (6,7):
    raw=(Path(L.AR)/f'r.3.{rz}.mca').read_bytes()
    for i in range(1024):
        cx,cz=96+i%32,rz*32+i//32; X,Z=cx*16-1440,cz*16-3440
        if not (0<=X<640 and 0<=Z<736) or not ch[Z:Z+16,X:X+16].any(): continue
        r=io.parse(io.payload(raw,i))[1]
        for sc in r['sections'][1][1]:
            Y=int.from_bytes(sc['Y'][1],'big',signed=True) if isinstance(sc['Y'][1],bytes) else sc['Y'][1]
            bi=sc['biomes'][1]; pal=[(p.decode() if isinstance(p,bytes) else str(p)).split(':')[-1] for p in bi['palette'][1][1]]
            if 'data' in bi:
                d=bi['data'][1]; w=np.frombuffer(d,'>i8').astype(np.uint64) if isinstance(d,(bytes,bytearray)) else np.array(d,np.int64).astype(np.uint64); n=max(1,int(np.ceil(np.log2(len(pal))))); k=64//n; q=np.stack([(w>>np.uint64(n*j))&np.uint64((1<<n)-1) for j in range(k)],1).ravel()[:64].astype(int).reshape(4,4,4)
            else: q=np.zeros((4,4,4),int)
            for a in range(4):
                for z in range(4):
                    for x in range(4):
                        y=Y*16+a*4; zz,xx=Z+z*4,X+x*4
                        if ch[zz,xx] and y+4>G[zz,xx]:
                            n_=pal[q[a,z,x]]
                            if y-4<=G[zz,xx]: o[n_]+=1
                            if n_ in cold and y>=60: bad.append((xx+1440,y,zz+3440,n_))
print('지면 바이옴',o.most_common()); print('지면 위 Y60↑ 찬 바이옴',len(bad),collections.Counter(q[3] for q in bad),bad[:4])
H=lambda x,z:(x,int(G[z-3440,x-1440])+1,z)
d=np.load('길_두산오름.npz'); 
for n,i,f in (('서쪽 산 오름길 어귀',0,.03),('굴 동쪽 입구',0,.985),('굴 서쪽 입구',2,.0),('서봉',2,.99),('골짜기→연못 어귀',4,.0),('연못가',5,.0),('동봉',5,.99),('북쪽 산자락 어귀',1,0)):
    q=d[f'q{i}']; p=q[int(f*(len(q)-1))]; x,z=int(round(p[1]))+1440,int(round(p[0]))+3440; col=A[:,z-3440,x-1440]; y=int(round(p[2])); T=C.tables(); c=[v for v in range(y-3,y+4) if T['ground'][col[v+40]] and all(T['air'][col[v+40+k]] or T['plant'][col[v+40+k]] for k in (1,2))]; print(n,f'/tp @s {x} {c[-1]+1 if c else "?"} {z}', io.REG.names[col[c[-1]+40]] if c else '')
