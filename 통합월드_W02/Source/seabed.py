"""One irregular, submerged inner-sea shelf, shaped across the four W01 island footprints."""
from base import *
from scipy.ndimage import gaussian_filter,distance_transform_edt
def ease(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def main():
    a,b=4096,2752;s=np.s_[a:6000,b:6000]
    def edit(n):return np.load(EDIT/(n+'.npy'),mmap_mode='r+')[s]
    zone,bed,skin,climate,renew=[edit(n) for n in ('zone','bed','surface','climate','renew')]
    H=field('height')[s];owner=field_owner()[s];water=field('water')[s]
    # A new cape may have been deep sea in W01. Lock by both current and old
    # bathymetry, and taper to the actual shallows rather than a design envelope.
    locked=(owner>0)|(field('road')[s]>-32000)|(H>=52)|(bed>=50)
    obj=np.load(E/'objects.npy');obj=obj[(obj[:,0]>=b)&(obj[:,2]>=a)]
    locked[obj[:,2]-a,obj[:,0]-b]=1
    z,x=np.ogrid[a:6000,b:6000];dist=distance_transform_edt(~locked).astype('f4')
    # Low, asymmetric shoals follow the continental coast across the archipelago;
    # a shared trough remains between the coast and the outer island arc.
    south=x*.17+4520+67*np.sin(x/330)
    banks=7*np.exp(-((z-south)/220)**2)+6*np.exp(-((z-5400+(x-4350)*.41)/260)**2)
    continental=(bed>=62)&~((owner>=8)&(owner<=11))&(z<4950)
    coast_dist=distance_transform_edt(~continental)
    regional=(26+21*np.exp(-coast_dist/385)+.72*banks+2.2*np.sin(x/315-z/427)+1.4*np.cos(x/147+z/193)-4*np.exp(-((z-4620-(x-3820)*.24)/195)**2))
    islands=(owner>=8)&(owner<=11)
    # Smooth the submerged source fringe into the shared contours; no new land, reefs or stepping stones.
    near,idx=distance_transform_edt(~islands,return_indices=True)
    native=gaussian_filter(H[tuple(idx)].astype('f4'),13)
    influence=ease(1-near/(134+30*np.sin(z/163+x/250)))
    profile=regional*(1-influence)+native*influence
    fade=ease((x-b)/420)*ease((z-a)/360)*ease(dist/86)*ease((52-H)/8)
    mask=(~locked)&(water==62)&(fade>.035)
    target=np.rint(bed+(np.minimum(profile,53)-bed)*fade).astype('i2')
    mask&=(target!=bed)
    bed[mask]=target[mask];zone[mask]=13
    skin[mask]=np.where((np.sin(x/94-z/101)+np.cos(z/177+x/186))[mask]>.48,getid('gravel'),getid('sand'))
    climate[mask]=9;renew[mask]=1
    zones=[r for r in js(EDIT/'zones.json') if r['id']!=13]+[{'id':13,'name':'대륙붕·군도 사이 해저','envelope':[4470,5050,1500,900],'reason':'바닷속 외곽의 일정한 바닥을 대륙과 네 섬에 걸친 비대칭 사면과 골로 잇고 기존 항로 수심을 확보한다.'}]
    save(EDIT/'zones.json',zones);print('Inner-sea seabed columns',int(mask.sum()))
if __name__=='__main__':main()
