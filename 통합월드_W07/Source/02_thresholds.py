"""Finalize threshold heights and six short axis-aligned boarding points."""
from terrain_io import *
import importlib,math
q=importlib.import_module('02_verify')
def bridge(x,z,g,col):
    if 1874<=x<=1884 and 4427<=z<=4433:
        y=81;col[min(g,y)+64:y+64]=getid('stone' if x>=1882 else 'dirt')
        col[y+64]=getid('stone_bricks' if x>=1882 else 'dirt_path');col[y+65:y+69]=0
def desert(x,z,g,col):
    # Connect the measured open pass to the existing sandstone footprint along the dry wash.
    axis=2775+.52*(x-4221)+2*math.sin((x-4221)/17)
    if abs(z-axis)>3.85+.4*math.sin(x/12):return
    if not 4188<=x<=4258:return
    if any(names[k] in ('water','lava') for k in col[g+65:g+68]):return
    mat='cut_sandstone' if math.sin(x/16+.5*math.cos(z/7))>.82 else 'smooth_sandstone' if math.sin(x/21)<-.3 else 'sandstone'
    col[g+64]=getid(mat);col[g+65:g+68]=0
def run():
    edit_area('학원교대',(1874,4426,1886,4434),bridge)
    box=(4185,2750,4260,2802);a,b=edit_area('사막진입',box,desert);plot('사막진입',a,b,box,2775)
    for j,r in enumerate(json.loads((OUT/'QA/02_항로.json').read_text())):
        for i,(pt,shore) in enumerate(zip([r['start'],r['end']],r['shore'])):
            x,z=pt;l,_=shore;sign=1 if x>l else -1
            # The bow starts in open water, five blocks beyond the pier.
            tip=x-6*sign;land=l-4*sign
            def dock(gx,gz,g,c):
                if abs(gz-z)>2:return
                y=63 if (gx-l)*sign>0 else max(63,min(g,65))
                if abs(gz-z)==2 and (gx-tip)%8==0:c[g+65:y+64]=getid('oak_log')
                c[y+64]=getid('dark_oak_planks');c[y+65:y+70]=0
            box=(min(tip,land),z-2,max(tip,land),z+2)
            edit_area(f'선착장{j+1}_{i+1}',box,dock)
    r=parse(gzip.decompress((WORLD/'level.dat').read_bytes()));r['Data'][1]['LevelName']=(8,'BearTycoon W07 6000')
    path=WORLD/'level.dat';tmp=path.with_suffix('.stage02');tmp.write_bytes(gzip.compress(serialize(r)));assert parse(gzip.decompress(tmp.read_bytes()))['Data'][1]['LevelName'][1]=='BearTycoon W07 6000';tmp.replace(path)
if __name__=='__main__':run()
