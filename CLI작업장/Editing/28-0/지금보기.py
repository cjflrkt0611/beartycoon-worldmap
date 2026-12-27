"""세 지역 지금 모습(읽기만): 위에서 본 지도와 건물 번호"""
import sys,json; sys.path.insert(0,'../26-0'); from 공통 import *
PV8=WS/'Preview/28-0'; E8=Path(__file__).resolve().parent
BX={'새벽녘':(2540,3760,2780,3700),'엘프':(840,2400,2700,4200),'화산':(700,1500,700,1760)}; D=json.load(open(WS/'QA/22-8/건물재기.json',encoding='utf8'))
n=sys.argv[1]; x0,x1,z0,z1=BX[n]; V=C.load_box(Path(L.AR),x0,x1,z0,z1,-64,250); print(n,V.shape); T=C.tables()
np.savez_compressed(E8/f'지금_{n}.npz',v=(lambda q:q[1].reshape(V.shape).astype(np.uint16))(np.unique(V,return_inverse=True)),keys=np.array([io.REG.keys[k] for k in np.unique(V)]))
im=shade(V); D_=ImageDraw.Draw(im); s=1400/max(im.size); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); D_=ImageDraw.Draw(im)
for e in D:
    x,y,z=e['자리']; w,h,l=e['크기']
    if x0<x<x1 and z0<z<z1: D_.rectangle(((x-w/2-x0)*s,(z-l/2-z0)*s,(x+w/2-x0)*s,(z+l/2-z0)*s),outline=(255,30,30),width=2); D_.text(((x-x0)*s,(z-z0)*s),str(e['번호']),font=F(17),fill='white',stroke_width=2,stroke_fill='black',anchor='mm')
im.save(PV8/f'_지금_{n}_위.png')
g=ground(V)-64; np.save(E8/f'_땅_{n}.npy',g.astype(np.int16))
