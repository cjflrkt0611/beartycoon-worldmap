"""④ Poni island remake geometry: whole island = red-rock canyons + flat grass mesa tops (Kauai-like)."""
import numpy as np, math
from scipy import ndimage
BOX=(4290,4456,4860,4936)
x0,z0,x1,z1=BOX
G0=np.load('/home/claude/r2/g.npy')[z0:z1+1,x0:x1+1].astype(int)   # ChatGPT W07 ground (island already moved)
LAND=G0>62
LAND=ndimage.binary_opening(LAND,iterations=1)
lab,n=ndimage.label(LAND); sizes=ndimage.sum(LAND,lab,range(1,n+1)); LAND=lab==(1+int(np.argmax(sizes)))
DC=ndimage.distance_transform_edt(LAND)                # distance to sea, inside land
ZZ,XX=np.mgrid[z0:z1+1,x0:x1+1].astype(float)
def nz(sc=1.0,ph=0.0):
    return (np.sin(XX*.071*sc+ZZ*.043*sc+ph)+0.6*np.sin(XX*.19*sc-ZZ*.16*sc+2*ph)+0.35*np.sin(XX*.41*sc+ZZ*.53*sc+ph+1))/1.95
def seg_dist(P):
    P=np.array(P,float); best=np.full(XX.shape,1e9); t=np.zeros(XX.shape); L=0; Ls=[]
    for (ax,az),(bx,bz) in zip(P,P[1:]):
        dx,dz=bx-ax,bz-az; l2=dx*dx+dz*dz; u=np.clip(((XX-ax)*dx+(ZZ-az)*dz)/l2,0,1)
        d=np.hypot(XX-ax-u*dx,ZZ-az-u*dz); m=d<best; best[m]=d[m]; t[m]=L+u[m]*math.sqrt(l2); L+=math.sqrt(l2)
    return best,t,L
# canyon centre lines (x,z)
C1=[(4372,4602),(4420,4594),(4470,4583),(4515,4572),(4565,4556),(4610,4548),(4650,4546)]   # main north canyon, altar at east end
C2=[(4512,4884),(4506,4830),(4500,4780),(4516,4730),(4510,4672),(4500,4618),(4505,4585)]   # gateway canyon from the south coast
C3=[(4514,4742),(4568,4752),(4625,4772),(4690,4804),(4752,4846),(4800,4878)]               # side canyon to the black-rock coast
C4=[(4446,4590),(4436,4545),(4424,4505),(4414,4466)]                                       # short valley opening to the north coast
C5=[(4652,4782),(4664,4735),(4676,4690),(4690,4648)]                                       # cleft between the central-east and east mesas
d1,t1,L1=seg_dist(C1); d2,t2,L2=seg_dist(C2); d3,t3,L3=seg_dist(C3); d4,t4,L4=seg_dist(C4); d5,t5,L5=seg_dist(C5)
MESA={'A':((4500,4510),102),'A2':((4380,4520),102),'B':((4430,4690),98),'C':((4590,4660),98),'D':((4590,4850),88),'F':((4770,4740),94)}
keys=list(MESA); seeds=np.array([MESA[k][0] for k in keys],float)
DS=np.stack([np.hypot(XX-sx,ZZ-sz)+6*nz(0.8,i) for i,(sx,sz) in enumerate(seeds)])
OWN=np.argmin(DS,axis=0)
TOP=np.array([MESA[k][1] for k in keys],float)[OWN]
def zones():
    Z={}
    Z['ne']=(XX>4672+16*nz(0.45,1)+9*nz(1.3,21))&(ZZ<4640+14*nz(0.5,2)+6*nz(1.6,22))
    Z['village']=np.hypot((XX-4366)/1.35,(ZZ-4776)/0.9)<30+9*nz(0.7,3)+4*nz(1.9,23)
    Z['beach']=(XX<4392+6*nz(1.1,4))&(ZZ>4528)&(ZZ<4738)&(DC<52)
    Z['south']=(((ZZ>4812+10*nz(0.5,5)+4*nz(1.5,24))&(XX<4602+10*nz(0.6,25))&(DC<32+8*nz(0.9,26)))|((XX<4372+8*nz(0.7,32))&(ZZ>4790)&(DC<34)))
    Z['black']=(XX>4608+12*nz(0.6,27))&(ZZ>4788+10*nz(0.7,28))&(DC<26+8*nz(1.1,29))
    return Z
Z=zones()
# canyon floor heights and half widths
fw1=10+3*np.sin(t1/37)+2*nz(1.2,6); fl1=70-4*np.clip(t1/L1,0,1)          # 70 → 66 at the altar end
fw2=7+2*np.sin(t2/29+1)+1.2*nz(1.3,7); fl2=68+2*np.clip(1-t2/L2,0,1)*0  # 68 flat
fl2=68+2*np.clip(t2/L2,0,1)                                              # 68 south → 70 at junction
fw3=6+2*np.sin(t3/31+2)+1.2*nz(1.4,8); fl3=67-3*np.clip(t3/L3,0,1)
fw4=5+1.5*np.sin(t4/17)+nz(1.4,30); fl4=70-6*np.clip(t4/L4,0,1)
fw5=4.5+1.5*np.sin(t5/19+1)+nz(1.5,31); fl5=67+5*np.clip(t5/L5,0,1)
ALTAR=(4648,4546)
def build():
    H=TOP+0.6*nz(2.5,9)                                   # flat mesa tops, tiny undulation
    floor=np.full(H.shape,999.0); kwall=3.2+1.4*nz(1.0,10)+0.8*np.sin(XX/13+ZZ/17)
    walls=np.full(H.shape,999.0)
    for d,fw,fl in [(d1,fw1,fl1),(d2,fw2,fl2),(d3,fw3,fl3),(d4,fw4,fl4),(d5,fw5,fl5)]:
        w=np.where(d<fw,fl,fl+kwall*(d-fw)); walls=np.minimum(walls,w)
    a=np.hypot(XX-ALTAR[0],ZZ-ALTAR[1]); walls=np.minimum(walls,np.where(a<15,66,66+kwall*(a-15)))
    H=np.minimum(H,walls)
    # low zones
    ne=66+10*np.clip((4700-np.abs(XX-4760))/1,0,0)+74-66+3*nz(1.6,11)+2*np.maximum(nz(3.1,12),0)
    H=np.where(Z['ne'],np.minimum(H,ne),H)
    H=np.where(Z['village'],np.minimum(H,67+0.4*nz(2,13)),H)
    H=np.where(Z['south'],np.minimum(H,69+1.2*nz(1.5,14)),H)
    beach=63+DC*0.12+0.5*nz(2,15); H=np.where(Z['beach'],np.minimum(H,beach),H)
    black=63+DC*0.35+2.5*np.maximum(nz(2.4,16),0); H=np.where(Z['black'],np.minimum(H,black),H)
    # soften low-zone borders into the mesas with steep but irregular walls
    low=Z['ne']|Z['village']|Z['south']|Z['beach']|Z['black']
    dl=ndimage.distance_transform_edt(~low)
    lowH=ndimage.grey_dilation(np.where(low,H,-1e9),size=3)
    lowval=np.where(low,H,0); idx=ndimage.distance_transform_edt(~low,return_distances=False,return_indices=True)
    near=lowval[idx[0],idx[1]]
    H=np.minimum(H,near+kwall*1.1*dl)
    # sea cliffs on the remaining coast (green Na Pali-like walls)
    H=np.minimum(H,62+np.where(low,1.0,5.5+1.5*nz(1.7,17))*DC+1)
    H=np.where(LAND,H,G0)
    return np.round(H).astype(int)
