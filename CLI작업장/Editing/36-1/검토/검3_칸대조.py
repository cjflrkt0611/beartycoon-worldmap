"""백업<->정본을 스스로 짠 NBT 읽기로 통째 비교: 바뀐 칸 = 목록인지, 블록 엔티티·바이옴 변화"""
import zlib,gzip,struct,sys,os,numpy as np
from pathlib import Path
AR=Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region')); BK=Path('../../백업/15-1')
def pay(raw,i):
    o=int.from_bytes(raw[i*4:i*4+3],'big')
    if not o: return None
    n=int.from_bytes(raw[o*4096:o*4096+4],'big'); c=raw[o*4096+4]; d=raw[o*4096+5:o*4096+4+n]
    return zlib.decompress(d) if c==2 else gzip.decompress(d) if c==1 else bytes(d) if c==3 else 1/0
class R:
    def __init__(s,b): s.b=b; s.p=0
    def u(s,f,n): v=struct.unpack_from('>'+f,s.b,s.p)[0]; s.p+=n; return v
    def st(s): n=s.u('H',2); v=s.b[s.p:s.p+n].decode('utf8','replace'); s.p+=n; return v
    def v(s,t):
        if t==1: return s.u('b',1)
        if t==2: return s.u('h',2)
        if t==3: return s.u('i',4)
        if t==4: return s.u('q',8)
        if t==5: return s.u('f',4)
        if t==6: return s.u('d',8)
        if t in(7,11,12):
            n=s.u('i',4); w={7:1,11:4,12:8}[t]; a=np.frombuffer(s.b,{7:'i1',11:'>i4',12:'>u8'}[t],n,s.p); s.p+=n*w; return a
        if t==8: return s.st()
        if t==9: k=s.b[s.p]; s.p+=1; n=s.u('i',4); return [s.v(k) for _ in range(n)]
        if t==10:
            d={}
            while 1:
                k=s.b[s.p]; s.p+=1
                if not k: return d
                m=s.st(); d[m]=s.v(k)
def nbt(b): r=R(b); r.p=1; r.st(); return r.v(10)
def key(p): return p['Name'].replace('minecraft:','')+('['+','.join(f'{a}={b}' for a,b in sorted(p['Properties'].items()))+']' if p.get('Properties') else '')
def blocks(sec):
    bs=sec.get('block_states'); 
    if not bs: return np.full(4096,'air',object)
    P=np.array([key(p) for p in bs['palette']],object)
    if len(P)==1 or 'data' not in bs: return np.full(4096,P[0],object)
    b=max(4,int(np.ceil(np.log2(len(P))))); n=64//b; d=bs['data'].astype(np.uint64); m=(np.uint64(1)<<np.uint64(b))-np.uint64(1)
    a=((d[:,None]>>(np.arange(n,dtype=np.uint64)*np.uint64(b)))&m).reshape(-1)[:4096]; return P[a.astype(int)]
if __name__=='__main__':
  order=[1,2,3,5,6,7,8,9]
  for n in map(int,sys.argv[1:]):
    z=np.load(f'합_던{n}.npz'); K=[str(k) for k in z['keys']]; norm=lambda k:(lambda a:a[0]+('['+','.join(sorted(a[1][:-1].split(',')))+']' if len(a)>1 and a[1]!=']' else ''))(k.replace('minecraft:','').split('[',1)); K=[norm(k) for k in K]
    L={tuple(map(int,c)):(K[b],K[a]) for c,b,a in zip(z['c'],z['b'],z['a'])}; seen={}; be=[]; other={}; nch=0
    for f in sorted((BK/f'36-1_던{n}_전/region').glob('*.mca')):
        a,b=f.read_bytes(),(AR/f.name).read_bytes(); later=[m for m in order if order.index(m)>order.index(n) and (BK/f'36-1_던{m}_전/region'/f.name).exists()]
        if later: b=(BK/f'36-1_던{later[0]}_전/region'/f.name).read_bytes(); print('나중 백업과 비교',f.name,later)
        for i in range(1024):
            p,q=pay(a,i),pay(b,i)
            if p==q: continue
            if (p is None)!=(q is None): print('청크 있고 없음',f.name,i); continue
            nch+=1; A,B=nbt(p),nbt(q); cx,cz=A['xPos'],A['zPos']; SA={s['Y']:s for s in A['sections']}; SB={s['Y']:s for s in B['sections']}
            for y in set(SA)|set(SB):
                u,v=blocks(SA.get(y,{})),blocks(SB.get(y,{})); d=np.flatnonzero(u!=v)
                for j in d: seen[(cx*16+int(j&15),y*16+int(j>>8),cz*16+int(j>>4&15))]=(u[j],v[j])
                if repr(SA.get(y,{}).get('biomes'))!=repr(SB.get(y,{}).get('biomes')): other['바이옴']=other.get('바이옴',0)+1
            for t in set(A)|set(B):
                if t not in('sections','block_entities') and repr(A.get(t))!=repr(B.get(t)): other[t]=other.get(t,0)+1
            g=lambda C:{(e['x'],e['y'],e['z']):e for e in C.get('block_entities',[])}; ga,gb=g(A),g(B)
            be+=[(k,'없어짐' if k not in gb else '생김' if k not in ga else '바뀜',(ga.get(k) or gb.get(k)).get('id')) for k in set(ga)|set(gb) if repr(ga.get(k))!=repr(gb.get(k))]
    ex=[k for k in seen if k not in L]; ms=[k for k in L if k not in seen]; wr=[(k,L[k],seen[k]) for k in L if k in seen and L[k]!=seen[k]]
    print(f'던{n} 바뀐 청크 {nch} 바뀐 칸 {len(seen)} 목록 {len(L)} 목록 밖 {len(ex)} {[(k,seen[k]) for k in ex[:5]]} 목록에만 {len(ms)} {[(k,L[k]) for k in ms[:5]]} 상태 다름 {len(wr)} {wr[:3]} | 블록 엔티티 {be[:12]} | 다른 꼬리표 {other}')
    import collections; c=collections.Counter(v[0].split('[')[0] for v in seen.values()); print('   사라진 것',c.most_common(30)); c=collections.Counter(v[1].split('[')[0] for v in seen.values()); print('   놓인 것',c.most_common(40))
