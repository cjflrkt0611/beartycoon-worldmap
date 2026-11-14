"""Check saved geometry at the design coordinates, including open-water approach cross sections."""
from terrain_io import *
import importlib,math
from collections import deque
H=importlib.import_module('02_fluid');q=importlib.import_module('02_verify');S=importlib.import_module('02_islands')
def waterpath(u,v,mask):
    seen={u};dq=deque([u])
    while dq:
        x,z=dq.popleft()
        if (x,z)==v:return True
        for p in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if 0<=p[0]<mask.shape[1] and 0<=p[1]<mask.shape[0] and mask[p[1],p[0]] and p not in seen:seen.add(p);dq.append(p)
    return False
def run():
    out={}
    bed=H.slab(WORLD,(1751,4372,1850,4471),81,85);out['academy']=dict(area=int(((bed[0]==getid('grass_block'))&(bed[1:]==0).all(axis=0)).sum()),bbox_inclusive=[1751,4372,1850,4471],ground_y=81)
    for label,x,z,y in [('west',1749,3775,246),('east',1838,3787,235)]:
        a=H.slab(WORLD,(x-4,z-4,x+4,z+4),y,y+2);out[label+'_summit']=int(((a[0]==getid('grass_block'))&(a[1:]==0).all(axis=0)).sum())
    box=(1768,3783,1802,3817);a=H.slab(WORLD,box,66,68);w=H.wet[a[0]];flags=[]
    for sign in [-1,1]:
        mask=w.copy();xx=np.indices(mask.shape)[1];mask[:, :]=mask&((xx<=17) if sign<0 else (xx>=17))
        flags.append(waterpath((17,8),(17,26),mask))
    out['arena']=dict(both_halves_connected=flags,dry_floor_y=67,water_y=66,wet_floor_tiles=int(H.wet[a[1]][np.hypot(*np.mgrid[-17:18,-17:18].astype(float))<=7.52].sum()))
    out['boat']=[]
    for r in json.loads((OUT/'QA/02_항로.json').read_text()):
        x,z=r['start'];u,v=r['end'];dist=math.hypot(u-x,v-z);bad=0;depth=999
        for t in np.linspace(0,1,math.ceil(dist*2)+1):
            for off in np.arange(-2.5,2.6,.5):
                px=round(x+t*(u-x)-off*(v-z)/dist);pz=round(z+t*(v-z)+off*(u-x)/dist)
                c=q.col(px,pz);d=0
                for y in range(62,0,-1):
                    if names[c[y+64]]!='water':break
                    d+=1
                depth=min(depth,d)
                bad+=int(d<6 or c[127:132].any())
        out['boat'].append(dict(**r,width=5,clearance=5,readback_min_water_depth=depth,failed_samples=bad))
    out['spring_outlet_checks']={}
    fs=json.loads((OUT/'Editing/02_온천_낙차.json').read_text(encoding='utf8'))
    for label,box in H.zones.items():
        v=H.slab(WORLD,box,53,86);under,side,contact=H.faults(v)
        outside=side.copy()
        for f in fs.get(label,[]):
            x,z=f['from_xz'];u,w=f['to_xz']
            outside[:,min(z,w)-box[1]-5:max(z,w)-box[1]+5,min(x,u)-box[0]-5:max(x,u)-box[0]+5]=False
        out['spring_outlet_checks'][label]=[int(under.sum()),int(outside.sum()),int(contact.sum()),int(side.sum())]
    out['wind']=dict((label,importlib.import_module('02_gallery').wind(label,x,z)[0]) for label,x,z in [('W',4489,1941),('S',5067,2214)] if False)
    for label,x,z in [('바람W',4489,1941),('바람S',5067,2214)]:out['wind'][label]=importlib.import_module('02_gallery').wind(label,x,z)[0]
    print(out,flush=True);(OUT/'QA/02_위치별검수.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':run()
