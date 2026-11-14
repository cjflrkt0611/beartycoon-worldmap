from quality import actual
from base import *
from functools import lru_cache
@lru_cache(maxsize=192)
def voxels(cx,cz):return one_chunk(NEW,cx*16,cz*16)
def block(x,y,z):return int(voxels(x//16,z//16)[y+64,z%16,x%16])
def main():
    fs=js(QA/'input_survey.json')['existing_sites'];obj=np.load(E/'objects.npy');lookup=js(E/'object_map.json')
    out=[]
    for site in fs:
        x,y,z=site['center'];w,d,ht=site['size']
        selected=obj[(abs(obj[:,0]-x)<=w//2)&(abs(obj[:,2]-z)<=d//2)&(obj[:,1]>y)]
        expect={(int(xx),int(yy),int(zz)):lookup[int(k)] for xx,yy,zz,k in selected}
        solids=[p for p,k in expect.items() if k];same=sum(block(*p)==expect[p] for p in solids)
        # Count actual standing masonry in the original footprint, excluding the low sill.
        out.append({'name':site['name'],'W01_upper_structure_blocks':len(solids),'W02_identical_upper_structure_blocks':same,'center_xyz':site['center']})
    deck=dict(centerline_axis='X',xz=[3880,2755,4130,2765],deck_y=81,clear_walk_width=9)
    missing=head=0;clearance_samples=[]
    for x in range(3880,4131):
        for z in range(2756,2765):
            missing+=names[block(x,81,z)] in ['air','water']
            head+=sum(names[block(x,y,z)]!='air' for y in (82,83))
        if names[block(x,62,2760)]=='water':
            cap=next((y for y in range(63,82) if names[block(x,y,2760)]!='air'),82)
            clearance_samples.append(cap-63)
    deck.update(missing_floor=missing,head_obstructions=head,over_water_x_columns=len(clearance_samples),clearance_above_water_range=[min(clearance_samples),max(clearance_samples)])
    deck['north_south_parapet_columns_y82']=[sum(names[block(x,82,z)]!='air' for x in range(3880,4131)) for z in (2755,2765)]
    pier={'extent_xz':[3446,4270,3454,4360],'axis':'Z','floor_y':[pier_floor(4270),pier_floor(4360)],'maximum_step':max(abs(pier_floor(z)-pier_floor(z-1)) for z in range(4271,4361)),'width':9,'clearance_errors':sum(names[block(x,pier_floor(z)+dy,z)]!='air' for z in range(4270,4361) for x in range(3446,3455) for dy in (1,2))}
    pier['water_at_tip_xyz']=[3450,62,4361];pier['tip_two_source_blocks']=all(names[block(3450,y,4361)]=='water' for y in [61,62])
    # Re-read original source and W01 region hashes after all edits.
    initial=js(QA/'input_survey.json')['sources'];original_bad=[];checked=0
    for code,q in initial.items():
        for name,sha in q['regions'].items():
            p=OUT.parent/q['path']/REG/name
            if p.is_file():
                checked+=1
                if digest(p.read_bytes())!=sha:original_bad.append([code,name])
    w01_bad=[p.name for p in (QA/'regions').glob('*.json') if js(p)['W01']!=digest((OLD/REG/p.name[:-5]).read_bytes())]
    f=actual('fluid');g=actual('ground');own=field_owner()
    # Check all adjacent exterior water columns against elevated native fluid margins.
    newdrywet=0;existing=0
    for dx,dz in [(1,0),(0,1),(-1,0),(0,-1)]:
        a=np.s_[max(0,-dz):min(6000,6000-dz),max(0,-dx):min(6000,6000-dx)];b=np.s_[max(0,dz):min(6000,6000+dz),max(0,dx):min(6000,6000+dx)]
        elevated=(own[a]!=0)&(f[a]>62)&(own[b]==0)
        touch=elevated&(f[b]==62);oldtouch=elevated&(before('fluid')[b]==62)
        newdrywet+=int((touch&~oldtouch).sum());existing+=int(touch.sum())
    save(QA/'fixtures.json',{'ruins':out,'stone_bridge':deck,'mainland_pier':pier,'elevated_native_fluid_next_to_y62_exterior_preexisting_or_final':existing,'new_elevated_native_fluid_to_exterior_water_neighbors':newdrywet,'original_region_count':checked,'original_region_hash_changes':original_bad,'W01_region_hash_changes':w01_bad})
if __name__=='__main__':main()
