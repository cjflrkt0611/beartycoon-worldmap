from common import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def main():
 E=D/'Editing';rd=np.load(E/'road.npy');mask=rd>-32000;idx=np.full(mask.shape,-1,np.int32);idx[mask]=np.arange(mask.sum());rr=[];cc=[]
 for dz,dx in [(0,1),(1,0),(1,1),(1,-1)]:
  z1=slice(0,6000-dz);z2=slice(dz,6000);x1=slice(max(0,-dx),min(6000,6000-dx));x2=slice(max(0,dx),min(6000,6000+dx));a=idx[z1,x1];b=idx[z2,x2];ok=(a>=0)&(b>=0)&(np.abs(rd[z1,x1].astype(np.int32)-rd[z2,x2])<=1);rr.append(a[ok]);cc.append(b[ok])
 r=np.concatenate(rr);c=np.concatenate(cc);n,labels=connected_components(coo_matrix((np.ones(len(r),np.uint8),(r,c)),shape=(int(mask.sum()),int(mask.sum()))).tocsr(),directed=False)
 out=[]
 for route in json.loads((E/'routes.json').read_text(encoding='utf8')):
  a,b=np.asarray([route['points_xz'][0],route['points_xz'][-1]]);ia,ib=idx[a[1],a[0]],idx[b[1],b[0]];ok=bool(ia>=0 and ib>=0 and labels[ia]==labels[ib]);out.append({'route':route['name'],'continuous_via_road_mask_max_step_1':ok,'endpoints_xz':[a.tolist(),b.tolist()]})
 report={'road_columns':int(mask.sum()),'test':'8-neighbor geometry connectivity with <=1 block floor step; collision samples separately checked in engine','routes':out,'failures':sum(not a['continuous_via_road_mask_max_step_1'] for a in out)};savejson(D/'QA/road_connectivity.json',report);print(json.dumps(report,ensure_ascii=False));assert report['failures']==0
if __name__=='__main__':main()
