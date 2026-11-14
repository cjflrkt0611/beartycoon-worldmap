"""Boss basin geometry (shared by edit + checks)."""
import numpy as np, math, sys
sys.path.insert(0,'/home/claude/r2/scripts')
CX,CZ=1770,3852
FLOOR=67; WATER=66
g=np.load('/home/claude/r2/g.npy',mmap_mode='r')
# protected features (hard): summit 9x9 pads, sakura shelf+pond box, west cave branch, east branch
PROT_BOX=[(1745,3771,1753,3779),(1834,3783,1842,3791),(1836,3828,1952,3906)]
PROT_PT=[(1707,3718,12),(1844,3865,6)]
def protected(x,z,pad=0):
    for x0,z0,x1,z1 in PROT_BOX:
        if x0-pad<=x<=x1+pad and z0-pad<=z<=z1+pad: return True
    return any(math.hypot(x-a,z-b)<=r+pad for a,b,r in PROT_PT)
def _limits(k=10,m=3):
    P=[]
    for x0,z0,x1,z1,y in [(1745,3771,1753,3779,246),(1834,3783,1842,3791,235)]:
        for x in range(x0,x1+1):
            for z in range(z0,z1+1): P.append((x,z,y))
    for x in range(1836,1953):
        for z in (3828,3906): P.append((x,z,int(g[z,x])))
    for z in range(3828,3907): P.append((1836,z,int(g[z,1836])))
    P+= [(1707,3718,157),(1844,3865,135)]
    P=np.array(P,float); th=np.radians(np.arange(0,360,2.0)); out=[]
    for t in th:
        r=np.arange(20,90,0.25); bx=CX+r[:,None]*np.cos(t); bz=CZ+r[:,None]*np.sin(t)
        d=np.hypot(bx-P[:,0],bz-P[:,1]); need=(P[:,2]-67)/k+m
        bad=np.flatnonzero(~(d>=need).all(axis=1)); out.append(r[bad[0]]-0.25 if len(bad) else 90)
    return th,np.array(out)
TH,RLIM=_limits()
def rlim(t): return float(np.interp(t%(2*math.pi),np.append(TH,2*math.pi),np.append(RLIM,RLIM[0])))
GAP=math.pi; GAPW=math.radians(26)   # west: arena leans on the rock wall, no moat
def angdiff(a,b): return abs((a-b+math.pi)%(2*math.pi)-math.pi)
def r_design(t):
    return 51+2.6*math.sin(2*t+0.7)+2.0*math.sin(3*t+2.1)+1.3*math.sin(5*t+0.4)+4.5*math.sin(t)**2
def r_wall(t): return min(r_design(t),rlim(t)-1.0)
def tight(t): return r_design(t)>rlim(t)-6
def moat_w(t):
    a=angdiff(t,GAP)
    if a<GAPW: return 0.0
    return (5.2+1.1*math.sin(4*t+1))*min(1,(a-GAPW)/math.radians(6)+0.55)
def nz(x,z): return math.sin(x*.37+z*.21)*math.cos(z*.29-x*.13)*1.6
def nz2(x,z): return math.sin(x*.113+z*.071+1.3)+0.6*math.sin(x*.31-z*.27)+0.35*math.sin(x*.71+z*.53)
def polar(x,z):
    dx,dz=x-CX,z-CZ; return math.hypot(dx,dz),math.atan2(dz,dx)%(2*math.pi)
