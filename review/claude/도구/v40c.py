import os,sys,json,numpy as np,collections
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
D=os.path.dirname(os.path.abspath(__file__))
O=os.path.join(B,'CLI작업장','백업','06-10'); SN=os.path.join(B,'CLI작업장','월드','BearTycoon_W07_6000','dimensions','minecraft','overworld','region')
N=io.REG.names
AIR={i for i,n in enumerate(N) if n in('air','cave_air','void_air')}
WAT={i for i,n in enumerate(N) if n in('water','bubble_column')}
NAT=('stone','dirt','grass_block','andesite','diorite','granite','tuff','deepslate','gravel','sand','cobblestone','mossy_cobblestone','calcite','clay','moss','glow_lichen','vine','cave_vines','shroomlight','soul_sand','amethyst','budding','cluster','bud','dripstone','magma','obsidian','basalt','blackstone','ore','coarse_dirt','rooted_dirt','podzol','snow','ice','leaves','log','grass','fern','flower','mushroom','iron_door','stone_button','ladder','lichen','spore','azalea','bedrock','air','water','lava','bubble','terracotta','sandstone','mud','packed','smooth_basalt','mycelium','pointed','lily','dandelion','poppy','bush','berries','root','carpet','short','tall','seagrass','kelp','crying','gilded','netherrack','cobbled','raw_','copper')
def nat(n): return any(k in n for k in NAT) and n!='dirt_path'
def work(f):
    ro=open(os.path.join(O,f),'rb').read(); rw=open(os.path.join(SN,f),'rb').read()
    rx,rz=map(int,f.split('.')[1:3])
    st=collections.Counter(); art=collections.Counter(); box=[9e9,9e9,9e9,-9e9,-9e9,-9e9]; wa=[0,0]; fl=[0,0]; newn=collections.Counter()
    xs=[];zs=[]
    for i in range(1024):
        po,pw=io.payload(ro,i),io.payload(rw,i)
        if po==pw: continue
        _,a=io.parse(po); _,b=io.parse(pw); va=io.chunk_volume(a); vb=io.chunk_volume(b)
        AIR={i for i,n in enumerate(N) if n in('air','cave_air','void_air')}; WAT={i for i,n in enumerate(N) if n in('water','bubble_column')}
        d=va!=vb
        if not d.any(): continue
        ys,zz,xx=np.nonzero(d); cx,cz=i%32,i//32
        X=rx*512+cx*16+xx; Z=rz*512+cz*16+zz; Y=ys-64
        box=[min(box[0],X.min()),min(box[1],Y.min()),min(box[2],Z.min()),max(box[3],X.max()),max(box[4],Y.max()),max(box[5],Z.max())]
        xs+=list(X[::50]);zs+=list(Z[::50])
        ia=np.isin(va,list(AIR)); ib=np.isin(vb,list(AIR))
        st['dig']+=int((d&~ia&ib).sum()); st['fill']+=int((d&ia&~ib).sum()); st['swap']+=int((d&~ia&~ib).sum())
        for u,c in zip(*np.unique(va[d],return_counts=True)):
            if not nat(N[u]): art[N[u]]+=int(c)
        for u,c in zip(*np.unique(vb[d],return_counts=True)): newn[N[u]]+=int(c)
        for k,v in ((0,va),(1,vb)):
            w=np.isin(v,list(WAT)); a_=np.isin(v,list(AIR))
            wa[k]+=int((w[1:]&a_[:-1]).sum())   # water with air directly below (within chunk)
            s=~a_&~w
            # floating solids: solid with air above and below and 4 sides (inner)
            fs=s[1:-1,1:-1,1:-1]&a_[2:,1:-1,1:-1]&a_[:-2,1:-1,1:-1]&a_[1:-1,2:,1:-1]&a_[1:-1,:-2,1:-1]&a_[1:-1,1:-1,2:]&a_[1:-1,1:-1,:-2]
            fl[k]+=int(fs.sum())
    return f,dict(st=dict(st),box=[int(v) for v in box],art_before=dict(art.most_common(15)),new=dict(newn.most_common(25)),water_air_below=wa,float_solid=fl)

if __name__=='__main__':
    from multiprocessing import Pool
    fs=sorted(f for f in os.listdir(O) if f.endswith('.mca'))
    with Pool(8) as p: res=dict(p.map(work,fs))
    json.dump(res,open(os.path.join(D,'v40c.json'),'w'),ensure_ascii=False,indent=1,default=int)
    tot=collections.Counter()
    for f,r in res.items():
        tot['wab_o']+=r['water_air_below'][0]; tot['wab_w']+=r['water_air_below'][1]; tot['fl_o']+=r['float_solid'][0]; tot['fl_w']+=r['float_solid'][1]
        if r['art_before']: print(f,'art',r['art_before'])
        if r['float_solid'][1]>r['float_solid'][0] or r['water_air_below'][1]: print(f,'float',r['float_solid'],'wab',r['water_air_below'])
    print(dict(tot))
