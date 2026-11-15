import os,sys,numpy as np
from scipy import ndimage
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"; sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
D=os.path.dirname(os.path.abspath(__file__)); SN=os.path.join(D,'e26snap'); N=io.REG.names
c=np.load(os.path.join(D,'e26','v11_r.2.5.mca.npz'))['chg']; zz,xx=np.mgrid[0:512,0:512]
print('고목 r24 변경 열',int((c>0)[np.hypot(xx+1024-1125,zz+2560-2745)<=24].sum()))
# Y66 water layer + Y65 (under pavement), window X1024-2303 Z2560-4607
x0,z0=1024,2560; Wd,Hd=1280,2048; L66=np.zeros((Hd,Wd),bool); L65=np.zeros((Hd,Wd),bool)
for f in os.listdir(SN):
    rx,rz=map(int,f.split('.')[1:3]); raw=open(os.path.join(SN,f),'rb').read()
    for i in range(1024):
        X=rx*512+(i%32)*16; Z=rz*512+(i//32)*16
        if not(x0<=X<x0+Wd and z0<=Z<z0+Hd): continue
        try: _,ch=io.parse(io.payload(raw,i))
        except Exception: continue
        v=io.chunk_volume(ch); Wt=np.isin(v,[j for j,n in enumerate(N) if n in('water','bubble_column')])
        L66[Z-z0:Z-z0+16,X-x0:X-x0+16]=Wt[66+64]; L65[Z-z0:Z-z0+16,X-x0:X-x0+16]=Wt[65+64]
M=L66|L65
lab,n=ndimage.label(M,structure=np.ones((3,3)))
pts={'호수 가운데':(1470,2930),'샘':(1471,2740),'강 중간':(1660,3231),'분기 여울':(1689,3413),'협곡 물길':(1799,3720),'해자 북':(1796,3807),'해자 남':(1788,3902),'② 길굽이 굴':(1545,3956),'늪 북서':(1552,4010),'늪 서쪽 안':(1450,4250)}
for k,(x,z) in pts.items():
    sub=lab[z-z0-6:z-z0+7,x-x0-6:x-x0+7]; ids=set(sub[sub>0].tolist())
    print(k,(x,z),'라벨',ids)
