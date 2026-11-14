from terrain_io import *
import importlib, math
q=importlib.import_module('02_verify');G=importlib.import_module('02_canyon').g
def build(t,summit=False):
    cells=[];index={}
    def add(x,z,y):
        p=(x,z)
        if p in index:
            at=index[p]
            for xx,zz,_ in cells[at+1:]:index.pop((xx,zz))
            del cells[at+1:]
            return
        index[p]=len(cells);cells.append([x,z,y])
    for x,z,y in t:
        if cells:
            u,w,h=cells[-1];n=abs(x-u)+abs(z-w)
            for step in range(1,n):
                a=round((x-u)*step/n); b=(step-abs(a))*(1 if z>=w else -1)
                add(u+a,w+b,round(h+(y-h)*step/n))
        add(x,z,y)
    for p in cells:
        x,z,y=p;p[2]=min(y,int(G[z,x]))
    for i in range(1,len(cells)):cells[i][2]=min(cells[i][2],cells[i-1][2]+1)
    for i in range(len(cells)-2,-1,-1):cells[i][2]=min(cells[i][2],cells[i+1][2]+1)
    if summit:
        sx,sz,sy=cells[-1];at=next(i for i,(x,z,y) in enumerate(cells) if max(abs(x-sx),abs(z-sz))<=4)
        for i in range(at,len(cells)):cells[i][2]=sy
        for i in range(at-1,-1,-1):cells[i][2]=max(cells[i][2],cells[i+1][2]-1)
    return cells
def run():
    for label in ['바람W','서봉']:
        p=OUT/f'Editing/02_{label}_중심선.json' if label=='바람W' else OUT/'Editing/02_서봉_최종경로.json'
        data=json.loads(p.read_text());t=data if label=='바람W' else data[1]
        line=build(t,label=='서봉');floor={}
        for x,z,y in line:
            for dx in range(-3,4):
                for dz in range(-3,4):
                    d=dx*dx+dz*dz;pos=x+dx,z+dz
                    if d<=10 and (pos not in floor or d<floor[pos][0]):floor[pos]=(d,y)
        def fix(x,z,g,c):
            if (x,z) not in floor:return
            dist,y=floor[x,z];sx,sz,sy=line[-1]
            if label=='서봉' and max(abs(x-sx),abs(z-sz))<=4:return
            if dist and int(G[z,x])<y-2:return
            # Preserve existing masonry bridge spans where they cross the lower shelf.
            for h in range(y,min(319,y+5)+1):
                if names[c[h+64]] in ('spruce_planks','spruce_fence','spruce_log','spruce_slab'):return
            if label=='서봉' and math.hypot(x-1707,z-3718)<11:
                c[y+64]=getid('dirt_path');c[y+65:y+69]=0;return
            c[y+63]=getid('stone');c[y+64]=getid('dirt_path');c[y+65:y+69]=0
        xs,zs=zip(*floor);edit_area(label+'노면',(min(xs),min(zs),max(xs),max(zs)),fix)
        if label=='바람W':data=line
        else:data[1]=line
        p.write_text(json.dumps(data),encoding='utf8')
if __name__=='__main__':run()
