from revision import *
from fieldqa05 import grid
wood=np.array([n.endswith(('_wood','_log')) and not n.startswith('stripped_') for n in names])
def lost(bb,y0,y1):
 x,z,X,Z=bb;v=grid(OUT,bb,y0,y1);w=wood[v];lab,k=nd.label(w,np.ones((3,3,3)));supported=np.zeros(k+1,bool);supported[0]=True
 nat=np.array([n in ('grass_block','dirt','coarse_dirt','rooted_dirt','stone','podzol','sand','gravel','mud','andesite') or 'terracotta' in n for n in names])
 contact=w[1:]&nat[v[:-1]]
 for a in [lab[1:][contact],lab[:,0],lab[:,-1],lab[:,:,0],lab[:,:,-1],lab[0],lab[-1]]:supported[np.unique(a)]=True
 sizes=np.bincount(lab.ravel());ids=np.where(~supported&(sizes>=9))[0];return v,lab,ids
if __name__=='__main__':
 for bb,y0,y1 in [([1170,3180,1430,3585],49,125),([1615,1880,1825,2120],49,156)]:
  v,lab,ids=lost(bb,y0,y1);print(bb,'floating skeletons',len(ids),[(int(k),int((lab==k).sum())) for k in ids[:8]])

