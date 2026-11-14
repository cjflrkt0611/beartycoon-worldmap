from terrain_io import *
import importlib,math
q=importlib.import_module('02_verify')
def run():
    x,z=1844,3865;u,w=1842,3791;eyes=137.55;peak=236.1
    path=json.loads((OUT/'Editing/02_동봉_최종경로.json').read_text(encoding='utf8'))[1]
    keep={(a+dx,b+dz) for a,b,y in path for dx in range(-3,4) for dz in range(-3,4)}
    def open_view(a,b,g,c):
        if (a,b) in keep or b<=3791:return
        t=(b-z)/(w-z);axis=x+(u-x)*t
        width=8.2+1.5*math.sin(b/8);dist=abs(a-axis)
        if dist>width:return
        limit=math.floor(eyes+(peak-eyes)*t)-2
        excess=max(0,g-limit);weight=max(0,min(1,(width-dist)/(width-1.7)))
        cut=round(excess*weight*weight*(3-2*weight))
        if cut==0:return
        y=g-cut;c[y+65:]=0;c[y+64]=getid('grass_block' if dist>4.8 or excess<5 else 'andesite')
    edit_area('동봉조망',(1831,3792,1855,3844),open_view)
    verify()
def verify():
    x,z=1844,3865;u,w=1842,3791;eyes=137.55;peak=236.1
    q.vox.cache_clear();q.reg.cache_clear()
    hits=[]
    for t in np.arange(.002,1,.002):
        a=math.floor(x+.5+(u-x)*t);b=math.floor(z+.5+(w-z)*t);y=math.floor(eyes+(peak-eyes)*t)
        if (a,b,y)!=(u,w,235) and q.col(a,b)[y+64]:hits.append((a,b,y))
    print('sight blockers',set(hits))
    assert not hits
    (OUT/'QA/02_동봉_시야.json').write_text(json.dumps(dict(eye=[1844.5,eyes,3865.5],target=[1842.5,peak,3791.5],samples=499,blocked=len(hits))),encoding='utf8')
if __name__=='__main__':run()

