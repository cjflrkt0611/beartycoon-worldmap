"""빈 땅 자료(읽기만): 12/18 모자이크 + 지금 설치 기록 → 4칸 격자(1500)로 땅 높이·높이차·물·나무·지은 것까지 거리 → %TEMP%/rev42/빈땅.npz"""
import sys,os; from pathlib import Path; W=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(W/'Source'),str(W/'Editing/22-0')]
sys.path.insert(0,str(Path(__file__).resolve().parent)); import numpy as np; from scipy import ndimage as N; from 건물대조 import log_entries
z=np.load(W/'Editing/15-1/모자이크_1218.npz',allow_pickle=True); g=lambda k:z[k]
rs=lambda a,f:f(a.reshape(1500,4,1500,4),axis=(1,3))
art=g('art'); print('art',art.dtype,(art>0).sum()); A=rs((art>0).astype(np.int32),np.sum)
E=log_entries(); print('기록',len(E),E[0].keys())
B=np.zeros((1500,1500),bool)
for e in E: b=e['box']; B[max(b['z1']//4,0):b['z2']//4+1,max(b['x1']//4,0):b['x2']//4+1]=True
# 흩어진 한두 칸은 소품으로 보고 뺌: 반지름 5칸(20블록) 안에 24칸 넘게 모인 곳만 '지은 것'
s=N.uniform_filter(A.astype(float),5)*25; bld=(s>=24)|B; d=N.distance_transform_edt(~bld)*4
hg=g('hg').astype(float); hi=rs(hg,np.max); lo=rs(hg,np.min); h=rs(hg,np.mean); r=N.maximum_filter(hi,9)-N.minimum_filter(lo,9)
wat=np.isin(g('names')[g('top')],['water','lava','ice','packed_ice','blue_ice','seagrass','tall_seagrass','kelp','kelp_plant'])|(g('hf')>g('hg')); w=rs(wat.astype(float),np.mean); wd=N.distance_transform_edt(w<.2)*4
t=rs((g('tree')>0).astype(float),np.mean); tr=N.uniform_filter(t,9)
O=Path(os.environ['TEMP'])/'rev42'; O.mkdir(exist_ok=True); np.savez_compressed(O/'빈땅.npz',d=d,h=h,r=r,wd=wd,tr=tr,bio=g('gbio'),bn=g('bnames'),bld=bld)
from 입구쓰기 import SITE
for k,(x,y,zz,p) in SITE.items():
    i,j=zz//4,x//4; o=min((np.hypot(x-a[0],zz-a[2]),q) for q,a in SITE.items() if q!=k); print(k,p,x,zz,'지은 것까지',round(d[i,j]),'가까운 사당',round(o[0]),o[1],'높이차',r[i,j],'나무',round(tr[i,j],2),'물',round(wd[i,j]))
