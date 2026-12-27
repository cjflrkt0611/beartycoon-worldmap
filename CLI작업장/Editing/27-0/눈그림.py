"""새 구조 눈높이 그림. 눈그림.py <이름> [npz]"""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path.insert(0,str(H_.parents[0]/'24-1')); from 빛그림 import *
PVV=W/'Preview/27-0'; f=sys.argv[2] if len(sys.argv)>2 else '새_피라미드안'; d=np.load(H_/f'{f}.npz')
def ids(keys):
    o=[]
    for k in keys:
        k=str(k); n=k.split('[')[0].split(':')[-1]; pr=dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {}; o.append(io.REG.get(n,**pr))
    return np.array(o,np.int32)
VV=ids(d['keys'])[d['v']]; EM['campfire']=(1.,.5,.12); EM['soul_campfire']=(.1,.7,.9); EM['candle']=(.6,.35,.1); EM['ochre_froglight']=(1.,.72,.25)
SH={'우물':((-12,5.7,17),(4,16,-14),85),'우물위':((0,30,24),(0,34,-20),95),'올려봄':((3,5.7,14),(0,50,-2),80),'발코니':((-24,25.7,25),(20,23,-10),85),'물의전당':((-47,5.7,1),(-80,6,-1),80),'성소':((0,5.7,-51),(0,8,-82),80),'배의전당':((49,5.7,-6),(74,7,3),85),'대회랑':((-35,26.7,-21),(-35,60,15),75),'왕의방':((3,65.7,18),(0,69,-14),85),'왕천장':((-6,65.7,12),(2,82,-6),85),'별의방':((9,85.7,0),(-6,90,0),100),'항아리':((-32,25.7,32),(-40,25,40),85),'곡식':((32,25.7,32),(38,25.5,38),85),'왕비':((-32,25.7,-32),(-38,25,-39),85),'공물':((32,25.7,-32),(39,25,-39),85),'전당':((0,5.7,69),(0,9,30),80),'오름':((83,5.7,16),(66,20,16),80)}
def go(n):
    e,l,fv=SH[n]; e=np.array(e,float); l=np.array(l,float); lo=np.minimum(e,l)-14; hi=np.maximum(e,l)+14
    if n in('우물','우물위','올려봄','발코니'): lo=np.array([-30,-2,-30.]); hi=np.array([30,66,30.])
    x0,y0,z0=[int(q) for q in lo]; x1,y1,z1=[int(q) for q in hi]; m=M.__new__(M); m.V=VV[y0+64:y1+65,z0+170:z1+171,x0+170:x1+171]; m.X,m.Z,m.Y0=0,0,0
    o=np.array([x0,y0,z0],float); im=shot(m,e-o,l-o,size=(640,460),fov=fv,sunc=(0,0,0),amb=(.20,.19,.17),glow=.9,sky=((20,18,16),(20,18,16)),title=n); return im
if __name__=='__main__':
    for n in sys.argv[1].split(','): go(n).save(H_/f'_눈_{n}.png')
