from 공 import *; import hashlib
f=AR/'r.9.3.mca'; g=BK/'r.9.3.mca'; r,q=f.read_bytes(),g.read_bytes(); print(len(r),len(q),hashlib.sha256(r).hexdigest()[:12],hashlib.sha256(q).hexdigest()[:12])
tot=0; mn=np.full(3,10**9); mx=-mn; keys=collections.Counter(); bio=0; un=[]
for i in range(1024):
    a,b=io.payload(r,i),io.payload(q,i)
    if a==b: continue
    ra,rb=io.parse(a)[1],io.parse(b)[1]; va,vb=io.chunk_volume(ra),io.chunk_volume(rb); d=np.argwhere(va!=vb); cx,cz=9*512+(i%32)*16,3*512+(i//32)*16
    if len(d): p=d[:,[2,0,1]]+[cx,-64,cz]; mn=np.minimum(mn,p.min(0)); mx=np.maximum(mx,p.max(0)); tot+=len(d)
    for k in set(ra)|set(rb):
        if k not in('sections',) and repr(ra.get(k))!=repr(rb.get(k)): keys[k]+=1
    for s,t in zip(ra['sections'][1][1],rb['sections'][1][1]):
        if repr(s.get('biomes'))!=repr(t.get('biomes')): bio+=1
    un.append((cx,cz,len(d)))
print('바뀐 청크',len(un),'바뀐 칸',tot,'범위 x,y,z',mn,mx,'바이옴 다름',bio,keys); print([u for u in un if u[2]==0][:20])
# 합_돌무지 목록과 정본 대조
c,b,a=rdl(ME.parent/'합_돌무지.npz'); V,O=load(0); A,_=load(0,'전'); print('목록',len(c),'정본=목록',int((V[c[:,1]-O[1],c[:,2]-O[2],c[:,0]-O[0]]==a).sum()),'차이칸',int((A!=V).sum()))
N=names(); ch=A!=V; T=tabs()
print('없어진/덮인 것(전 블록)'); [print('  ',k,v) for k,v in collections.Counter(N[A[ch]].tolist()).most_common(40)]
print('놓인 것'); [print('  ',k,v) for k,v in collections.Counter(N[V[ch]].tolist()).most_common(70)]
