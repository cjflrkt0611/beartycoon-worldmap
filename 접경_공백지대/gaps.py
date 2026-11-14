from pathlib import Path
import sys
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent/'W05_접경개선'))
from revision import *
folder=Path(__file__).resolve().parent
from zones05 import ground as targets,space
import atlas
pairs=[(1,2),(3,4),(4,5),(6,2),(6,5),(6,7),(2,12),(5,7)]
def layout():
 step=4;S=np.s_[2::4,2::4];owner=own[S].copy();owner[(owner>=8)&(owner<=11)]=0
 height=mmap(WORK/'final_y.npy')[S];ocean=nd.label(g[S]<62)[0];sea=ocean==ocean[0,0]
 islands=(arr('island')[S]>=8)&(arr('island')[S]<=11)&~sea
 # Restore original Poni land in its final translated position.
 z,x=np.mgrid[:1500,:1500];px=(x*4+2)+512;pz=(z*4+2)+192
 win=mmap(WORK/'poni.npy')[S]==1
 islands[win]=G[pz[win],px[win]]>=62;sea[win]=~islands[win]
 ds={};pts={}
 for k in [1,2,3,4,5,6,7,12]:
  d,ij=nd.distance_transform_edt(owner!=k,return_indices=True);ds[k]=d.astype('f4');pts[k]=ij
 ids=list(ds);rank=np.argsort(np.stack(list(ds.values())),axis=0)[:2];first=np.take(ids,rank[0]);second=np.take(ids,rank[1]);out=np.zeros(owner.shape,'u1');phase=np.zeros(owner.shape,'f4')
 for j,(a,b) in enumerate(pairs,1):
  da,db=ds[a],ds[b];span=np.hypot(*(pts[a]-pts[b]));mask=((first==a)&(second==b)|(first==b)&(second==a))&(owner==0)&~sea&~islands&((da+db)<1.35*span+5)
  dot=(pts[a][0]-z)*(pts[b][0]-z)+(pts[a][1]-x)*(pts[b][1]-x)
  face=dot<.15*da*db
  mask &=face
  if j==5:mask|=(owner==0)&face&((first==a)&(second==b)|(first==b)&(second==a))&(da+db<1.35*span+5)
  out[mask]=j;phase[mask]=(da/(da+db+1.e-6))[mask]
 # Littoral units use actual mainland and island shorelines, including the inland side of the shore.
 mainland=(~sea)&~islands;lab=nd.label(mainland)[0];main=lab==np.bincount(lab[lab>0]).argmax()
 coast=main^nd.binary_erosion(main);dc,pt=nd.distance_transform_edt(~coast,return_indices=True);di=nd.distance_transform_edt(~islands);idx=tuple(pt)
 harbor=(di+dc<1.4*di[idx]+16)&(di[idx]<165)&(dc<di[idx]+14)&(z>850)
 est=(z>pt[0]-14)&(ds[12][idx]<105)&(pt[0]>1060)&(dc<78)
 for line in js(ED/"lanes.json")["after"]:
  for a,b in zip(line,line[1:]):
   distance,_=distline(x*4,z*4,a,b);harbor|=distance<96
 for j,mask in [(10,est),(9,harbor)]:
  ok=mask&(out==0)&~islands&((sea)|(main&(dc<25)))&(owner==0)
  out[ok]=j;phase[ok]=np.where(main,.28-.008*dc,np.minimum(.99,.33+dc/np.maximum(35,di[idx])))[ok]
 # Exclude any core cells lost between four-block samples during full-resolution expansion.
 full=out.repeat(4,0).repeat(4,1);full[np.isin(own,[1,2,3,4,5,6,7,12])]=0
 ph=nd.zoom(phase,4,order=1,grid_mode=True,mode='nearest')
 np.save(folder/'mask.npy',full);np.save(folder/'progress.npy',ph)
 cols=np.array([(38,57,52),(149,105,107),(159,147,191),(139,192,213),(109,170,93),(52,172,182),(209,157,96),(121,147,100),(186,120,85),(73,157,194),(86,130,160)],'u1')
 rgb=cols[out];rgb[sea&(out==0)]=[37,67,85];rgb[owner>0]=[139,144,128];rgb[islands]=[170,164,132]
 img=Image.fromarray(rgb);d=ImageDraw.Draw(img)
 for j in range(1,11):
  m=out==j
  if m.any():
   zz,xx=np.unravel_index(nd.distance_transform_edt(m).argmax(),m.shape);atlas.stamp(d,xx,zz,'W'+str(j),22)
 img.save(folder/'실제_지역사이_공백.png');print(np.bincount(full.ravel()))
if __name__=='__main__':layout()



