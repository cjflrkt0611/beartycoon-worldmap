"""새 리전 가까이 눈높이 그림. 가까이.py <이름> x0 x1 z0 z1 y0 y1 ex ey ez lx ly lz"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
def box(d,*b): return C.load_box(d,*b)
class U:   # 새 리전이 있으면 새 것, 없으면 정본
    def __truediv__(s,n): q=Path('새리전')/n; return q if q.exists() and not OLD else Path(L.AR)/n
OLD='--옛' in sys.argv; a=[x for x in sys.argv[1:] if not x.startswith('--')]; n=a[0]; x0,x1,z0,z1,y0,y1=map(int,a[1:7]); e=tuple(map(float,a[7:10])); l=tuple(map(float,a[10:13]))
V=C.load_box(U(),x0,x1,z0,z1,y0,y1); im=C.eye_img(V,(x0,y0,z0),e,l,size=(760,460),fov=75,maxd=160); im=im if isinstance(im,Image.Image) else Image.fromarray(im); label(im,n); im.save(f'../../Preview/30-0/_가_{n}.png')
