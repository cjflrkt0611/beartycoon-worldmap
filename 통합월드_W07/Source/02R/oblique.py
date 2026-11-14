"""Simple oblique (isometric-ish) renderer of a surface: columns painted back-to-front."""
import sys; sys.path.insert(0,'/home/claude/r2/scripts')
from viz import *
COL.update({'red_terracotta':(150,62,48),'orange_terracotta':(160,85,40),'brown_terracotta':(77,51,36),'white_terracotta':(209,178,161),'red_sand':(190,100,50),'coarse_dirt':(120,85,60),'moss_block':(90,110,50),'basalt':(80,80,85),'blackstone':(40,36,40),'deepslate':(80,80,82),'tuff':(108,109,102),'spruce_planks':(115,85,50),'spruce_fence':(100,75,45),'snow_block':(240,245,250),'stone_brick_stairs':(140,139,132),'cobblestone':(120,120,120),'mossy_cobblestone':(100,115,90),'cracked_stone_bricks':(118,116,110),'andesite':(136,136,136),'diorite':(190,190,190),'polished_andesite':(140,140,140),'jungle_leaves':(50,120,40),'oak_leaves':(60,110,50),'jungle_log':(90,70,40),'oak_log':(100,80,50)})
def colors(top,names):
    lut=np.zeros((len(names),3)); 
    for i,n in enumerate(names):
        n=str(n); c=COL.get(n)
        if c is None:
            c=(60,110,50) if n.endswith('leaves') else (100,80,50) if n.endswith('log') else (125,125,120)
        lut[i]=c
    return lut[top]
def render(h,top,names,box,rot=0,s=2,vz=1.0,ymin=40,bg=(200,214,222)):
    x0,z0,x1,z1=box; H=np.array(h[z0:z1+1,x0:x1+1]).astype(float); C=colors(np.array(top[z0:z1+1,x0:x1+1]),names)
    H=np.rot90(H,rot); C=np.rot90(C,rot)
    nz_,nx_=H.shape
    gz,gx=np.gradient(H); shade=np.clip(0.85-0.10*gx-0.16*gz,0.45,1.25)
    W=int((nx_+nz_)*s)+4; Hh=int((nx_+nz_)*s/2+(H.max()-ymin)*s*vz)+8
    img=np.zeros((Hh,W,3)); img[:]=bg; zb=np.full((Hh,W),-1e9)
    off=(H.max()-ymin)*s*vz+4
    for z in range(nz_):
        for x in range(nx_):
            sx=int((x-z+nz_)*s); sy_top=int((x+z)*s/2+off-(H[z,x]-ymin)*s*vz); sy_bot=int((x+z)*s/2+off)
            depth=x+z
            col=C[z,x]*shade[z,x]
            side=C[z,x]*0.55
            for dx in range(s):
                cx=sx+dx
                seg=zb[sy_top:sy_bot+1,cx]; m=depth>seg
                if m.any():
                    rng_=np.arange(sy_top,sy_bot+1)[m]
                    img[rng_,cx]=side; img[rng_[rng_<sy_top+s],cx]=col; zb[rng_,cx]=depth
    return Image.fromarray(np.uint8(np.clip(img,0,255)))
