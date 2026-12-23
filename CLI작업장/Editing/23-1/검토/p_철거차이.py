"""23-0: 백업↔정본 전 청크 차이 = 목록?, 블록 엔티티·기타 태그"""
import sys,collections; from pathlib import Path
WS=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(WS/'Source')); import numpy as np,b31_io as io,b94_lib as L
def ps(s):
    n,_,q=s.strip().partition('['); return io.REG.get(n,**dict(t.split('=') for t in q[:-1].split(','))) if q else io.REG.get(n)
d=np.load(WS/'Editing/23-0/철거_목록.npz'); g=np.array([ps(str(k)) for k in d['keys']]); c=d['c']; b=g[d['b']]; a=g[d['a']]
BK=WS/'백업/15-1/23-0_던전철거_전/region'; f=BK/sys.argv[1]; rx,rz=map(int,f.name.split('.')[1:3]); m=((c[:,0]>>9)==rx)&((c[:,2]>>9)==rz); c=c[m]; b=b[m]; a=a[m]
W=np.full((384,512,512),-1,np.int32); X=W.copy(); W[c[:,1]+64,c[:,2]&511,c[:,0]&511]=b; X[c[:,1]+64,c[:,2]&511,c[:,0]&511]=a
A=f.read_bytes(); B=(L.AR/f.name).read_bytes(); n=out=bad=0; bes=collections.Counter(); tags=collections.Counter(); ex=[]
def be(r): return {(io.gint(e,'x'),io.gint(e,'y'),io.gint(e,'z')):e['id'][1] for e in r['block_entities'][1][1]} if 'block_entities' in r else {}
for i in range(1024):
    p,q=io.payload(A,i),io.payload(B,i); sl=(slice(None),slice(i//32*16,i//32*16+16),slice(i%32*16,i%32*16+16)); w,x=W[sl],X[sl]
    if p==q: bad+=int((w!=x).sum()); continue
    ra,rb=io.parse(p)[1],io.parse(q)[1]; va,vb=io.chunk_volume(ra),io.chunk_volume(rb); D=va!=vb; n+=int(D.sum()); out+=int((D&(w<0)).sum()); bad+=int(((w>=0)&((va!=w)|(vb!=x))).sum())
    for k in set(ra)|set(rb):
        if ra.get(k)!=rb.get(k): tags[k]+=1
    ea,eb=be(ra),be(rb)
    for k in set(ea)-set(eb): bes['없어짐 '+ea[k]]+=1
    for k in set(eb)-set(ea): bes['새로 '+eb[k]]+=1
    nm=io.REG.names
    for k,t in eb.items():
        bn=nm[vb[k[1]+64,k[2]&15,k[0]&15]]
        if bn.endswith('air') or bn in('stone','dirt'): ex.append((k,t,bn))
print(f.name,'목록',len(c),'차이',n,'목록 밖',out,'목록과 다름',bad,dict(tags),dict(bes),'블록 없는 엔티티',ex[:5])
