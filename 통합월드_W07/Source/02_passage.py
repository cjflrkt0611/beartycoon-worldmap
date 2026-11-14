from terrain_io import *
import importlib,math
M=importlib.import_module('02_mountains');C=importlib.import_module('02_canyon')
def run():
    paths={}
    for label,start,end,box in [('북측통로',(1799,3550),(1799,3404),(1680,3370,1940,3580)),('늪측통로',(1786,4040),(1800,4371),(1645,4000,1960,4371))]:
        line=M.route(start,end,box,set(),{});levels=[max(int(C.g[z,x]),int(C.f[z,x])) for x,z in line]
        for i in range(1,len(line)):levels[i]=min(levels[i],levels[i-1]+1)
        for i in range(len(levels)-2,-1,-1):levels[i]=min(levels[i],levels[i+1]+1)
        cells={}
        for (x,z),y in zip(line,levels):
            for dx in range(-4,5):
                for dz in range(-4,5):
                    d=dx*dx+dz*dz;p=x+dx,z+dz
                    if d<=14.5+.9*math.sin(z/31) and (p not in cells or d<cells[p][0]):cells[p]=(d,y)
        def edit(x,z,g,c):
            if (x,z) not in cells or 1751<=x<=1850 and 4372<=z<=4471:return
            dist,y=cells[x,z]
            if C.f[z,x]>=g and dist>3 and g<y-1:return
            y=min(y,g+1) if dist>1 else y
            c[min(g,y)+64:y+64]=getid('gravel' if g<67 else 'dirt')
            c[y+64]=getid('dirt_path');c[y+65:max(y+69,g+68)]=0
        xs,zs=zip(*cells);edit_area(label,(min(xs),min(zs),max(xs),max(zs)),edit)
        paths[label]=[[x,z,y] for (x,z),y in zip(line,levels)]
    (OUT/'Editing/02_협곡_연결경로.json').write_text(json.dumps(paths,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':run()
