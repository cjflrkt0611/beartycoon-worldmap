from terrain_io import *
import importlib,csv
from collections import Counter
from functools import lru_cache
H=importlib.import_module('02_fluid')
@lru_cache(180)
def near(world,cx,cz):
    return H.volume(world,cx,cz)
def audits():
    totals=Counter();samples={}
    pairs=set()
    for p in (OUT/'QA').glob('02_*_청크.json'):
        pairs.update((x,z) for x,z,_ in json.loads(p.read_text(encoding='utf8'))['chunks'])
    wet=np.array([n in ('water','lava') for n in names]);wat=H.wet;lava=H.lava
    for cx,cz in sorted(pairs,key=lambda t:(t[1]//32,t[0]//32,t[1],t[0])):
        vals=[]
        for world in (OLD,WORLD):
            v=near(world,cx,cz);w=wet[v];wa=wat[v];lv=lava[v]
            fl=w[1:]&(v[:-1]==0)
            contacts=0
            for a,b in [(v[:-1],v[1:]),(v[:,:,:-1],v[:,:,1:]),(v[:,:-1],v[:,1:]),(v[:,:,-1],near(world,cx+1,cz)[:,:,0]),(v[:,-1],near(world,cx,cz+1)[:,0])]:
                contacts+=int(((wat[a]&lava[b])|(lava[a]&wat[b])).sum())
            vals.append((int(fl.sum()),contacts))
            if world==WORLD and (fl.any() or contacts):
                samples[f'{cx},{cz}']=[int(fl.sum()),contacts]
        for col,k in enumerate(['air_below','water_lava_faces']):
            totals['W05_'+k]+=vals[0][col];totals['W07_'+k]+=vals[1][col]
    result=dict(sample_chunks=len(pairs),counts=totals,flagged=samples)
    print(len(pairs),totals,len(samples));(OUT/'QA/02_변경범위_유체전수.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':audits()
