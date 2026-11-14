from shared import *
from atlas import read_img
from collections import Counter
from scipy.spatial.distance import cdist
def main():
    plate=Image.new('RGB',(1450,1000),'white')
    for i,f in enumerate(sorted((ROOT/'여백 공간 채우기').glob('*.png'))):
        im=Image.open(f);im.thumbnail((722,494));plate.paste(im,(i%2*725,i//2*500))
    plate.save(Q/'references.jpg')
    _,im=read_img((0,0,6000,6000),6,'W02');im.save(Q/'baseline.png')
    g=actual('ground');h=actual('height');own=field_owner()
    # Conservative coastline: emerged ground at sea level or higher, excluding open water.
    z0=4100; x0=2700
    coast=g[z0:,x0:]>=62
    lab,n=nd.label(coast); counts=np.bincount(lab.ravel());info={}
    for tr in js(E/'transforms.json')[7:11]:
        k=tr['id']; xx,zz=tr['center']; mask=own[z0:,x0:]==k
        ids=np.unique(lab[mask & coast]);ids=ids[ids>0]
        # Include all disconnected islets belonging to each island, omit floating offshore vegetation.
        sel=np.isin(lab,ids); edge=sel^nd.binary_erosion(sel);zz,xx=np.where(edge);pts=np.stack([xx+x0,zz+z0],axis=1)
        print(k,tr['center'],sel.sum(),pts.min(0),pts.max(0))
        info[k]=pts;np.save(Q/f'coast{k}.npy',pts)
    for a,b in [(11,10),(10,9),(9,8),(11,9),(10,8),(11,8)]:
        d,idx=cKDTree(info[a]).query(info[b]);print(a,b,d.min(),info[a][idx[d.argmin()]],info[b][d.argmin()])
    for x in range(2000,5900,100):
        zz=np.where((g[3600:5380,x]>=62)&~np.isin(own[3600:5380,x],[8,9,10,11]))[0]
        if len(zz):print('coast',x,zz[-1]+3600,end='; ')
    print()
    for r in js(E/'routes.json'):
        pts=r['points_xz'];print(r['name'],pts[0],pts[-1])
    for code,(p,w,d) in SOURCES.items():
        tr=next(v for v in js(E/'transforms.json') if v['code']==code)
        x,z=tr.get('anchor',[w//2,d//2]);z+=(-256 if code=='TM' else 0)
        rr=getroot(ROOT/p,x//16,z//16)
        print(code,(rr['xPos'][1],rr['zPos'][1]),len(rr['sections'][1][1]))
if __name__=='__main__':main()
