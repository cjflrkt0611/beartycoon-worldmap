"""② S plateau: rebuild the south cliff face as clean rock.
Removes old W05 stair-flight notches, ChatGPT spiral remains and the isolated Y211–213 columns left by its 옛진입A fill."""
import sys,math; sys.path.insert(0,'/home/claude/r2/scripts')
from ed import *
from ridge_geo import noise
BOX=(4928,2276,5128,2382)
W05G=np.load('/home/claude/work/rb_ground.npy',mmap_mode='r')
CUR=np.load('/home/claude/r2/ng.npy',mmap_mode='r')
from scipy import ndimage
_RX=[4928,4945,4990,5040,5075,5100,5115,5128]; _RZ=[2290,2292,2289,2287,2296,2304,2316,2324]
def zr(x): return float(np.interp(x,_RX,_RZ))+2.0*math.sin(x/19)+1.2*math.sin(x/7.3)
_b=(BOX[0]-20,BOX[1]-20,BOX[2]+20,BOX[3]+20)
_W=np.array(W05G[_b[1]:_b[3]+1,_b[0]:_b[2]+1]).astype(float)
_F=ndimage.uniform_filter(ndimage.minimum_filter(_W,size=31),size=15)
def footref(x,z): return _F[z-_b[1],x-_b[0]]
def rimY(x):
    z=int(zr(x)); return int(np.median(CUR[z-16:z-8,x]))
NATS=set(i for i,n in enumerate(names) if n in ('stone','andesite','tuff','diorite','granite','dirt','grass_block','gravel','coarse_dirt','deepslate','cobblestone','mossy_cobblestone','calcite') or n.endswith('_ore'))
ST,AN,TU,GR,DI=gid('stone'),gid('andesite'),gid('tuff'),gid('grass_block'),gid('dirt')
Tarr=np.zeros((BOX[3]-BOX[1]+1,BOX[2]-BOX[0]+1),int)
def face(x,z):
    k=2.9+0.45*math.sin(x/11.0)+0.35*noise(x,z,2.2)
    return rimY(x)-k*(z-zr(x))+1.2*noise(x,z,1.4)
def edit(x,z,g,col):
    if z<=zr(x):
        if z<zr(x)-12 or CUR[z,x]>=rimY(x)-2: return
        t=rimY(x)
        for y in range(55,t+1):
            if col[y+64] not in NATS: col[y+64]=ST
        col[t+65:]=0; col[t+64]=GR; col[t+63]=DI; col[t+62]=DI
        return
    wx=min(1,max(0,(x-BOX[0])/14))*min(1,max(0,(BOX[2]-x)/14))*min(1,max(0,(BOX[3]-z)/8))
    if wx<=0: return
    foot=int(round(min(W05G[z,x],footref(x,z)+3)))
    tgt=max(foot,face(x,z))
    cur=int(CUR[z,x])
    t=int(round(cur+(tgt-cur)*wx))
    Tarr[z-BOX[1],x-BOX[0]]=t
    for y in range(55,t+1):
        if col[y+64] not in NATS: col[y+64]=AN if ((y+int(2*noise(x,z,.8)))%9) in (2,3) else TU if (y%13==7) else ST
    col[t+65:]=0
    flat=t-foot<=2
    col[t+64]=GR if flat else (AN if noise(x,z,2.7)>0.3 else ST)
    if flat and t-1>=55: col[t+63]=DI
if __name__=='__main__':
    edit_area('바람S_남벽복원',BOX,edit)
    np.save('/home/claude/r2/log/sface_T.npy',Tarr)
