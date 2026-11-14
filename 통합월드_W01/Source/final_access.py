"""Flare the landward ends of the new stone bridge for the approach's full width."""
from common import *
E=D/'Editing'
def main():
 p=json.loads((E/'object_palette.json').read_text());air=next(i for i,q in enumerate(p) if q['Name']=='minecraft:air');by=next(q['deck_y'] for q in json.loads((E/'new_features.json').read_text(encoding='utf8')) if q['name']=='중앙 저지강 석교');a=np.load(E/'objects.npy');patch=[]
 for xa,xb in [(3880,3893),(4117,4130)]:
  for x in range(xa,xb+1):
   for z in [2755,2765]:
    for y in range(by+1,by+3):patch.append([x,y,z,air])
 np.save(E/'objects.npy',np.concatenate([a,np.asarray(patch,np.int16)]));savejson(D/'QA/bridge_access_fix.json',{'reason':'curved approach lateral walking space intersects first parapet; landward openings widened','global_x_ranges':[[3880,3893],[4117,4130]],'global_z':[2755,2765],'y':[by+1,by+2],'writes':len(patch),'original_source_affected':False})
 print('BRIDGE ENTRY OPENINGS',len(patch))
if __name__=='__main__':main()
