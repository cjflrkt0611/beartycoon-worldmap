import os,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장"
M=np.zeros((2560,2048),np.uint8)
for rx in range(4):
    for rz in range(5):
        z=np.load(os.path.join(D,'b9',f'v11_r.{rx}.{rz}.mca.npz'))['chg']; M[rz*512:rz*512+512,rx*512:rx*512+512]=z
b1=np.load(B+r"\Editing\05-0B1_경계.npz"); x0,z0,x1,z1=b1['창']; band=b1['남긴띠']
Z=np.zeros((2560,2048),bool)
Z[z0:2560, 0:2048]=band[0:2560-z0, 0:2048]
reg=np.zeros_like(Z); reg[2048:2560,:]=True
out=reg&~Z
print('B1 리전 변경 열 전체', int((M[2048:]>0).sum()), '남긴띠 밖 블록', int(((M&3)>0)[out].sum()),'바이옴',int(((M&8)>0)[out].sum()))
print('남긴띠 안 변경', int(((M>0)&Z).sum()), '남긴띠 칸(이 리전들)', int(Z[2048:].sum()))
p=M[1524:1725,164:365]; print('05-0A3 ① 블록변경',int((p&3>0).sum()),'바이옴',int((p&8>0).sum()),'/',p.size)
for nm,(x,z) in {'정상':(1053,1204),'용암호중심':(1071,1103)}.items():
    w=M[z-40:z+41,x-40:x+41]; print(nm,'반경40 블록변경',int((w&3>0).sum()),'바이옴',int((w&8>0).sum()))
s=M[1460:1641,1560:1641]; print('대칭도장 X1560-1640 Z1460-1640 블록변경', int((s&3>0).sum()),'/',s.size)
t=M[1880:1931,1750:1901]; print('계단줄무늬 블록변경', int((t&3>0).sum()),'/',t.size)
np.save(os.path.join(D,'b9','M.npy'),M)
