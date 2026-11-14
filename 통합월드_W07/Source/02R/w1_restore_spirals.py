"""② Remove ChatGPT spiral shelves on W/S plateaus: restore W05 rock where they differ."""
import sys,json,math; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from scipy import ndimage
E='/mnt/user-data/uploads/베어타이쿤 월드맵/통합월드_W07/Editing/'
BR=[(4633,1636,4639,1868),(5275,1956,5281,2080),(5052,2021,5058,2113),(4772,1573,4778,1666),(5351,1651,5357,1713),(5207,2173,5237,2179)]
STRIP=set(i for i,n in enumerate(names) if n in ('stone_brick_stairs','spruce_fence','spruce_planks','spruce_slab','stone_brick_slab'))
AND=gid('andesite')
for nm,b,R in [('W',(4250,1720,4750,2160),14),('S',(4850,2080,5260,2360),12)]:
    M=np.load(f'/home/claude/r2/log/diff05_{nm}.npy')
    t=json.load(open(E+f'02_바람{nm}_중심선.json'))
    line=np.zeros(M.shape,bool)
    for x,z,y in t: line[z-b[1],x-b[0]]=True
    for x,z,y in (t[0],t[-1]):
        zz,xx=np.ogrid[:M.shape[0],:M.shape[1]]
        line|=(xx-(x-b[0]))**2+(zz-(z-b[1]))**2<=45**2
    dist=ndimage.distance_transform_edt(~line)
    cells=M&(dist<=R)
    print(nm,'restore cells',int(cells.sum()),'of diff',int(M.sum()))
    def edit(x,z,g,col,cells=cells,b=b):
        if not cells[z-b[1],x-b[0]]: return
        if any(x0<=x<=x1 and z0<=z<=z1 for x0,z0,x1,z1 in BR): return
        c=w05col(x,z)
        for i in np.flatnonzero(np.isin(c,list(STRIP))): c[i]=AND if c[i-1]!=0 else 0
        col[:]=c
    edit_area(f'바람{nm}_나선철거',b,edit)
    np.save(f'/home/claude/r2/log/restore_{nm}.npy',cells)
