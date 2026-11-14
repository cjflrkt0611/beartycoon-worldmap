import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from scipy import ndimage as nd
g=np.load('rb_ground.npy').astype(np.int32);h=np.load('rb_height.npy').astype(np.int32);t=np.load('rb_topid.npy');water=np.load('m/water.npy');o=np.load('m/owner05.npy')
NAT=set(['grass_block','dirt','coarse_dirt','podzol','mud','stone','andesite','gravel','sand','short_grass','tall_grass','fern','large_fern','water','oak_leaves','spruce_leaves','birch_leaves','dark_oak_leaves','cherry_leaves','oak_log','spruce_log','birch_log','dark_oak_log','mangrove_roots','mangrove_leaves','mangrove_log','moss_block','moss_carpet','lily_pad','seagrass','tall_seagrass','sugar_cane','dead_bush','pink_petals','rooted_dirt','clay','dirt_path','snow','snow_block','muddy_mangrove_roots','vine','azalea_leaves','flowering_azalea_leaves','reeds'])
built=~np.isin(t,[i for i,n in enumerate(names) if n in NAT])
# existing academy structures
q=built&(o==12)&(h-g>2)
L,n=nd.label(nd.binary_dilation(q,iterations=2));s=np.bincount(L.ravel());s[0]=0
print('built clusters in TM')
for i in np.argsort(-s)[:8]:
    if s[i]<100:break
    zz,xx=np.nonzero(L==i); print([int(xx.min()),int(zz.min()),int(xx.max()),int(zz.max())],int(s[i]),'h max',int(h[L==i].max()), 'top blocks',sorted(set(names[k] for k in np.unique(t[(L==i)&q])))[:8])
WL=66
x0,z0,x1,z1=1250,3950,2400,4900
G=g[z0:z1,x0:x1];Wt=water[z0:z1,x0:x1];B=built[z0:z1,x0:x1]&((h-g)[z0:z1,x0:x1]>2)
dry_ok=(~Wt)&(G>=WL+3)
S=100
def box(a): 
    c=np.cumsum(np.cumsum(np.pad(a.astype(np.int64),((1,0),(1,0))),0),1); return c[S:,S:]-c[:-S,S:]-c[S:,:-S]+c[:-S,:-S]
frac_ok=box(dry_ok)/S/S; frac_w=box(Wt)/S/S; mean=box(G)/S/S; built_n=box(B)
mx=nd.maximum_filter(G,size=S,origin=(-S//2,-S//2))[:frac_ok.shape[0],:frac_ok.shape[1]]
mn=nd.minimum_filter(np.where(Wt,99,G),size=S,origin=(-S//2,-S//2))[:frac_ok.shape[0],:frac_ok.shape[1]]
score=frac_ok-0.02*np.clip(mx-mn-4,0,None)
cands=[];used=np.zeros_like(score,bool)
order=np.argsort(-score,axis=None)
for idx in order[:200000]:
    zi,xi=np.unravel_index(idx,score.shape)
    if used[zi,xi]:continue
    X,Z=xi+x0,zi+z0
    win=G[zi:zi+S,xi:xi+S]; wwin=Wt[zi:zi+S,xi:xi+S]
    base=int(np.median(win[~wwin])) if (~wwin).any() else WL
    base=max(base,WL+3)
    cut=int(np.clip(win-base,0,None)[~wwin].sum()); fill=int(np.clip(base-win,0,None)[~wwin].sum())+int(((base-WL)+2)*wwin.sum())
    cands.append(dict(corner_min_xz=[int(X),int(Z)],corner_max_xz=[int(X+S-1),int(Z+S-1)],center_xz=[int(X+S//2),int(Z+S//2)],usable_now=round(float(frac_ok[zi,xi]),3),water_frac=round(float(frac_w[zi,xi]),3),
       ground_mean=round(float(mean[zi,xi]),1),ground_min_dry=int(mn[zi,xi]),ground_max=int(mx[zi,xi]),proposed_base_y=base,cut_blocks=cut,fill_blocks_est=fill,built_columns=int(built_n[zi,xi]),
       dist_to_old_academy=int(np.hypot(X+S//2-1787,Z+S//2-4428)),inside_TM_owner=bool((o[Z:Z+S,X:X+S]==12).mean()>0.99)))
    used[max(0,zi-S):zi+S,max(0,xi-S):xi+S]=True
    if len(cands)>=8:break
for c in cands: print(c)
json.dump(cands,open('m/academy_candidates.json','w'),ensure_ascii=False,indent=1)
