import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
from w1na_lut import lut_for
def view(G,GN,F,lut,ox,oz,tx,tz,az,dist,up,W=640,H=300,fov=70):
    """az: 카메라가 바라보는 방향(도, 0=남 +z, 90=서 -x, 180=북, 270=동) → 카메라는 반대편"""
    a=np.radians(az); dx,dz=-np.sin(a),np.cos(a)
    cx,cz=tx-dx*dist, tz-dz*dist
    ix,iz=int(cx)-ox,int(cz)-oz
    ix=min(max(ix,0),G.shape[1]-1); iz=min(max(iz,0),G.shape[0]-1)
    cy=float(max(G[iz,ix],F[iz,ix]))+up
    th=float(G[tz-oz,tx-ox])
    pitch=np.degrees(np.arctan2(th-cy+15,dist))
    return eye(G,GN,F,lut,ox,oz,(cx,cy,cz),az,pitch,W=W,H=H,fov=fov,maxd=900), (int(cx),int(cy),int(cz))
