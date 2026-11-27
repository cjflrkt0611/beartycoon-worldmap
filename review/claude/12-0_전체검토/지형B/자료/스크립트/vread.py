"""전체 월드맵용 판독: 작업장 월드 전체(12x12 리전) 높이맵 — 읽기 전용. (03-1A_조사.py 복사본)

외부 모듈(W01/W02 base·common) 없이 numpy+zlib만 쓴다. 월드 파일은 열기만 하고 쓰지 않는다.
출력 (작업장 안):
  Editing/03-1A_ground.npy   int16 [2048,6000]  자연 지반 최상단 Y (나무·풀·눈층·유체 제외), 없음=-64
  Editing/03-1A_top.npy      int16             모든 블록 최상단 Y (나무·구조물 포함)
  Editing/03-1A_fluid.npy    int16             유체(물·용암) 최상단 Y, 없음=-64
  Editing/03-1A_cls.npy      uint8             지반 최상단 재질 분류 (CLS 참고)
  Editing/03-1A_lava.npy     bool              최상단 유체가 용암
  Preview/03-1A_현황_평면고도.png
실행:  python -I Source/03-1A_조사.py
"""
from pathlib import Path
import sys, zlib, struct, json, time
import numpy as np

WS = Path(__file__).resolve().parents[1]
REGION0 = Path(r'/c/Users/처리/AppData/Local/Temp/claude/38cc650df89c5242/a7603fd1-8044-47b4-aaf4-68e87003ad76/scratchpad/정본분석사본/dimensions/minecraft/overworld/region'.replace('/c/','C:/'))
ED0 = Path(r'/c/Users/처리/AppData/Local/Temp/claude/38cc650df89c5242/a7603fd1-8044-47b4-aaf4-68e87003ad76/scratchpad/map'.replace('/c/','C:/')); PV = ED0
ZR = range(0, 12)           # 전체 월드 (읽기 전용)
XR = range(0, 12)
W, H = 6000, 6000
NONE = -64

# ---------------- 최소 NBT 파서 ----------------
def _nbt(b, p, t):
    if t == 1: return struct.unpack_from('>b', b, p)[0], p+1   # 부호 있는 바이트 (섹션 Y 음수)
    if t == 2: return struct.unpack_from('>h', b, p)[0], p+2
    if t == 3: return struct.unpack_from('>i', b, p)[0], p+4
    if t == 4: return struct.unpack_from('>q', b, p)[0], p+8
    if t == 5: return struct.unpack_from('>f', b, p)[0], p+4
    if t == 6: return struct.unpack_from('>d', b, p)[0], p+8
    if t == 7:
        n = struct.unpack_from('>i', b, p)[0]; p += 4; return b[p:p+n], p+n
    if t == 8:
        n = struct.unpack_from('>H', b, p)[0]; p += 2; return b[p:p+n].decode('utf-8', 'replace'), p+n
    if t == 9:
        et = b[p]; n = struct.unpack_from('>i', b, p+1)[0]; p += 5; out = []
        for _ in range(n):
            v, p = _nbt(b, p, et); out.append(v)
        return out, p
    if t == 10:
        d = {}
        while True:
            tt = b[p]; p += 1
            if tt == 0: return d, p
            n = struct.unpack_from('>H', b, p)[0]; p += 2
            k = b[p:p+n].decode('utf-8', 'replace'); p += n
            d[k], p = _nbt(b, p, tt)
    if t == 11:
        n = struct.unpack_from('>i', b, p)[0]; p += 4
        return np.frombuffer(b, '>i4', n, p), p+4*n
    if t == 12:
        n = struct.unpack_from('>i', b, p)[0]; p += 4
        return np.frombuffer(b, '>u8', n, p).astype(np.uint64), p+8*n
    raise ValueError(t)

def parse(b):
    assert b[0] == 10
    n = struct.unpack_from('>H', b, 1)[0]
    return _nbt(b, 3+n, 10)[0]

def chunks(raw):
    for i in range(1024):
        loc = int.from_bytes(raw[i*4:i*4+4], 'big')
        if not loc: continue
        pos = (loc >> 8)*4096
        size = int.from_bytes(raw[pos:pos+4], 'big'); comp = raw[pos+4]
        data = raw[pos+5:pos+4+size]
        if comp == 2: data = zlib.decompress(data)
        elif comp == 1:
            import gzip; data = gzip.decompress(data)
        elif comp != 3: raise ValueError(('압축형식', comp))
        yield parse(data)

def unpack(data, n):
    bits = max(4, int(np.ceil(np.log2(n))))
    per = 64//bits
    idx = np.arange(4096)
    words = data[idx//per]
    sh = ((idx % per)*bits).astype(np.uint64)
    return ((words >> sh) & np.uint64((1 << bits)-1)).astype(np.int32)

# ---------------- 블록 분류 ----------------
PLANT = ('leaves', '_log', '_wood', 'sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium',
         'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower', 'bush', 'vine',
         'torch', 'sign', 'fence', 'button', 'carpet', 'kelp', 'seagrass', 'coral', 'ladder', 'lantern',
         'campfire', 'rail', 'sugar_cane', 'bamboo', 'berry', 'pointed_dripstone', 'mushroom', 'banner',
         'head', 'skull', 'pane', 'bars', 'chain', 'door', 'trapdoor', 'pressure_plate', 'frogspawn',
         'propagule', 'roots', 'petals', 'dripleaf', 'spore', 'azalea', 'lichen', 'eyeblossom', 'leaf_litter',
         'cactus_flower', 'firefly')
PLANT_EXACT = {'short_grass', 'tall_grass', 'grass', 'fern', 'large_fern', 'snow', 'dead_bush', 'cobweb',
               'short_dry_grass', 'tall_dry_grass', 'bush', 'cactus', 'fire', 'soul_fire', 'light'}
FLUID = {'water', 'lava', 'bubble_column'}
# 재질 분류(지반 최상단): 0 없음 1 눈 2 얼음 3 돌·암석 4 잔디·흙 5 모래·자갈 6 화산(현무암·흑암·마그마) 7 테라코타 8 인공(판재·벽돌·길) 9 기타
def cls_of(n):
    if n in ('snow_block', 'powder_snow'): return 1
    if 'ice' in n: return 2
    if n in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mud', 'moss_block', 'mycelium', 'farmland'): return 4
    if n == 'dirt_path': return 8
    if 'sand' in n and 'stone' not in n or n in ('gravel', 'clay', 'suspicious_sand', 'suspicious_gravel'): return 5
    if n in ('basalt', 'smooth_basalt', 'polished_basalt', 'blackstone', 'magma_block', 'obsidian', 'crying_obsidian', 'tuff'): return 6
    if 'terracotta' in n: return 7
    if any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'polished', 'cut_', 'smooth_', 'chiseled', 'glass', 'wool', 'concrete')): return 8
    if any(k in n for k in ('stone', 'andesite', 'diorite', 'granite', 'deepslate', 'calcite', 'dripstone', 'ore', 'bedrock')): return 3
    return 9

def kind_of(n):
    """0 공기 1 식생·소품(무시) 2 유체 3 지반"""
    if n.endswith('air') or n == 'void_air': return 0
    if n in FLUID: return 2
    if n in PLANT_EXACT or any(k in n for k in PLANT): return 1
    return 3

_cache = {}
def classify(name):
    r = _cache.get(name)
    if r is None:
        r = _cache[name] = (kind_of(name), cls_of(name), name == 'lava')
    return r



import os
REGION = Path(os.environ.get('VREG','.'))
def work(a):
    rx,rz=a
    path = REGION/f'r.{rx}.{rz}.mca'
    G=np.full((512,512),NONE,np.int16);F=G.copy();C=np.zeros((512,512),np.uint8);L=np.zeros((512,512),bool)
    NM=np.full((512,512),-1,np.int32); BI=np.full((128,128),-1,np.int32); FULL=np.zeros((32,32),bool)
    names={}; bnames={}
    if not path.exists(): return rx,rz,G,F,C,L,NM,BI,FULL,names,bnames
    raw=path.read_bytes()
    for root in chunks(raw):
        cx,cz=root['xPos'],root['zPos']; lx0,lz0=(cx-rx*32)*16,(cz-rz*32)*16
        if not (0<=lx0<512 and 0<=lz0<512): continue
        st=str(root.get('Status',''))
        FULL[lz0//16,lx0//16]= st.endswith('full')
        g=np.full((16,16),NONE,np.int16);fl=g.copy()
        gc=np.zeros((16,16),np.uint8);lv=np.zeros((16,16),bool);nm=np.full((16,16),-1,np.int32)
        secs=sorted(root['sections'],key=lambda s:-s['Y']); bsec={}
        for s in secs:
            bb=s.get('biomes')
            if bb: bsec[s['Y']]=bb
            bs=s.get('block_states')
            if not bs: continue
            pal=[p['Name'].split(':')[-1] for p in bs['palette']]
            gid=np.array([names.setdefault(n,len(names)) for n in pal],np.int32)
            info=[classify(n) for n in pal]
            kinds=np.array([i[0] for i in info],np.int8)
            if (kinds==0).all(): continue
            ids=np.zeros(4096,np.int32) if len(pal)==1 else unpack(bs['data'],len(pal))
            ids=ids.reshape(16,16,16); k=kinds[ids]
            cl=np.array([i[1] for i in info],np.uint8)[ids]; il=np.array([i[2] for i in info],bool)[ids]
            yb=s['Y']*16
            for ly in range(15,-1,-1):
                y=yb+ly; kl=k[ly]
                m=(fl==NONE)&(g==NONE)&(kl==2); fl[m]=y; lv[m]=il[ly][m]
                m=(g==NONE)&(kl==3); g[m]=y; gc[m]=cl[ly][m]; nm[m]=gid[ids[ly]][m]
            if (g!=NONE).all(): break
        for bz in range(4):
            for bx in range(4):
                y=int(g[bz*4,bx*4]);
                if y==NONE: y=62
                sy=y//16; bb=bsec.get(sy)
                if not bb: continue
                bp=[p.split(':')[-1] if isinstance(p,str) else str(p) for p in bb['palette']]
                if len(bp)==1: bi=0
                else:
                    bits=max(1,int(np.ceil(np.log2(len(bp))))); per=64//bits; ix=np.arange(64)
                    arr=((np.asarray(bb['data'],dtype=np.uint64)[ix//per]>>((ix%per)*bits).astype(np.uint64))&np.uint64((1<<bits)-1)).astype(np.int32)
                    by=(y-sy*16)//4; bi=int(arr[by*16+bz*4+bx])
                BI[lz0//4+bz,lx0//4+bx]=bnames.setdefault(bp[bi],len(bnames))
        sl=(slice(lz0,lz0+16),slice(lx0,lx0+16))
        G[sl]=g;F[sl]=fl;C[sl]=gc;L[sl]=lv;NM[sl]=nm
    return rx,rz,G,F,C,L,NM,BI,FULL,names,bnames
if __name__=='__main__':
    import sys, json
    from multiprocessing import Pool
    out=Path(sys.argv[1]); x0,z0,x1,z1=map(int,sys.argv[2:6])  # 블록 범위 [x0,x1)
    rxs=range(x0//512,(x1-1)//512+1); rzs=range(z0//512,(z1-1)//512+1)
    W=(len(rxs))*512; H=len(rzs)*512; ox=rxs[0]*512; oz=rzs[0]*512
    G=np.full((H,W),NONE,np.int16);F=G.copy();C=np.zeros((H,W),np.uint8);L=np.zeros((H,W),bool);NMg=np.full((H,W),-1,np.int32)
    BIg=np.full((H//4,W//4),-1,np.int32); FU=np.zeros((H//16,W//16),bool); gn={}; gb={}
    with Pool(6) as p:
        for rx,rz,g,f,c,l,nm,bi,fu,names,bnames in p.imap_unordered(work,[(x,z) for z in rzs for x in rxs]):
            a=(rz*512-oz); b=(rx*512-ox); sl=(slice(a,a+512),slice(b,b+512))
            G[sl]=g;F[sl]=f;C[sl]=c;L[sl]=l;FU[a//16:a//16+32,b//16:b//16+32]=fu
            inv={v:gn.setdefault(k,len(gn)) for k,v in names.items()}
            lut=np.array([inv[i] for i in range(len(names))]+[-1],np.int32); n2=nm.copy(); n2[n2<0]=len(names); NMg[sl]=lut[n2]
            binv={v:gb.setdefault(k,len(gb)) for k,v in bnames.items()}
            blut=np.array([binv[i] for i in range(len(bnames))]+[-1],np.int32); b2=bi.copy(); b2[b2<0]=len(bnames); BIg[a//4:a//4+128,b//4:b//4+128]=blut[b2]
    s=(slice(z0-oz,z1-oz),slice(x0-ox,x1-ox)); s4=(slice((z0-oz)//4,(z1-oz)//4),slice((x0-ox)//4,(x1-ox)//4)); s16=(slice((z0-oz)//16,(z1-oz)//16),slice((x0-ox)//16,(x1-ox)//16))
    np.savez_compressed(out,ground=G[s],fluid=F[s],cls=C[s],lava=L[s],gname=NMg[s],biome4=BIg[s4],full=FU[s16],origin=np.array([x0,z0]))
    json.dump({'blocks':list(gn),'biomes':list(gb)},open(str(out)+'.json','w',encoding='utf8'))
    print('saved',out,G[s].shape,'full chunks',FU[s16].mean())
