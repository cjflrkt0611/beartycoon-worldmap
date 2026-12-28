from 공검 import *
def hmap(x0,x1,z0,z1,y0,y1,t):
    V=ld('후',x0,x1,z0,z1,y0,y1); A=ld('전',x0,x1,z0,z1,y0,y1); N=names(); s=~np.isin(N,['air','short_dry_grass','dead_bush','short_grass','lantern','fern'])[V]; h=np.where(s.any(0),V.shape[0]-1-np.argmax(s[::-1],0),-1); print(t,'x',x0,'..',x1-1,'(위 숫자=겉 y, h=반블록, .=안 바뀜 *=바뀜)'); 
    for z in range(z1-z0): print(z+z0,' '.join(f"{h[z,x]+y0:3d}"+('h' if N[V[h[z,x],z,x]].endswith('_slab') and 'type=bottom' in io.REG.keys[V[h[z,x],z,x]] else ' ')+('*' if V[h[z,x],z,x]!=A[h[z,x],z,x] else '.') for x in range(x1-x0)))
hmap(4406,4424,2850,2868,-20,40,'길3 들머리'); hmap(4400,4414,3740,3754,-10,60,'길2 (4408,7,3748)'); hmap(4356,4370,3806,3818,30,75,'길2 (4364,51,3814)'); hmap(5298,5318,3024,3046,0,50,'길1 굽이')
