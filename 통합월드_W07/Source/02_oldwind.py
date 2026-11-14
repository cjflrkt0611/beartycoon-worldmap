from terrain_io import *
from collections import defaultdict
from math import hypot,sin
D=ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter'
def run():
    b1=np.load(D/'b1_terrain_data.npz');h=b1['height'];top=b1['topid']
    keep=set()
    for x,z,y in json.loads((OUT/'Editing/02_바람S_중심선.json').read_text()):
        for dx in range(-14,15):
            for dz in range(-14,15):keep.add((x+dx,z+dz))
    for letter in 'AB':
        line=np.load(D/f'entrance_{letter}.npy')
        cells=set()
        for u,v,y in line[::5]:
            for dz in range(-9,10):
                for dx in range(-9,10):
                    if dx*dx+dz*dz<82:cells.add((round(u)+4104+dx,round(v)+1054+dz))
        def close(x,z,g,c):
            if (x,z) not in cells or (x,z) in keep:return
            u,v=x-4104,z-1054
            if any(x0<=x<=x1 and z0<=z<=z1 for x0,z0,x1,z1 in [(5275,1956,5281,2080),(5052,2021,5058,2113),(5207,2173,5237,2179)]):return
            y=int(h[v,u])
            if top[v,u] not in (5,6):
                for iy in np.where(np.isin(c,[j for j,n in enumerate(names) if n in ('stone_brick_stairs','stone_bricks','dirt_path')]))[0]:c[iy]=getid('andesite')
                return
            if y<g-4:return
            c[min(g,y)+64:y+64]=getid('stone')
            for k in range(max(70,g-150),y):
                if c[k+64]==0:c[k+64]=getid('stone')
            c[y+62:y+64]=getid('dirt');c[y+64]=getid('grass_block')
            for k in range(y+65,min(y+70,len(c))):
                if names[c[k]] in ('stone_brick_stairs','spruce_fence','stone_bricks','dirt_path'):c[k]=0
        xs,zs=zip(*cells);box=min(xs),min(zs),max(xs),max(zs);a,b=edit_area('옛진입'+letter,box,close);plot('옛진입'+letter,a,b,box,int(np.median(zs)))
if __name__=='__main__':run()
