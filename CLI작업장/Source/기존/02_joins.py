from terrain_io import *
import importlib,math
from collections import defaultdict
q=importlib.import_module('02_verify'); canyon=importlib.import_module('02_canyon'); G=canyon.g
def ramps():
    for label,h,sx,sz in [('서봉',246,1749,3775),('동봉',235,1838,3787)]:
        t=json.loads((OUT/f'Editing/02_{label}_최종경로.json').read_text())[1]
        at=next(i for i,(x,z,y) in enumerate(t) if max(abs(x-sx),abs(z-sz))<=4)
        pts=t[max(0,at-14):at];cells={}
        for i,(x,z,y) in enumerate(pts):
            yy=max(y,h-(len(pts)-i))
            for dz in range(-3,4):
                for dx in range(-3,4):
                    if dx*dx+dz*dz<=11 and max(abs(x+dx-sx),abs(z+dz-sz))>4:
                        p=x+dx,z+dz; d=dx*dx+dz*dz
                        if p not in cells or d<cells[p][0]:cells[p]=(d,yy)
        def edit(x,z,g,c):
            if (x,z) not in cells:return
            y=cells[x,z][1];c[min(g,y)+64:y+64]=getid('stone');c[y+64]=getid('dirt_path');c[y+65:y+69]=0
        edit_area(label+'정상접속',(sx-23,sz-23,sx+23,sz+23),edit)
def arena():
    def edit(x,z,g,c):
        dx=x-1785;dz=z-3800
        # The two bridgeheads fan into the walking shelf on the east bank.
        if 10<=abs(dz)<=17 and -2<=dx<=10:
            if dx>3 and abs(dz)<12:return
            c[128:130]=getid('gravel');c[130]=getid('dirt_path');c[131:]=0
        if 7<=abs(dz)<=11 and abs(dx)<=2:
            c[131]=getid('stone_bricks');c[132:]=0
    edit_area('제단교대',(1782,3782,1796,3818),edit)
def wind():
    for label in ['바람W','바람S']:
        t=json.loads((OUT/f'Editing/02_{label}_중심선.json').read_text()); patches={}
        for x,z,y in t:
            c=q.col(x,z); near=[h for h in range(y-2,y+3) if names[c[h+64]]=='dirt_path' and not c[h+65:h+67].any()]
            if near:continue
            yy=min(y,int(G[z,x]))
            for dz in range(-2,3):
                for dx in range(-2,3):
                    if G[z+dz,x+dx]>=yy-2:patches[x+dx,z+dz]=yy
        # Ease out to natural ground at both ends along the plateau radius.
        cx,cz=(4489,1941) if label=='바람W' else (5067,2214)
        for idx in [0,-1]:
            x,z,y=t[idx];angle=math.atan2(z-cz,x-cx);sgn=1 if idx==0 else -1
            for r in range(1,42):
                xx=x+round(sgn*r*math.cos(angle));zz=z+round(sgn*r*math.sin(angle));g=int(G[zz,xx])
                target=max(y-1,min(y+1,g));y=target
                for dz in range(-3,4):
                    for dx in range(-3,4):
                        if dx*dx+dz*dz<=12 and G[zz+dz,xx+dx]>=y-1:patches[xx+dx,zz+dz]=y
                if r>=7 and y==g and max(G[zz-1:zz+2,xx-1:xx+2].ravel())<=g+1:break
        def edit(x,z,g,c):
            if (x,z) not in patches:return
            y=patches[x,z];c[min(g,y)+64:y+64]=getid('stone');c[y+64]=getid('dirt_path')
            c[y+65:(y+69 if g>y+12 else max(g+66,y+69))]=0
        xs,zs=zip(*patches);edit_area(label+'접속',(min(xs),min(zs),max(xs),max(zs)),edit)
if __name__=='__main__':
    ramps();arena();wind()
