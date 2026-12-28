"""새리전 ↔ 정본 대조: 범위 밖 변경, 뜬 덩이, 사당 상자, 블록 엔티티 짝, 걷기. 새검사.py"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections,json; from concurrent.futures import ProcessPoolExecutor
X0,NX,NZ=3400,2500,1500; BEN=('chest','barrel','campfire','smoker','furnace','bell','lectern','beehive','bee_nest','hopper','decorated_pot','chiseled_bookshelf')
def one(n):
    rx,rz=map(int,n.split('.')[1:3]); D=np.load('계획_땅.npz'); m=np.zeros((512,512),bool); a=rx*512-X0; b=rz*512; W=np.s_[b:min(b+512,NZ),max(a,0):min(a+512,NX)]
    if W[0].stop>W[0].start: q=D['m'][W]; m[:q.shape[0],max(-a,0):max(-a,0)+q.shape[1]]=q
    V0=C.load_box(Path('바탕리전'),rx*512,rx*512+512,b,b+512,-64,256); V1=C.load_box(Path('새리전'),rx*512,rx*512+512,b,b+512,-64,256); T=C.tables(); d=V0!=V1; r=collections.Counter(); O=np.load('덧칸.npz'); k=np.concatenate([O['c'],O['clear']]); k=k[(k[:,0]>>9==rx)&(k[:,2]>>9==rz)]; al=np.zeros_like(d); al[k[:,1]+64,k[:,2]&511,k[:,0]&511]=1
    r['바뀐 칸']=int(d.sum()); r['범위 밖(덧칸 아님)']=int((d&~al&~m[None]).sum()); 
    if (d&~al&~m[None]).any(): q=np.argwhere(d&~al&~m[None]); print(n,'밖',q[:5]+[-64,b,rx*512])
    sol=~T['air'][V1]&~T['fluid'][V1]; lb,k=ndi.label(sol,ndi.generate_binary_structure(3,3)); big=np.argmax(np.bincount(lb.ravel())[1:])+1; sz=np.bincount(lb.ravel()); fl=[i for i in range(1,k+1) if i!=big]; sl=ndi.find_objects(lb); N=np.array(io.REG.names); out=[]; FL=[]
    for i in fl:
        s=sl[i-1]; q=lb[s]==i
        if not (d[s]&q).any(): continue
        e=s[1].start in(0,) or s[1].stop==512 or s[2].start==0 or s[2].stop==512
        if e and sz[i]<400: continue
        FL.extend([[int(x)+s[2].start+rx*512,int(y)+s[0].start-64,int(z)+s[1].start+b] for y,z,x in np.argwhere(q)]); out.append((s[2].start+rx*512,s[0].start-64,s[1].start+b,int(sz[i]),str(N[V1[s][q][0]])))
    r['뜬 덩이']=len(out); raw=(Path('새리전')/n).read_bytes(); miss=[]; have=set()
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        R=io.parse(p)[1]; 
        for g in(R['block_entities'][1][1] if 'block_entities' in R else []): have.add(tuple(io.gint(g,c) for c in 'xyz'))
    bn=np.isin(N,BEN)[V1]; bn=np.r_[[list()]] if 0 else np.argwhere(bn); bs={(int(x)+rx*512,int(y)-64,int(z)+b) for y,z,x in bn}; ms=([q for q in bs-have if d[q[1]+64,q[2]&511,q[0]&511]]); r['엔티티 없는 상자류']=len(ms); ms and print('엔티티 없음',ms,[str(N[V1[q[1]+64,q[2]&511,q[0]&511]]) for q in ms]); r['블록 없는 엔티티']=sum(1 for x,y,z in have if -64<=y<256 and T['air'][V1[y+64,z&511,x&511]])
    sn=T['snow'][V1]; un=np.zeros_like(sn); un[1:]=sn[1:]&(T['air'][V1[:-1]]|T['fluid'][V1[:-1]]|sn[:-1]); r['받침 없는 눈 겹']=int((un&d).sum()); FL.extend([[int(x)+rx*512,int(y)-64,int(z)+b] for y,z,x in np.argwhere(un&d)]); return n,dict(r),out,FL
if __name__=='__main__':
    t=collections.Counter(); A=[]
    with ProcessPoolExecutor(5) as ex:
        for n,r,o,g in ex.map(one,sorted(json.load(open('바탕해시.json')))): t.update(r); A+=g; o and print(n,o[:12])
    print(dict(t)); '--지움' in sys.argv and json.dump((json.load(open('지울칸.json')) if Path('지울칸.json').exists() else [])+A,open('지울칸.json','w'))
