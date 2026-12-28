"""눈높이 그림: 눈.py 전|후 이름 ex ey ez lx ly lz [화각]"""
import sys; sys.path[:0]=["검토"]
from 언덕공통 import *; from 그림도구 import Sc,pic
w,out=sys.argv[1:3]; e=list(map(float,sys.argv[3:6])); q=list(map(float,sys.argv[6:9])); fov=float(sys.argv[9]) if len(sys.argv)>9 else 70; F=load({'전':'_언덕.npy','후':'_언덕_후.npy','손질':'_언덕_후2.npy'}[w]); R=70; cx,cz=int((e[0]+q[0])/2),int((e[2]+q[2])/2); x0,x1,z0,z1=max(cx-R,X0),min(cx+R,X0+1400),max(cz-R,Z0),min(cz+R,Z0+1420); s=Sc(T_[np.array(F[40:224,z0-Z0:z1-Z0,x0-X0:x1-X0])],(x0,-24,z0)); pic(s,e,q,fov,size=(820,540),title=f'{w} {out}').save(f'검토/눈_{out}_{w}.png')
