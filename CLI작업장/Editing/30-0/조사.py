"""설원 열 조사(읽기만): 땅속 빈칸, 물·얼음, 엔티티 블록, 사람 손 재료 덩이"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; from concurrent.futures import ProcessPoolExecutor; import collections,time
NAT={'stone','dirt','grass_block','coarse_dirt','snow_block','snow','powder_snow','ice','packed_ice','blue_ice','gravel','andesite','diorite','granite','tuff','calcite','deepslate','podzol','rooted_dirt','mud','clay','sand','sandstone','cobblestone','mossy_cobblestone','moss_block','air','water','bedrock','frosted_ice','cobbled_deepslate','dead_bush','leaf_litter','bush','fern','large_fern','short_grass','tall_grass','cave_air'}
def one(a):
    rx,rz=a; raw=(Path(L.AR)/f'r.{rx}.{rz}.mca').read_bytes(); cav=np.zeros((512,512),np.int16); lo=cav.copy(); hi=cav.copy(); be=[]; cnt=collections.Counter()
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        r=io.parse(p)[1]; v=io.chunk_volume(r); T=C.tables(); N=np.array(io.REG.names); m=C.colmaps(v); g=m['hg'].astype(int); y=np.arange(384)[:,None,None]
        op=(T['air'][v]|T['fluid'][v])&(y<g[None]); s=np.s_[(i//32)*16:(i//32)*16+16,(i%32)*16:(i%32)*16+16]; cav[s]=op.sum(0); lo[s]=np.where(op.any(0),np.argmax(op,0),0); hi[s]=np.where(op.any(0),383-np.argmax(op[::-1],0),0)
        if 'block_entities' in r:
            for q in list(r['block_entities'][1][1]):
                x,yy,z=[io.gint(q,k) for k in 'xyz']; be.append((x,yy,z,str(N[v[yy+64,z&15,x&15]])))
        u,c=np.unique(v,return_counts=True)
        for q,k in zip(u,c): cnt[str(N[q])]+=int(k)
    return a,cav,lo,hi,be,cnt
if __name__=='__main__':
    t=time.time(); W=(11-6+1)*512; O={k:np.zeros((3*512,W),np.int16) for k in('cav','lo','hi')}; BE=[]; CN=collections.Counter()
    with ProcessPoolExecutor(6) as ex:
        for (rx,rz),c,lo,hi,be,cnt in ex.map(one,[(x,z) for x in range(6,12) for z in range(3)]):
            s=np.s_[rz*512:rz*512+512,(rx-6)*512:(rx-6)*512+512]; O['cav'][s]=c;O['lo'][s]=lo;O['hi'][s]=hi; BE+=be; CN+=cnt
    np.savez_compressed('조사.npz',**O,o=np.array([3072,0])); import json; json.dump(BE,open('블록엔티티.json','w',encoding='utf8'),ensure_ascii=False)
    print(round(time.time()-t)); print([(n,c) for n,c in CN.most_common() if n not in NAT][:90]); print(collections.Counter(q[3] for q in BE if 3400<q[0]<5900 and q[2]<1500))
    lab,n=ndi.label(O['cav']>2); sl=ndi.find_objects(lab)
    for i,s in enumerate(sl):
        a=int((lab[s]==i+1).sum())
        if a>60 and s[0].start<1450: print('빈속',s[1].start+3072,s[1].stop+3072,s[0].start,s[0].stop,a,'높이',int(O['lo'][s][lab[s]==i+1].min())-64,int(O['hi'][s][lab[s]==i+1].max())-64,'최대칸',int(O['cav'][s][lab[s]==i+1].max()))
