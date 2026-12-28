"""백업 ↔ 정본 모든 청크: 블록·블록 엔티티·바이옴·다른 꼬리표 차이. <몫> <나눔> → 차이_<rx>_<rz>.npz/json"""
import sys,json,time; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]/'26-0')); from 공통 import *
import hashlib; H=Path(__file__).resolve().parent; BK=WS/'백업/15-1/31-0_뜬것_전/region'; AR=Path(L.AR)
a,b=int(sys.argv[1]),int(sys.argv[2]); fs=sorted(BK.glob('*.mca'))
def be(r): 
    if 'block_entities' not in r: return {}
    return {(io.gint(e,'x'),io.gint(e,'y'),io.gint(e,'z')):hashlib.md5(repr(e).encode()).hexdigest()+'|'+e['id'][1] if not isinstance(e['id'][1],bytes) else hashlib.md5(repr(e).encode()).hexdigest()+'|'+e['id'][1].decode() for e in r['block_entities'][1][1]}
for f in fs[a::b]:
    t=time.time(); A,B=f.read_bytes(),(AR/f.name).read_bytes(); _,rx,rz,_=f.name.split('.'); rx,rz=int(rx),int(rz); C_=[];P=[];Q=[]; ent=[]; oth={}; nch=0; miss=0; mt=[f.stat().st_mtime,(AR/f.name).stat().st_mtime]
    for i in range(1024):
        p,q=io.payload(A,i),io.payload(B,i)
        if p is None or q is None: miss+=(p is None)!=(q is None); continue
        if p==q: continue
        nch+=1; r,s=io.parse(p)[1],io.parse(q)[1]; v,w=io.chunk_volume(r),io.chunk_volume(s); X,Z=rx*512+(i%32)*16,rz*512+(i//32)*16; d=np.argwhere(v!=w)
        if len(d): C_.append(np.stack([d[:,2]+X,d[:,0]-64,d[:,1]+Z],1)); P.append(v[tuple(d.T)]); Q.append(w[tuple(d.T)])
        e,g=be(r),be(s)
        for k in set(e)|set(g):
            if e.get(k)!=g.get(k): ent.append((k,e.get(k),g.get(k)))
        # 블록 엔티티 있는데 칸이 공기
        for k in g:
            if io.REG.names[w[k[1]+64,k[2]-Z,k[0]-X]]=='air': ent.append((k,'공기 위 엔티티',g[k]))
        if (io.chunk_biomes(r)!=io.chunk_biomes(s)).any(): oth['바이옴']=oth.get('바이옴',0)+1
        for k in set(r)|set(s):
            if k in('sections','Heightmaps','isLightOn','block_entities'): continue
            if repr(r.get(k))!=repr(s.get(k)): oth[k]=oth.get(k,0)+1
    K=np.array(io.REG.keys)
    c=np.concatenate(C_) if C_ else np.zeros((0,3),int); p_=np.concatenate(P) if P else np.zeros(0,int); q_=np.concatenate(Q) if Q else np.zeros(0,int); ks=np.unique(np.r_[p_,q_]).astype(int)
    np.savez_compressed(H/f'차이_{rx}_{rz}.npz',c=c,b=K[p_].astype(str) if len(p_) else np.zeros(0,'U1'),a=K[q_].astype(str) if len(q_) else np.zeros(0,'U1'))
    json.dump(dict(ent=[list(map(str,e)) for e in ent],oth=oth,nch=nch,miss=miss,mt=mt),open(H/f'차이_{rx}_{rz}.json','w',encoding='utf8'),ensure_ascii=False); print(f.name,'바뀐 청크',nch,'칸',len(c),'엔티티',len(ent),oth,'빠진청크',miss,[time.strftime('%H:%M:%S',time.localtime(m)) for m in mt],round(time.time()-t),'초',flush=True)
