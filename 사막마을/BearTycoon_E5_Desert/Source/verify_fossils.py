from pathlib import Path
import numpy as np,json
from scipy.ndimage import label
P=Path(__file__).resolve().parent.parent;h=np.load(P/'terrain_data.npz')['height'];reports=[];allrows=[]
for i in range(1,5):
 q=np.load(P/f'fossil_{i}_blocks.npy').astype(int);lo=q[:,:3].min(0);g=np.zeros(tuple(q[:,:3].max(0)-lo+1),bool);g[tuple((q[:,:3]-lo).T)]=1;_,n=label(g);buried=int((q[:,1]<=h[q[:,2],q[:,0]]).sum());reports.append({'id':i,'six_face_connected_components':int(n),'bone_voxels':len(q),'buried_voxels':buried,'buried_percent':buried/len(q)*100});assert n==1 and .2<buried/len(q)<.8;allrows.extend(map(tuple,q))
q=np.load(P/'structure_blocks.npy');bones=q[np.isin(q[:,3],[12,13,14])];assert set(map(tuple,bones))==set(allrows);assert not np.isin(q[:,3],[5,6,8,9]).any();old=np.load(P/'Baseline_E4/structure_blocks.npy');oldbone=old[np.isin(old[:,3],[12,13,14])];assert np.array_equal(oldbone,np.load(P/'fossil_1_blocks.npy'));(P/'QA/Fossil_Validation.json').write_text(json.dumps({'fossil_count':4,'existing_fossil_unchanged':True,'legacy_wall_overhang_sparse_blocks_remaining':0,'fossils':reports},indent=2));print(reports)
