import numpy as np
COL={}
def rectangles(mask):
 work=mask.copy();rows,cols=np.nonzero(work)
 for r,c in zip(rows,cols):
  k=int(work[r,c])
  if not k:continue
  width=1
  while c+width<work.shape[1]and work[r,c+width]==k:width+=1
  height=1
  while r+height<work.shape[0]and np.all(work[r+height,c:c+width]==k):height+=1
  work[r:r+height,c:c+width]=0;yield r,c,height,width,k
def mesh(v,origin,s):
 x0,z0,y0=origin;faces=[];cols=[]
 for axis in range(3):
  for positive in[False,True]:
   shade=[[.42,1.0],[.78,.66],[.78,.88]][axis][int(positive)]
   for i in range(v.shape[axis]):
    # Scene clipping edges are not artificial walls.
    if axis in[1,2]and((not positive and i==0)or(positive and i==v.shape[axis]-1)):continue
    if axis==0 and not positive and i==0:continue
    cur=np.take(v,i,axis=axis);j=i+(1 if positive else-1);other=np.take(v,j,axis=axis)if 0<=j<v.shape[axis]else np.zeros_like(cur)
    visible=np.where((cur>0)&(other==0),cur,0)
    for r,c,hh,ww,k in rectangles(visible):
     if axis==0:
      y=y0+(i+int(positive))*s;xa=x0+c*s;xb=xa+ww*s;za=z0+r*s;zb=za+hh*s;f=[(xa,-za,y),(xb,-za,y),(xb,-zb,y),(xa,-zb,y)]
     elif axis==1:
      z=z0+(i+int(positive))*s;xa=x0+c*s;xb=xa+ww*s;ya=y0+r*s;yb=ya+hh*s;f=[(xa,-z,ya),(xb,-z,ya),(xb,-z,yb),(xa,-z,yb)]
     else:
      x=x0+(i+int(positive))*s;za=z0+c*s;zb=za+ww*s;ya=y0+r*s;yb=ya+hh*s;f=[(x,-za,ya),(x,-zb,ya),(x,-zb,yb),(x,-za,yb)]
     faces.append(f);cols.append(np.array(COL.get(k,COL[1]))*shade)
 return faces,cols
