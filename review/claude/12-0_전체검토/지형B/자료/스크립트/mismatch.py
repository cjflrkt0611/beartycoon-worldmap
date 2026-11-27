import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy import ndimage as nd
g=load('ground',False).astype(np.float32); gn=load('gname',False); f=load('fluid',False); b4=load('biome4',False)
land = f <= g
# 경사: 3칸 떨어진 높이차/3 의 최대
sl=np.zeros_like(g)
for dz,dx in ((0,3),(3,0)):
    d=np.abs(np.roll(g,-dz,0)-np.roll(g,-dx,1) if False else np.abs(np.roll(np.roll(g,-dz,0),-dx,1)-g))/3
    sl=np.maximum(sl,d)
np.save(A/'slope.npy',sl.astype(np.float16))
water=~land; dw=nd.distance_transform_edt(~water)
np.save(A/'dwater.npy',np.minimum(dw,255).astype(np.uint8))
bio=np.repeat(np.repeat(b4,4,0),4,1)
nameset=lambda *ns: np.isin(gn, [BL.index(n) for n in ns if n in BL])
SNOWB={'snowy_plains','snowy_taiga','snowy_slopes','frozen_peaks','jagged_peaks','grove','frozen_river','ice_spikes','snowy_beach','frozen_ocean','cold_ocean'}
COLD_OK={'windswept_hills','stony_peaks','taiga'}  # 높은 곳에서 눈 오는 바이옴(고도 따라)
def bset(names): return np.isin(bio,[BI.index(n) for n in names if n in BI])
snowtop=nameset('snow_block','powder_snow')
sandtop=nameset('sand','red_sand')
terr=np.isin(gn,[i for i,n in enumerate(BL) if 'terracotta' in n])
stoneflat=nameset('stone','andesite','tuff','cobblestone','diorite','granite','deepslate')&(sl<0.3)
volc=nameset('basalt','smooth_basalt','blackstone','magma_block','obsidian')
mudtop=nameset('mud')
grass=nameset('grass_block')
cases={
 '눈블록_비눈바이옴': land & snowtop & ~bset(SNOWB|COLD_OK),
 '모래_내륙(물12칸밖,사막·악지·해변 밖)': land & sandtop & (dw>12) & ~bset({'desert','badlands','wooded_badlands','eroded_badlands','beach','river','ocean','warm_ocean','lukewarm_ocean'}),
 '테라코타_비악지': land & terr & ~bset({'badlands','wooded_badlands','eroded_badlands'}),
 '잔디_사막·악지': land & grass & bset({'desert','badlands','eroded_badlands'}),
 '평지돌판(경사<0.3)_비산악': land & stoneflat & ~bset({'stony_peaks','jagged_peaks','frozen_peaks','windswept_hills','stony_shore','windswept_gravelly_hills','snowy_slopes'}),
 '화산암_지표': land & volc,
 '진흙_비늪': land & mudtop & ~bset({'swamp','mangrove_swamp','old_lakebed'}),
}
res={}
H=np.zeros(g.shape,np.uint8)
for k,(nm,m) in enumerate(cases.items()):
    H[m]=k+1
    per={}
    for r,(x0,z0,x1,z1) in REG.items():
        s=(slice(z0,z1),slice(x0,x1)); n=int(m[s].sum()); L=int(land[s].sum())
        if n: per[r]=(n, round(100*n/L,2))
    lab,nl=nd.label(m); sz=np.bincount(lab.ravel())[1:]
    big=np.argsort(-sz)[:5]; blobs=[]
    for b in big:
        if sz[b]<64: continue
        zz,xx=np.nonzero(lab[...]==b+1) if False else (None,None)
        blobs.append(int(sz[b]))
    res[nm]=dict(total=int(m.sum()), 지역별=per, 큰덩어리칸=blobs)
    print(nm, res[nm])
# 큰 덩어리 중심 좌표
out={}
for k,(nm,m) in enumerate(cases.items()):
    lab,nl=nd.label(m); sz=np.bincount(lab.ravel()); sz[0]=0
    top=np.argsort(-sz)[:6]; objs=nd.find_objects(lab)
    L=[]
    for t in top:
        if sz[t]<200: continue
        sl_=objs[t-1]; L.append(dict(칸=int(sz[t]), x=[sl_[1].start,sl_[1].stop], z=[sl_[0].start,sl_[0].stop]))
    out[nm]=L
res['큰덩어리']=out
json.dump(res,open(A/'mismatch.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
np.save(A/'mismatch_map.npy',H)
print(json.dumps(out,ensure_ascii=False,indent=0))
