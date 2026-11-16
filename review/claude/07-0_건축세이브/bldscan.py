import os,sys,numpy as np,collections,json
from multiprocessing import Pool
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
NAT=('air','cave_air','void_air','stone','dirt','grass_block','andesite','diorite','granite','tuff','deepslate','gravel','sand','sandstone','water','lava','bedrock','coal_ore','iron_ore','copper_ore','gold_ore','redstone_ore','lapis_ore','diamond_ore','emerald_ore','clay','snow','snow_block','ice','podzol','coarse_dirt','rooted_dirt','mud','calcite','dripstone','pointed_dripstone','moss','glow_lichen','vine','kelp','seagrass','tall_seagrass','short_grass','tall_grass','fern','large_fern','dead_bush','cactus','sugar_cane','lily_pad','leaves','_log','mushroom','flower','dandelion','poppy','tulip','daisy','allium','orchid','bluet','cornflower','lily_of','bush','sweet_berry','azalea','spore','root','amethyst','budding','cluster','magma','obsidian','smooth_basalt','basalt','blackstone','packed_ice','blue_ice','powder_snow','leaf_litter','wildflowers','firefly','dry_grass','cave_vines','hanging_roots','big_dripleaf','small_dripleaf','moss_carpet','pale_moss','pale_hanging','smooth_basalt','terracotta','red_sand','bubble_column','pumpkin','melon','seagrass','coral','sculk','tuff','infested')
def nat(n): return any(k in n for k in NAT) and (n=='smooth_basalt' or not any(k in n for k in ('_bricks','polished','chiseled','cut_','smooth_','stairs','slab','wall','glazed')))
def work(p):
    raw=open(p,'rb').read(); f=os.path.basename(p); rx,rz=map(int,f.split('.')[1:3]); out=[]
    for i in range(1024):
        try: _,c=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(c); N=io.REG.names
        art=np.isin(v,[j for j,n in enumerate(N) if not nat(n)])
        k=int(art.sum())
        if k:
            ys=np.nonzero(art.any((1,2)))[0]
            u,cn=np.unique(v[art],return_counts=True); top=sorted(zip(cn,[N[x] for x in u]),reverse=True)[:4]
            out.append((rx*32+i%32,rz*32+i//32,k,int(ys.min())-64,int(ys.max())-64,top))
    return out
if __name__=='__main__':
    for name in ('마술학원','바람의 수도원'):
        R=os.path.join(B,'CLI작업장','입력','건축세이브_20261117',name,'dimensions','minecraft','overworld','region')
        fs=[os.path.join(R,f) for f in os.listdir(R) if f.endswith('.mca')]
        with Pool(8) as p: res=[c for r in p.map(work,fs) for c in r]
        big=[r for r in res if r[2]>=50]
        if not big: print(name,'없음'); continue
        cx=[r[0] for r in big]; cz=[r[1] for r in big]
        tot=collections.Counter()
        for r in big:
            for c,n in r[5]: tot[n]+=c
        print(name,'인공 청크(50칸↑)',len(big),'합계',sum(r[2] for r in big),'청크X',min(cx),max(cx),'청크Z',min(cz),max(cz),'블록X',min(cx)*16,max(cx)*16+15,'Z',min(cz)*16,max(cz)*16+15,'Y',min(r[3] for r in big),max(r[4] for r in big))
        print('  주재료',tot.most_common(14))
        json.dump(res,open(name+'_scan.json','w',encoding='utf-8'),ensure_ascii=False,default=int)
