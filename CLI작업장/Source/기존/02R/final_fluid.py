import sys,json,pathlib; sys.path.insert(0,'/home/claude/r2/scripts')
import boxvol, numpy as np
from rio import names
D=json.load(open('/home/claude/r2/log/final_diff.json'))
O=pathlib.Path('/home/claude/r2/orig')
# group changed chunks into boxes per area
areas={'보스분지':(1680,3730,1880,3990),'연결고원·W다리':(4100,1250,4340,1890),'W고원(나선철거)':(4250,1720,4760,2170),'S고원(나선철거·지그재그)':(4840,2080,5270,2400),'포니섬':(4280,4440,4870,4945)}
res={}
for nm,b in areas.items():
    out={}
    for tag,w in [('after',None),('before',O)]:
        V=boxvol.load(b,40,240,w) if w else boxvol.load(b,40,240)
        n=np.array(names); water=np.isin(n,['water'])[V]; lava=np.isin(n,['lava'])[V]; air=np.isin(n,['air','cave_air'])[V]
        leaks=0
        for ax,sh in [(2,1),(2,-1),(1,1),(1,-1),(0,1)]:
            S=np.roll(air,sh,axis=ax); bad=water&S
            bad[:,0,:]=bad[:,-1,:]=False; bad[:,:,0]=bad[:,:,-1]=False; bad[0]=bad[-1]=False
            leaks+=int(bad.sum())
        # water-lava proximity (horizontal 16, same column band)
        near=0
        if lava.any():
            from scipy import ndimage
            L=ndimage.binary_dilation(lava.any(axis=0),iterations=16); near=int((water.any(axis=0)&L).sum())
        out[tag]=dict(water=int(water.sum()),lava=int(lava.sum()),leaks=leaks,water_lava_cols=near)
    res[nm]=out; print(nm,out,flush=True)
json.dump(res,open('/home/claude/r2/log/final_fluid.json','w'),ensure_ascii=False)
