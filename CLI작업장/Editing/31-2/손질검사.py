"""손질 뒤 정본을 다시 읽어 숲마을→고목 걷기, 밑동, 등 밝기, 두그루 집 통로를 잼(읽기만)"""
import sys; sys.path[:0]=['../28-0','../26-0','../../Source']; from 짓기 import *; from 마무리도구 import *; from pathlib import Path; from collections import deque; import 공통 as CC
X0,Y0,Z0=1000,-30,2690; V=CC.C.load_box(Path(CC.L.AR),X0,1440,Z0,2960,Y0,40); TT=C.tables(); nx=lambda i:io.REG.names[int(i)]
N=Nm(V); ps=(TT['air']|TT['plant'])[V]|N.isin(['moss_carpet','leaf_litter','vine'])|N.end(('_door','_carpet','_fence_gate'))|N.isin(['hanging_roots','lily_pad']); fl=TT['fluid'][V]; ps&=~fl; ps&=~N.isin(['lantern']); H,Z,X=V.shape; fl_=~ps&~fl&~N.end(('_fence','_wall','_pane'))
st=np.zeros(V.shape,bool); st[1:-1]=fl_[:-2]&ps[1:-1]&ps[2:]                      # 발 칸
def near(x,y,z,r=2):
    a=np.argwhere(st[max(y-Y0-3,0):y-Y0+5,z-Z0-r:z-Z0+r+1,x-X0-r:x-X0+r+1]); b=a[np.abs(a-[3,r,r]).sum(1).argmin()]; return (int(b[0]+max(y-Y0-3,0)),int(b[1]+z-Z0-r),int(b[2]+x-X0-r))
s=near(1346,-5,2785); D={s:0}; q=deque([s])
while q:
    y,z,x=q.popleft()
    for a,b in((1,0),(-1,0),(0,1),(0,-1)):
        for d in(0,1,-1):
            n=(y+d,z+a,x+b)
            if 0<n[0]<H-3 and 0<=n[1]<Z and 0<=n[2]<X and st[n] and n not in D and not(d==1 and not ps[y+2,z,x]) and not(d==-1 and not ps[y+1,z+a,x+b]): D[n]=D[(y,z,x)]+1; q.append(n)
for t,p in(('폭포 쪽 뭍',(1212,-6,2782)),('고목 남문 앞',(1022,-7,2906)),('고목 남문 안',(1021,-6,2880)),('두그루 집 앞방',(1412,-3,2709)),('두그루 둘째 방',(1421,-3,2709))):
    k=[D.get(c) for c in[near(*p)]]; print(t,'걸음',k)
