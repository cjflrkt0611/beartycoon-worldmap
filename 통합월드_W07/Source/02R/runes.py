"""Elder Futhark ring + central geometric motif for the boss arena floor (Y67, flat)."""
import numpy as np, math
# glyph coords: u in [0,4] (left->right as read from outside), v in [0,8] (0 = outer edge / top)
F=[('ᚠ','fehu',[[(1,0),(1,8)],[(1,3),(4,0)],[(1,5.6),(4,2.6)]]),
('ᚢ','uruz',[[(0.6,8),(0.6,0),(3.4,2.8),(3.4,8)]]),
('ᚦ','thurisaz',[[(0.6,0),(0.6,8)],[(0.6,1.8),(3.4,4),(0.6,6.2)]]),
('ᚨ','ansuz',[[(1,0),(1,8)],[(1,0),(4,2.6)],[(1,2.8),(4,5.4)]]),
('ᚱ','raido',[[(0.6,0),(0.6,8)],[(0.6,0),(3.4,2),(0.6,4),(3.4,8)]]),
('ᚲ','kaunan',[[(3.4,0),(0.6,4),(3.4,8)]]),
('ᚷ','gebo',[[(0,0),(4,8)],[(4,0),(0,8)]]),
('ᚹ','wunjo',[[(0.6,0),(0.6,8)],[(0.6,0),(3.4,2),(0.6,4)]]),
('ᚺ','hagalaz',[[(0.6,0),(0.6,8)],[(3.4,0),(3.4,8)],[(0.6,2.6),(3.4,5.4)]]),
('ᚾ','naudiz',[[(2,0),(2,8)],[(0.4,2.6),(3.6,5.4)]]),
('ᛁ','isaz',[[(2,0),(2,8)]]),
('ᛃ','jera',[[(1.8,0.6),(0.2,3),(1.8,5.4)],[(2.2,2.6),(3.8,5),(2.2,7.4)]]),
('ᛇ','eihwaz',[[(2,0),(2,8)],[(2,0),(3.8,1.8)],[(2,8),(0.2,6.2)]]),
('ᛈ','perth',[[(0.6,0),(0.6,8)],[(0.6,0),(3.4,2.2),(3.4,3.2)],[(0.6,8),(3.4,5.8),(3.4,4.8)]]),
('ᛉ','algiz',[[(2,0),(2,8)],[(2,3.4),(0.2,0.4)],[(2,3.4),(3.8,0.4)]]),
('ᛊ','sowilo',[[(3.4,0),(0.6,3),(3.4,5),(0.6,8)]]),
('ᛏ','tiwaz',[[(2,0),(2,8)],[(2,0),(0.2,2.6)],[(2,0),(3.8,2.6)]]),
('ᛒ','berkanan',[[(0.6,0),(0.6,8)],[(0.6,0),(3.4,2),(0.6,4),(3.4,6),(0.6,8)]]),
('ᛖ','ehwaz',[[(0.6,8),(0.6,0),(2,2.6),(3.4,0),(3.4,8)]]),
('ᛗ','mannaz',[[(0.6,0),(0.6,8)],[(3.4,0),(3.4,8)],[(0.6,0),(3.4,4)],[(3.4,0),(0.6,4)]]),
('ᛚ','laguz',[[(0.6,0),(0.6,8)],[(0.6,0),(3.4,2.6)]]),
('ᛜ','ingwaz',[[(2,0.8),(3.8,4),(2,7.2),(0.2,4),(2,0.8)]]),
('ᛞ','dagaz',[[(0.4,0),(0.4,8)],[(3.6,0),(3.6,8)],[(0.4,0),(3.6,8)],[(3.6,0),(0.4,8)]]),
('ᛟ','othala',[[(0.2,8),(3.6,3.2),(2,0.6),(0.4,3.2),(3.8,8)]])]
R_IN,R_OUT=29.0,42.0          # rune band between border rings
G_IN,G_OUT=R_IN+1.4,R_OUT-1.4  # glyph radial extent (v=0 at G_OUT)
GLYPH_W=6.2                    # tangential width in blocks at mid radius
STROKE=1.05                    # half-width -> ~2.3 block strokes
PHASE=math.radians(-90)        # first rune (fehu) due north, reading clockwise
def _segd(px,py,a,b):
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-ax-t*dx,py-ay-t*dy)
def rune_hit(dx,dz):
    r=math.hypot(dx,dz)
    if not (G_IN-1.5<=r<=G_OUT+1.5): return None
    a=(math.atan2(dz,dx)-PHASE)%(2*math.pi); slot=2*math.pi/24
    i=int((a+slot/2)//slot)%24; da=a-i*slot
    if da>math.pi: da-=2*math.pi
    rm=(G_IN+G_OUT)/2
    s=da*rm                         # tangential blocks, clockwise positive
    u=s/GLYPH_W*4+2                 # 0..4 left->right seen from outside facing in
    v=(G_OUT-r)/(G_OUT-G_IN)*8
    # metric distance in blocks
    sx=GLYPH_W/4; sy=(G_OUT-G_IN)/8
    best=9
    for line in F[i][2]:
        for a_,b_ in zip(line,line[1:]):
            best=min(best,_segd(u*sx,v*sy,(a_[0]*sx,a_[1]*sy),(b_[0]*sx,b_[1]*sy)))
    return i if best<=STROKE else None
def _star(dx,dz):
    # two interlaced squares (8-point star), vertices at r=24
    best=9
    for rot in (0,math.pi/4):
        pts=[(21.5*math.cos(rot+k*math.pi/2),21.5*math.sin(rot+k*math.pi/2)) for k in range(5)]
        for a_,b_ in zip(pts,pts[1:]): best=min(best,_segd(dx,dz,a_,b_))
    return best
def tile(dx,dz,noise=0.0):
    """block name for a dry floor cell at offset (dx,dz) from arena centre."""
    r=math.hypot(dx,dz)
    if R_IN-1.2<=r<=R_IN+0.4 or R_OUT-0.4<=r<=R_OUT+1.2: return 'chiseled_stone_bricks'
    if R_IN<r<R_OUT:
        return 'smooth_stone' if rune_hit(dx,dz) is not None else ('mossy_stone_bricks' if noise>1.25 else 'stone_bricks')
    if 25.4<=r<=27.4: return 'chiseled_stone_bricks'
    if r<25.4:
        if _star(dx,dz)<=1.3: return 'smooth_stone'
        if 9.6<=r<=11.4: return 'chiseled_stone_bricks'
        if r<=4.2: return 'smooth_stone'
        if r<9.6 and (abs(dx)<=1.2 or abs(dz)<=1.2): return 'smooth_stone'   # axis cross toward bridges
        return 'cracked_stone_bricks' if noise>0.7 else 'stone_bricks'
    # outer apron
    if noise>0.45: return 'mossy_stone_bricks'
    if noise<-0.6: return 'cracked_stone_bricks'
    return 'stone_bricks'
