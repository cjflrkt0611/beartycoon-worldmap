from terrain_io import *
from math import hypot,sin
box=(1720,4346,1882,4499)
def grade(x,z,old,col):
    d=hypot(max(1751-x,0,x-1850),max(4372-z,0,z-4471))
    w=max(0,1-d/(16+4*sin(z*.105)+3*sin(x*.09)))
    road=1851<=x<=1881 and abs(z-4430)<=3
    if not w and not road:return
    if x==1882:return
    y=round(old+(81-old)*w*w*(3-2*w))
    if road:y=81+int(x>=1876)
    inside=d==0
    if not inside and not road and (y==old or np.any(col[old+65:]!=0)):return
    col[min(old,y)+64:y+64]=getid('dirt')
    col[y+64]=getid('dirt_path' if road else 'grass_block'); col[y+65:]=0
if __name__=='__main__':
    a,b=edit_area('학원',box,grade)
    assert np.all(b[4372-box[1]:4472-box[1],1751-box[0]:1851-box[0]]==81)
    plot('학원',a,b,box,4430)
