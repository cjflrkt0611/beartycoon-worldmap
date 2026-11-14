from terrain_io import *
import importlib
q=importlib.import_module('02_verify')
def run():
    report=json.loads((OUT/'QA/02_보행.json').read_text(encoding='utf8'))
    points=[(int(float(x)),int(float(z)),int(float(y))-1) for x,z,y in (l.split(',') for l in (OUT/'QA/02_충돌좌표.csv').read_text().splitlines())]
    start=0;direction={(1,0):'east',(-1,0):'west',(0,1):'south',(0,-1):'north'}
    stairs={s['Properties'][1]['facing'][1]:i for i,s in enumerate(states) if names[i]=='stone_brick_stairs'}
    for name,data in report.items():
        line=points[start:start+data['length']];start+=len(line);cells={}
        for p,t in zip(line,line[1:]):
            if t[2]==p[2]:continue
            l,h=sorted([p,t],key=lambda a:a[2]);dx,dz=h[0]-l[0],h[1]-l[1]
            for offset in [-1,0,1]:
                x,z=h[0]+dz*offset,h[1]-dx*offset;y=h[2]
                top=names[q.col(x,z)[y+64]]
                if top not in ('grass_block','dirt_path','andesite','stone','gravel','dirt'):continue
                if max(abs(x-1749),abs(z-3775))<=4 or max(abs(x-1838),abs(z-3787))<=4:
                    # The platform remains nine blocks wide. Half step on its approach.
                    xx,zz=x-dx,z-dz
                    if max(abs(xx-1749),abs(zz-3775))>4 and max(abs(xx-1838),abs(zz-3787))>4:cells[xx,zz,y]=getid('stone_brick_slab')
                elif not (1751<=x<=1850 and 4372<=z<=4471):
                    cells[x,z,y]=stairs[direction[dx,dz]]
        if not cells:continue
        per={}
        for (x,z,y),k in cells.items():per.setdefault((x,z),[]).append((y,k))
        def shape(x,z,g,c):
            for y,k in per.get((x,z),[]):c[y+64]=k
        xs,zs=zip(*per);edit_area(name+'단차',(min(xs),min(zs),max(xs),max(zs)),shape)
if __name__=='__main__':run()
