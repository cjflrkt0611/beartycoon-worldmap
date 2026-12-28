"""리전 전부를 청크마다 대조해 바뀐 칸 목록(실제 세계 기준)을 만듦"""
from 공검 import *
print('정본',AR,AR.exists()); from multiprocessing import Pool
def one(f):
    a=(BK/f).read_bytes(); b=(AR/f).read_bytes(); _,rx,rz,_=f.split('.'); rx,rz=int(rx),int(rz); out=[]; be=[]; bio=0; oth=collections.Counter()
    for i in range(1024):
        pa,pb=io.payload(a,i),io.payload(b,i)
        if pa==pb: continue
        if pa is None or pb is None: oth['청크 있고없음']+=1; continue
        ra,rb=io.parse(pa)[1],io.parse(pb)[1]; va,vb=io.chunk_volume(ra),io.chunk_volume(rb); m=va!=vb; cx,cz=rx*32+i%32,rz*32+i//32
        if m.any(): y,z,x=np.nonzero(m); out.append(np.c_[x+cx*16,y-64,z+cz*16,va[m],vb[m]])
        g=lambda r:{(io.gint(q,'x'),io.gint(q,'y'),io.gint(q,'z')):repr(sorted((k,repr(v)) for k,v in q.items())) for q in (r['block_entities'][1][1] if 'block_entities' in r else [])}
        A,B=g(ra),g(rb); be+=[(k,'없어짐',A[k][:300]) for k in A if k not in B]+[(k,'새',B[k][:120]) for k in B if k not in A]+[(k,'바뀜',A[k][:300]) for k in A if k in B and A[k]!=B[k]]
        for k in set(ra)|set(rb):
            if repr(ra.get(k))!=repr(rb.get(k)): oth[k]+=1
    c=np.concatenate(out) if out else np.zeros((0,5),int); u,j=np.unique(c[:,3:],return_inverse=True); K=np.array([io.REG.keys[q] for q in u]); return f,c[:,:3],j.reshape(-1,2),K,be,oth
if __name__=='__main__':
    t=time.time(); fs=sorted(p.name for p in BK.glob('*.mca')); C_=[];B_=[];A_=[];BE=[]; KM={}
    with Pool(4) as P:
        for f,c,j,K,be,oth in P.imap(one,fs):
            m=np.array([KM.setdefault(str(k),len(KM)) for k in K],int) if len(K) else np.zeros(0,int); C_.append(c); 
            if len(c): B_.append(m[j[:,0]]); A_.append(m[j[:,1]]); print(f,len(c),'x',c[:,0].min(),c[:,0].max(),'z',c[:,2].min(),c[:,2].max(),'y',c[:,1].min(),c[:,1].max(),'BE',collections.Counter(q[1] for q in be),dict(oth),flush=True)
            else: print(f,0,dict(oth),flush=True)
            BE+=be
    np.savez(HERE/'실제차이.npz',c=np.concatenate(C_).astype(np.int32),b=np.concatenate(B_),a=np.concatenate(A_),keys=np.array(list(KM))); json.dump(BE,open(HERE/'엔티티차이.json','w',encoding='utf8'),ensure_ascii=False,default=str); print('합',sum(map(len,C_)),f'{time.time()-t:.0f}s')
