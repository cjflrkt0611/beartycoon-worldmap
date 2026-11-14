"""① Boss arena basin ~100x100: irregular round floor Y67, moat Y66, rune floor, wall cut, talus, altar, relief, pillars, bridges."""
import sys; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from basin_geo import *
from runes import tile
B={n:gid(n) for n in ['stone','gravel','water','andesite','cobblestone','mossy_cobblestone','stone_bricks','mossy_stone_bricks',
   'cracked_stone_bricks','chiseled_stone_bricks','smooth_stone','dirt_path','tuff']}
AIR_LIKE=set(i for i,n in enumerate(names) if n in ('air','cave_air'))
NBR=(1797,3801,1795,1799,'N'),(1788,3903,1786,1790,'S')   # (x centre, z ref, x0, x1)
def bridge_cell(x,z,r,t):
    for xc,zr,x0,x1,k in NBR:
        if x0<=x<=x1 and ((k=='N' and z<CZ) or (k=='S' and z>CZ)): return k
    return None
GAPX=None
def talus_block(x,z):
    n=nz2(x,z)
    return B['mossy_cobblestone'] if n>1.0 else B['cobblestone'] if n>0.2 else B['gravel'] if n<-0.9 else B['andesite']
def masonry(x,y,z):
    if y in (71,72): return B['chiseled_stone_bricks'] if (x+z+y)%3==0 else B['mossy_stone_bricks']
    n=nz(x*1.3+y,z*1.1-y)
    return B['mossy_stone_bricks'] if n>0.6 else B['cracked_stone_bricks'] if n<-0.8 else B['stone_bricks']
ALTAR=None
def altar_box():
    rw=r_wall(math.pi); x1=round(CX-rw)+1+2; x0=x1-2   # three deep, against the wall
    return x0,CZ-3,x1,CZ+3
AX0,AZ0,AX1,AZ1=altar_box()
PILLARS=[(36,3),(108,2),(131,4),(216,2),(250,3),(318,1)]   # broken low pillars OUTSIDE the arena circle, on the talus
PCELLS={}
for deg,hgt in PILLARS:
    t=math.radians(deg); rr=r_wall(t)+2.6
    px,pz=round(CX+rr*math.cos(t)),round(CZ+rr*math.sin(t))
    for dx in (0,1):
        for dz in (0,1):
            PCELLS[(px+dx,pz+dz)]=max(1,hgt-(dx+dz==2))
def edit(x,z,gr,col):
    if protected(x,z,pad=1): return
    r,t=polar(x,z); rw=r_wall(t); w=moat_w(t); rf=rw-w
    top=gr
    if r<rf or (w==0 and r<rw):                       # dry arena floor
        col[50+64:FLOOR+64]=B['stone']
        col[FLOOR+64]=B[tile(x-CX,z-CZ,nz(x,z))]
        col[FLOOR+65:]=0
        if AX0<=x<=AX1 and AZ0<=z<=AZ1:              # low altar against the west wall
            col[68+64]=B['stone_bricks'] if x<AX1 or abs(z-CZ)==3 else B['mossy_stone_bricks']
            if abs(z-CZ)<=1 and x<AX1: col[69+64]=B['chiseled_stone_bricks']
            elif abs(z-CZ)<=2 and x==AX0: col[69+64]=B['smooth_stone']
        return
    if r<rw:                                          # moat
        bk=bridge_cell(x,z,r,t)
        col[50+64:64+64]=B['stone']; col[64+64]=B['gravel']; col[65+64:WATER+65]=B['water']; col[WATER+65:]=0
        if bk: col[FLOOR+64]=B['stone_bricks'] if nz(x,z)<0.7 else B['mossy_stone_bricks']
        return
    # outside the floor: cut the wall back, talus at the foot, masonry facing in the west gap
    d=r-rw; a=angdiff(t,GAP)
    hb=7+2.4*math.sin(9*t)+1.4*math.sin(23*t+1)
    if a<GAPW and d<2.0:
        hmax=FLOOR+hb
        cut=min(top,int(hmax))
        if top>=FLOOR+1:
            col[cut+65:]=0
            for y in range(FLOOR+1,cut+1): col[y+64]=masonry(x,y,z)
            col[50+64:FLOOR+65]=B['stone']
        return
    hg=FLOOR+hb+9*max(0,d-2)+2*nz2(x,z)
    if tight(t):
        tw,th=1.5,1.5; k=10+1.2*math.sin(5*t)
        hn=FLOOR+th*min(d,tw)/tw+k*max(0,d-tw)+1.5*nz2(x,z)
    else:
        tw=4+1.5*math.sin(7*t+1); th=5+2*math.sin(5*t)+0.8*nz2(x,z); k=7.5+1.5*math.sin(3*t)+0.8*nz2(x*.7,z*.7)
        hn=FLOOR+th*min(d,tw)/tw+k*max(0,d-tw)+1.2*nz2(x,z)
    wg=min(1,max(0,(GAPW+math.radians(9)-a)/math.radians(12)))
    wg=wg*wg*(3-2*wg)
    hmax=hg*wg+hn*(1-wg)
    hmax=max(FLOOR,int(math.floor(hmax)))
    ph=PCELLS.get((x,z))
    if ph and 'water' not in (names[col[66+64]],names[col[65+64]]):
        base=min(top,hmax)
        col[base+65:]=0
        for k in range(ph): col[base+65+k]=B['mossy_stone_bricks'] if (x+z+k)%2 else B['cracked_stone_bricks']
        if ph>=3: col[base+64+ph]=B['chiseled_stone_bricks']
        return
    if top<=hmax:
        if d<1.5 and top<FLOOR:                       # keep water in: bank at floor height beside the moat
            if bridge_cell(x,z,r,t)=='N' or bridge_cell(x,z,r,t)=='S':
                return
            if names[col[top+65]]=='water' or names[col[66+64]]=='water': return   # channel mouth continues
            col[top+64:FLOOR+64]=B['stone']; col[FLOOR+64]=talus_block(x,z); col[FLOOR+65:]=0
        return
    col[hmax+65:]=0
    if hmax<FLOOR+12 and (d<8):
        col[hmax+64]=talus_block(x,z)
        if hmax-1>=FLOOR: col[hmax+63]=B['andesite'] if names[col[hmax+63]] in ('air','cave_air','water') else col[hmax+63]
    # never leave a column hollow under its new top (caves cut open stay below)
if __name__=='__main__':
    print('altar',AX0,AZ0,AX1,AZ1,'pillars',sorted(set((x//1,z//1) for x,z in PCELLS))[:3])
    box=(1665,3735,1872,3972)
    a,b=edit_area('보스_분지',box,edit)
    np.savez('/home/claude/r2/log/보스_분지.npz',a=a,b=b,box=box)
