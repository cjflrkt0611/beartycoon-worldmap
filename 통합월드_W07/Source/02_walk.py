from terrain_io import *
import importlib,math
from collections import deque
q=importlib.import_module('02_verify')
C=importlib.import_module('02_canyon')
walk_names={'grass_block','stone','andesite','gravel','dirt','sandstone','dirt_path','stone_bricks','mossy_stone_bricks','smooth_stone','chiseled_stone_bricks','terracotta','mud','stone_brick_stairs','stone_brick_slab'}
walk=np.array([n in walk_names for n in names])
def find(track,pad):
    cells={}
    for x,z,y in track:
        for dz in range(-pad,pad+1):
            for dx in range(-pad,pad+1):
                p=x+dx,z+dz
                if p not in cells:cells[p]=[y-5,y+5]
                else:cells[p]=[min(cells[p][0],y-5),max(cells[p][1],y+5)]
    nodes={}
    for (x,z),(a,b) in cells.items():
        v=q.col(x,z);a+=64;b+=65
        good=walk[v[a:b]]&(v[a+1:b+1]==0)&(v[a+2:b+2]==0)
        for i in np.flatnonzero(good):nodes[(x,z,a+int(i)-64)]=None
    def endpoint(p):
        x,z,y=p
        choices=[n for n in nodes if abs(n[0]-x)<=2 and abs(n[1]-z)<=2 and abs(n[2]-y)<=2]
        return min(choices,key=lambda n:sum(abs(n[i]-p[i]) for i in range(3)),default=None)
    start=endpoint(track[0]);end=endpoint(track[-1]);queue=deque([start]) if start else deque();seen={start:start}
    while queue:
        x,z,y=queue.popleft()
        if (x,z,y)==end:break
        for dx,dz in [(1,0),(-1,0),(0,1),(0,-1)]:
            for dy in [0,1,-1]:
                p=(x+dx,z+dz,y+dy)
                if p in nodes and p not in seen:seen[p]=(x,z,y);queue.append(p)
    if not end or end not in seen:
        last=max((i for i,(x,z,y) in enumerate(track) if any((x,z,y+d) in seen for d in range(-3,4))),default=0)
        return [],[start,end,last,track[last]]
    path=[end]
    while path[-1]!=start:path.append(seen[path[-1]])
    return path[::-1],[start,end]
def run():
    result={};samples=[]
    def check(name,t,pad=5):
        path,diag=find(t,pad);result[name]=dict(connected=bool(path),length=len(path),endpoints=diag)
        samples.extend((x+.5,z+.5,y+1) for x,z,y in path)
        print(name,result[name],flush=True)
    for label in ['서봉','동봉']:
        for i,t in enumerate(json.loads((OUT/f'Editing/02_{label}_최종경로.json').read_text())):check(label+str(i+1),t)
    for label in ['바람W','바람S']:check(label,json.loads((OUT/f'Editing/02_{label}_중심선.json').read_text()))
    t=[]
    for z in range(3550,4041):
        c=C.axis[z-3550];d=math.exp(-((z-3800)/18)**2);c=c*(1-d)+1785*d
        x=round(c+6.7+5*d+math.sin(z*.077)*.45)
        y=max(66,int(round(np.median(C.g[z,round(c)-2:round(c)+3]))))
        t.append([x,z,66 if 3697<=z<=3980 else y])
    check('협곡',t,6)
    for name,line in json.loads((OUT/'Editing/02_협곡_연결경로.json').read_text(encoding='utf8')).items():check(name,line)
    check('학원교량',[[x,4430,81] for x in range(1848,1948)],3)
    (OUT/'QA/02_보행.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    (OUT/'QA/02_충돌좌표.csv').write_text(''.join(f'{x},{z},{y}\n' for x,z,y in samples),encoding='utf8')
if __name__=='__main__':run()


