from common import *
from scipy.ndimage import label,distance_transform_edt,binary_erosion
from functools import lru_cache
import collections
Q=D/'QA';E=D/'Editing';W=D/'Minecraft/BearTycoon_W01_6000'
def main():
 h=np.load(Q/'actual_ground.npy',mmap_mode='r');water=np.load(Q/'actual_fluid.npy',mmap_mode='r');o=np.load(E/'owner.npy',mmap_mode='r');boat=np.load(Q/'actual_boat.npy');land=(h>=62)&(water<=h);labels,n=label(land);counts=np.bincount(labels.ravel());counts[0]=0;mainid=int(counts.argmax());mainland=labels==mainid
 report={'design_xz_bounds':[0,5999,0,5999],'stored_chunk_bounds':[0,374,0,374],'chunks_expected':140625,'continent_dry_columns':int(mainland.sum()),'islands':[],'source_feature_coverage':{}}
 dm=distance_transform_edt(~mainland);islandids=[]
 trs=json.loads((E/'transforms.json').read_text(encoding='utf8'))
 for t in trs:
  if t['code']!='F':continue
  dry=(o==t['id'])&land;c=np.bincount(labels[dry],minlength=len(counts));c[0]=0;lid=int(c.argmax());islandids.append(lid);z,x=np.where(dry);report['islands'].append({'name':t['name'],'dry_component_id':lid,'dry_columns':int(dry.sum()),'largest_component_fraction':float(c[lid]/max(1,dry.sum())),'native_dry_bbox_xz':[int(x.min()),int(z.min()),int(x.max()),int(z.max())],'nearest_mainland_dry_distance_blocks':float(dm[dry].min()),'rotation_degrees':t['rot']*90,'center_xz':t['center']})
 report['four_islands_separate_from_each_other_and_continent']=len(set(islandids))==4 and mainid not in islandids;del dm,land
 nav=binary_erosion(boat,iterations=2);navlabels,nn=label(nav);ct=np.bincount(navlabels.ravel());ct[0]=0;sea=int(ct.argmax());open_sea=navlabels==sea;dist,inds=distance_transform_edt(~open_sea,return_indices=True)
 report['boat_safe_open_sea_columns']=int(open_sea.sum());report['boat_test']='2-block water depth, 2-block air headroom, eroded 2 blocks on each shore; static geometry, not client navigation'
 feats=json.loads((E/'new_features.json').read_text(encoding='utf8'));routes=json.loads((E/'routes.json').read_text(encoding='utf8'));landings=[]
 for r in routes:
  if not any(n in r['name'] for n in ['포니','멜레멜레','아칼라','버려진 섬']):continue
  x,z=r['points_xz'][-1];landings.append({'route':r['name'],'actual_road_end_xz':[x,z],'nearest_safe_boat_xz':[int(inds[1,z,x]),int(inds[0,z,x])],'distance_to_safe_boat_water':float(dist[z,x]),'same_open_sea_component':True})
 report['landings']=landings;del dist,inds,navlabels,labels,boat,nav,open_sea
 # A least-squares circle measures the constructed arc; not a coordinate measurement from concept art.
 p=np.asarray([t['center'] for t in trs if t['code']=='F'],float);a=np.c_[2*p,np.ones(4)];b=(p*p).sum(axis=1);cx,cz,c=np.linalg.lstsq(a,b,rcond=None)[0];angles=np.unwrap(np.arctan2(p[:,1]-cz,p[:,0]-cx));report['island_arc_geometry']={'fitted_center_xz':[float(cx),float(cz)],'radii_blocks':np.linalg.norm(p-[cx,cz],axis=1).tolist(),'ordered_centers_p_m_a_abandoned':p.astype(int).tolist(),'angular_span_degrees':float(np.degrees(abs(angles[-1]-angles[0]))),'concave_side':'northwest, towards mainland','Akala_open_bay_heading':'north after 180-degree rotation'}
 b=np.load(ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter/structure_blocks.npy');m=np.load(E/'mask_5.npy');report['source_feature_coverage']['B3_structure_writes_outside_protection']=int((~m[b[:,2],b[:,0]]).sum());a=np.load(ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter/gallery_surfaces.npy');report['source_feature_coverage']['B3_gallery_surfaces_outside_protection']=int((~m[a[:,1].astype(int),a[:,0].astype(int)]).sum())
 pal=json.loads((E/'Sources/C/palette.json').read_text());ids=[i for i,p in enumerate(pal) if any(s in p['Name'] for s in ['log','wood']) and p.get('Properties',{}).get('axis') in ['x','z']];v=np.load(E/'Sources/C/voxels.npy',mmap_mode='r');m=np.load(E/'mask_2.npy');outside=0
 for z in range(0,1536,32):outside+=int((np.isin(v[z:z+32],ids).any(axis=2)&~m[z:z+32]).sum())
 report['source_feature_coverage']['C17_horizontal_wood_columns_outside_protection']=outside
 # F7 retains 8,247 original plants. 34 other imported sunflowers belong to lobby A.
 fcount=sum(json.loads(p.read_text())['sunflower_lower'] for p in (Q/'readback_regions').glob('*.json') if int(p.stem.split('_')[0])>=9 and int(p.stem.split('_')[1])>=8)
 report['F7_garden_sunflower_plants']=fcount;report['F7_native_original_plants']=8247;report['other_sunflowers_in_imported_lobby']=int(json.loads((Q/'readback_totals.json').read_text())['sunflower_lower'])-fcount
 savejson(Q/'layout_checks.json',report);print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
 assert report['four_islands_separate_from_each_other_and_continent'];assert fcount==8247;assert not any(report['source_feature_coverage'].values())
if __name__=='__main__':main()
