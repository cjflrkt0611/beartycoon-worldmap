"""④ Write the Poni remake: terrain columns (strata, grass mesa tops, canyon floors, zones)."""
import sys,math,json; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from poni_geo import *
from scipy import ndimage
H=build(); np.save('/home/claude/r2/log/poni_H.npy',H)
B={n:gid(n) for n in ['grass_block','dirt','coarse_dirt','gravel','sand','sandstone','stone','andesite','cobblestone','mossy_cobblestone',
   'terracotta','red_terracotta','orange_terracotta','brown_terracotta','white_terracotta','light_gray_terracotta','red_sand',
   'basalt','blackstone','deepslate','tuff','moss_block','rooted_dirt']}
STRATA=['red_terracotta','red_terracotta','terracotta','orange_terracotta','red_terracotta','brown_terracotta','terracotta','red_terracotta','white_terracotta','red_terracotta','orange_terracotta','terracotta']
rng=np.random.default_rng(20261113)
def blob(sig):
    r=ndimage.gaussian_filter(rng.standard_normal(H.shape),sig); return r/r.std()
NZ1=blob(2.5); NZ2=blob(4.0); NZ3=nz(0.9,42)
def strata(i,j,y):
    k=(y+int(round(2.2*NZ3[i,j])))//3
    return B[STRATA[k%len(STRATA)]]
SLOPE=np.hypot(*np.gradient(H.astype(float)))
def edit(x,z,g,col):
    i,j=z-z0,x-x0
    if not LAND[i,j]: return
    t=int(H[i,j]); n=NZ1[i,j]; n2=NZ2[i,j]
    for y in range(55,t+1): col[y+64]=strata(i,j,y)
    col[t+65:]=0
    sl=SLOPE[i,j]; top=t>=int(TOP[i,j])-1
    if Z['beach'][i,j]:
        col[t+64]=B['sand']; col[max(55,t-3)+64:t+64]=B['sandstone']; return
    if Z['black'][i,j]:
        col[t+64]=B['basalt'] if n>0.2 else B['blackstone'] if n>-0.4 else B['deepslate'] if n2>0 else B['tuff']
        for y in range(max(55,t-4),t): col[y+64]=B['blackstone'] if (y+x)%3 else B['basalt']
        return
    if Z['ne'][i,j]:
        col[t+64]=B['stone'] if n>0.3 else B['andesite'] if n>-0.2 else B['gravel'] if n2>0.3 else B['coarse_dirt']
        for y in range(max(55,t-3),t): col[y+64]=B['stone']
        return
    if top or sl<0.9:                       # flat ground: grass tops (mesa) or canyon floors
        if top or Z['village'][i,j] or Z['south'][i,j]:
            col[t+64]=B['grass_block']; col[t+61:t+64]=B['dirt']
        else:                                # canyon floor: red earth, gravel and grass patches
            col[t+64]=B['red_sand'] if n>0.45 else B['coarse_dirt'] if n>-0.15 else B['grass_block'] if n2>0.35 else B['gravel']
            if names[col[t+64]]=='red_sand': col[t+63]=B['red_terracotta']
        return
    # cliff faces: green upper rim (grass/moss), red strata below
    rim=TOP[i,j]-t
    if rim<=7 and n2>-0.2: col[t+64]=B['grass_block'] if sl<2.2 else B['moss_block']
    elif n>0.85 and sl<3.5: col[t+64]=B['moss_block']
if __name__=='__main__':
    a,b=edit_area('포니_지형',BOX,edit)
