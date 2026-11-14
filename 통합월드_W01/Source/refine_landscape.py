"""Refine only new land: coherent slopes, selective snow, estuary and tidal swales."""
from common import *
from design import line_distance
from scipy.ndimage import gaussian_filter,distance_transform_edt
E=D/'Editing'
def main():
 h=np.load(E/'height.npy');w=np.load(E/'water.npy');o=np.load(E/'owner.npy',mmap_mode='r');mat=np.load(E/'material.npy');bi=np.load(E/'biome.npy');f=np.load(E/'forest.npy');land=np.load(E/'land.npy');river=np.load(E/'river.npy');new=o==0;Z,X=np.ogrid[:6000,:6000]
 # Smooth the extrapolated outer slopes, retaining native columns exactly and
 # merging back over 12 blocks, rather than projecting every edge wiggle outward.
 dist=distance_transform_edt(new).astype(np.float32);smooth=gaussian_filter(h.astype(np.float32),11);alpha=np.clip(dist/12,0,1)
 sel=new&land&~river&(w<h);h[sel]=np.rint(h[sel]*(1-alpha[sel])+smooth[sel]*alpha[sel]);del smooth,alpha
 # Avoid periodic sinusoidal ponds in the new southern wetland. Keep native 04
 # and the existing oxbow, then establish a few connected tidal watercourses.
 sw=new&land&(Z>4220)&(X<2900)&~river
 h[sw]=np.maximum(h[sw],64);w[sw]=-64;mat[sw]=0
 channels=[([(1050,4380),(1330,4510),(1460,4720),(1650,4840),(1900,4930)],13), ([(1300,5110),(1540,5140),(1720,5310),(1900,5460),(2110,5550)],17), ([(1700,5490),(1770,5590),(1930,5730),(2050,5880)],26)]
 for pts,width in channels:
  d=line_distance(pts);outer=new&(d<width+45);v=np.rint(57+np.maximum(d-width,0)*.23).astype(np.int16);h[outer]=np.minimum(h[outer],v[outer]);river|=new&(d<width);mat[new&(d<width+16)]=5
  del d,v
 # Snow belongs to the cold NE foothills; the western approach remains mixed forest.
 snow=new&(mat==6);cold=(X>3400)&(Z<1600)&((h>100+17*np.sin(X/193+Z/173))|(Z<680))
 mat[snow&~cold]=0;bi[snow&~cold]=2
 f[sw]=((np.sin(X/187+Z/373)+np.cos(Z/229-X/347))>.1)[sw]
 w[new]=np.where(h[new]<62,62,-64);f[new&(w>=h)]=False
 for n,a in [('height',h),('water',w),('material',mat),('biome',bi),('forest',f),('river',river)]:np.save(E/(n+'.npy'),a)
 savejson(E/'landscape_refinements.json',{'native_columns_modified':0,'new_outer_slope_filter_blocks':11,'snow_extent':'NE foothills, irregular height boundary','tidal_channels':channels,'southern_elf_river':'extended to sea at X2050 Z5880'})
 print('REFINED new slopes and southern watershed',flush=True)
if __name__=='__main__':main()
