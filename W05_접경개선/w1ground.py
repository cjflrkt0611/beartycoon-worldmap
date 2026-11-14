from revision import *
from waters import setb,ops,commit
from fieldqa05 import grid
def main():
 x,z,X,Z=1588,1853,1852,2147;zz,xx=np.mgrid[z:Z+1,x:X+1];v=grid(OUT,[x,z,X,Z],45,157);h=g[zz,xx]
 base=v[h-45,zz-z,xx-x];eligible=np.isin(base,[getid(k) for k in ['coarse_dirt','grass_block','andesite','basalt','tuff','dirt']])&(arrgrade[zz,xx]==0)&(water[zz,xx]<h)
 on=(zones[zz,xx]==1)&eligible
 score=zz+.32*xx+11*np.sin(xx/43)+8*np.cos(zz/57)+.00003*xx
 a,b=np.quantile(score[on],[.30,.50]);cls=np.digitize(score,[a,b])
 dist=nd.distance_transform_edt(~on);use=on|(eligible&(dist<15+9*nr(xx*.8,zz*.8))&(oldzones[zz,xx]==1))
 for i,j in zip(*np.where(use)):
  k=int(cls[i,j]);n=('basalt' if nr(xx[i,j],zz[i,j])<.25 else 'andesite') if k==0 else ('tuff' if nr(xx[i,j],zz[i,j])<.4 else 'dirt') if k==1 else 'grass_block'
  setb(int(xx[i,j]),int(h[i,j]),int(zz[i,j]),getid(n))
 commit(ops)

 save(WORK/'w1ground.json',dict(columns=int(on.sum()),grass=int((on&(cls==2)).sum()),pale_soil=int((on&(cls==1)).sum()),volcanic=int((on&(cls==0)).sum())))
if __name__=='__main__':main()


