"""③ Write the ridge plateau rock into the world (rock only; trails/bridge are separate)."""
import sys,math; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from ridge_geo import *
G=np.load('/home/claude/r2/g.npy')[BOX[1]:BOX[3]+1,BOX[0]:BOX[2]+1].astype(float)
T,I=build(G)
np.save('/home/claude/r2/log/ridge_target.npy',T)
B={n:gid(n) for n in ['stone','andesite','tuff','gravel','cobblestone','snow_block','coarse_dirt','dirt','grass_block','calcite','diorite']}
def strata(x,y,z):
    k=(y+int(2*noise(x,z,0.8)))%11
    return B['andesite'] if k in (3,4) else B['tuff'] if k==8 else B['diorite'] if (k==6 and (x+z)%3==0) else B['stone']
def edit(x,z,g,col):
    i,j=z-BOX[1],x-BOX[0]; t=int(T[i,j]); g0=int(G[i,j])
    if t<=g0: return
    s=I['s'][i,j]; f=s/L; lat=I['lat'][i,j]; w=I['w'][i,j]; north=I['north'][i,j]
    base=min(g,g0)
    for y in range(base+1,t+1): col[y+64]=strata(x,y,z)
    col[t+65:]=0
    flat=(lat<=w) and not north
    n=noise(x,z,1.9)
    if t-g0<=14 and not flat:                       # talus apron
        col[t+64]=B['snow_block'] if (f<0.25 and n>0.1) else B['gravel'] if n<-0.3 else B['cobblestone'] if n>0.55 else B['andesite']
    elif flat:
        if f<0.30:   col[t+64]=B['snow_block'] if n>-0.55 else B['stone']
        elif f<0.62: col[t+64]=B['snow_block'] if n>0.75 else B['coarse_dirt'] if n>0.2 else B['gravel'] if n<-0.6 else B['stone']
        else:
            col[t+64]=B['grass_block'] if n>-0.5 else B['coarse_dirt']
            if t-1>g0: col[t+63]=B['dirt']
            if t-2>g0 and n>0: col[t+62]=B['dirt']
    else:
        col[t+64]=B['snow_block'] if (north and n>0.3) else strata(x,t,z)
if __name__=='__main__':
    edit_area('툰드라바람_연결고원',BOX,edit)
