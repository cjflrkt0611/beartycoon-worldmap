exec(open('공용.py',encoding='utf8').read())
OLD=Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261230_1839\dimensions\minecraft\overworld\region')
BOX={'광1':(3218,3258,89,105,3229,3253),'광3':(1118,1155,-9,15,2508,2536),'광4':(4961,4989,-6,17,2852,2878),'광5':(1056,1123,41,72,1211,1249),'광6':(5026,5050,38,70,1983,2015),'광7':(4042,4067,-16,11,479,524),'광8':(3298,3336,-15,14,5188,5230),'광9':(1851,1897,-12,22,4440,4492),'광10':(2838,2883,-5,30,1356,1383)}
from collections import Counter
cnt=Counter(); out=[]; be=[]; keys=Counter(); rg={}
def bes(r): 
    L=list(r['block_entities'][1][1]) if 'block_entities' in r else []
    return {tuple(io.gint(g,t) for t in 'xyz'):repr(g) for g in L}
for f in ['2.2','2.4','3.8','5.2','6.10','6.6','7.0','7.1','9.3','9.5']:
    A=(OLD/f'r.{f}.mca').read_bytes(); B=(AR/f'r.{f}.mca').read_bytes(); rx,rz=map(int,f.split('.'))
    for i in range(1024):
        a,b=io.payload(A,i),io.payload(B,i)
        if a==b: continue
        if a is None or b is None: print('청크 생김/없어짐',f,i); continue
        ra,rb=io.parse(a)[1],io.parse(b)[1]; va,vb=io.chunk_volume(ra),io.chunk_volume(rb); ox,oz=(rx*32+i%32)*16,(rz*32+i//32)*16
        for k in set(ra)|set(rb):
            if k not in ra or k not in rb: keys['필드 유무 '+k]+=1
            elif k not in('sections','block_entities') and repr(ra[k])!=repr(rb[k]): keys[k]+=1
        bio=lambda r:{repr(s['Y']):repr(s.get('biomes')) for s in r['sections'][1][1]}
        x_,y_=bio(ra),bio(rb)
        if any(x_[k]!=y_.get(k) for k in x_): keys['바이옴']+=1
        if len(ra['sections'][1][1])!=len(rb['sections'][1][1]): keys['섹션 수']+=1
        for y,z,x in np.argwhere(va!=vb):
            p=(ox+int(x),int(y)-64,oz+int(z)); n=next((n for n,q in BOX.items() if q[0]<=p[0]<=q[1] and q[2]<=p[1]<=q[3] and q[4]<=p[2]<=q[5]),None)
            cnt[n]+=1; 
            if n: m=rg.setdefault(n,[list(p),list(p)]); m[0]=[min(u,v) for u,v in zip(m[0],p)]; m[1]=[max(u,v) for u,v in zip(m[1],p)]
            if n is None: out.append((p,io.REG.keys[int(va[y,z,x])],io.REG.keys[int(vb[y,z,x])]))
        ea,eb=bes(ra),bes(rb)
        for p in set(ea)|set(eb):
            if ea.get(p)!=eb.get(p): be.append((p,ea.get(p,'없음')[:160],eb.get(p,'없음')[:160]))
        # 엔티티 필요한 블록이 엔티티 없이 놓였는지
        N=np.array(io.REG.names+['?']).astype(str)[vb]; q=np.isin(N,['barrel','chest','campfire','soul_campfire','lectern','brewing_stand','furnace','blast_furnace','smoker','hopper','bell','decorated_pot','skeleton_skull','beehive','bee_nest','sculk_sensor','spawner'])|np.char.endswith(N,('_banner'))|np.char.endswith(N,('_sign'))|np.char.endswith(N,('_shelf'))
        for y,z,x in np.argwhere(q):
            p=(ox+int(x),int(y)-64,oz+int(z))
            if p not in eb: print('블록 엔티티 없음',p,N[y,z,x])
        for p in eb:
            if vb[p[1]+64,p[2]&15,p[0]&15]==io.REG.get('air'): print('빈 칸에 남은 엔티티',p)
print('칸',cnt,'합',sum(cnt.values())); print('범위',rg); print('범위 밖',len(out),out[:20]); print('청크 필드 차이',keys); print('블록 엔티티 차이',len(be)); [print(' ',q) for q in be]
