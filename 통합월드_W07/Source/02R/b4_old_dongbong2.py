"""Restore rock where ChatGPT's 동봉2 trail used to run (now a dead end at the basin cliff)."""
import sys,json,math; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from basin_geo import protected
E='/mnt/user-data/uploads/베어타이쿤 월드맵/통합월드_W07/Editing/'
T=json.load(open(E+'02_동봉_최종경로.json'))
old=T[1]; keep=[p for k in (0,2) for p in T[k]]+json.load(open('/home/claude/r2/log/동봉2_전체경로.json'))
def near(pts,x,z,r):
    return any((x-a)**2+(z-b)**2<=r*r for a,b,*_ in pts)
cells=set()
for x,z,y in old:
    for dz in range(-5,6):
        for dx in range(-5,6):
            if dx*dx+dz*dz<=4.6**2: cells.add((x+dx,z+dz))
keepc=set()
for x,z,*_ in keep:
    for dz in range(-6,7):
        for dx in range(-6,7):
            if dx*dx+dz*dz<=5.5**2: keepc.add((x+dx,z+dz))
cells-=keepc
def edit(x,z,g,col):
    if (x,z) not in cells or protected(x,z,pad=1): return
    col[:]=w05col(x,z)
xs=[c[0] for c in cells]; zs=[c[1] for c in cells]
edit_area('동봉2_옛길복원',(min(xs),min(zs),max(xs),max(zs)),edit)
