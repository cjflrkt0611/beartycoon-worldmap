"""깎이지 않고 남은 조각(탑·톱니), 보호 구역 모양과의 관계, 곧은 경계."""
from 공통 import *
import collections
from scipy.ndimage import distance_transform_cdt as cdt
def runs(M,dirs,mn):
    """M: 경계 칸(2D). dirs 방향으로 이어진 길이 mn↑ 목록"""
    o=[]
    for dz,dx in dirs:
        L=np.zeros(M.shape,int); H,W=M.shape
        for z in range(H):
            pz=z-dz
            if 0<=pz<H: p=np.roll(L[pz],dx) if dx else L[pz]; L[z]=np.where(M[z],p+1,0)
            else: L[z]=M[z]
        for z,x in np.argwhere(L>=mn):
            if not (0<=z+dz<H and 0<=x+dx<W and M[z+dz,x+dx]): o.append((int(L[z,x]),dz,dx,int(x),int(z)))
    return sorted(o)[::-1]
for t in ('바람','새벽'):
    ks=[k for k in B if k[:2]==t]; d=np.load(TMP/f'{t}_땅.npz'); H0,H1,AT=d['H0'],d['H1'],d['AT']; X0,Z0=int(d['x0']),int(d['z0']); TR=np.zeros(H0.shape,bool); TN=np.zeros(H0.shape,'U14'); 
    for k in ks:
        V=get(k,'후'); s=np.s_[B[k][2]-Z0:B[k][3]-Z0,B[k][0]-X0:B[k][1]-X0]; m=C.tables()['tree'][V]; TR[s]=m.any(0); nm=np.array(io.REG.names); TN[s]=np.where(m.any(0),nm[np.take_along_axis(V,np.argmax(m,0)[None],0)[0]],'')
    e=H1-H0; low=e<=-4; keep=e==0
    # 남은 칸이 낮아진 칸과 붙은 경계: 실제로 단차 4칸↑ 생긴 곳
    ed=np.zeros(H0.shape,bool); drop=np.zeros(H0.shape,int)
    for r in ((1,0),(-1,0),(0,1),(0,-1)):
        n1=np.roll(H1,r,(0,1)); n0=np.roll(H0,r,(0,1)); q=np.roll(low,r,(0,1))&keep&(H1-n1>=4)&(H1-n1>H0-n0+3); ed|=q; drop=np.maximum(drop,np.where(q,H1-n1,0))
    dt=cdt(~TR,'taxicab'); da=cdt(~AT,'taxicab'); c=collections.Counter(np.where(dt[ed]==4,'나무 마름모 4칸',np.where(da[ed]==8,'인공 마름모 8칸','그 밖')).tolist()); print(t,'새 단차 4칸↑가 생긴 남은 칸',int(ed.sum()),dict(c)); print('  무작위 띠에서 나무 4칸인 비율',round(float((dt[keep&ndi.binary_dilation(low,iterations=8)]==4).mean()),2))
    print('  그 나무 종류',collections.Counter(TN[TR&ndi.binary_dilation(low,iterations=8)].tolist()).most_common(6))
    # 남은 조각: 새 단차로 둘레 60%↑ 싸인 덩어리
    cl=ndi.binary_dilation(low,iterations=1); isl=(~cl)|ed; lb,k=ndi.label(keep&~ndi.binary_dilation(low,iterations=0)); sz=np.bincount(lb.ravel()); rows=[]
    for j,sl in enumerate(ndi.find_objects(lb),1):
        if 4<=sz[j]<=260:
            s=np.s_[max(sl[0].start-2,0):sl[0].stop+2,max(sl[1].start-2,0):sl[1].stop+2]; m=lb[s]==j; ring=ndi.binary_dilation(m)&~m; dd=H1[s][m].mean()-H1[s][ring]; fr=(dd>=4).mean()
            if fr>.6: z,x=np.nonzero(m); i=np.argmax(H1[s][m]); rows.append((int(sz[j]),round(float(np.median(dd)),1),round(float(fr),2),(int(x[i]+s[1].start+X0),int(H1[s][m].max()+1),int(z[i]+s[0].start+Z0))))
    rows.sort(key=lambda r:-r[1]); print('  외딴 남은 조각',len(rows),*['\n   칸 %d 둘레보다 %s 높음 싸임 %s 자리 %s'%r for r in rows[:14]])
    for nme,di,mn in (('축에 나란한',((0,1),(1,0)),12),('45도',((1,1),(1,-1)),7)):
        # 축 방향은 (0,1)을 전치로
        o=[]
        if mn==12: o=[(l,'z',x,z) for l,_,_,x,z in runs(ed,((1,0),),mn)]+[(l,'x',z,x) for l,_,_,x,z in runs(ed.T,((1,0),),mn)]
        else: o=[(l,('\\' if dx>0 else '/'),x,z) for l,dz,dx,x,z in runs(ed,di,mn)]
        o.sort(reverse=True); print('  곧은 새 단차 경계',nme,mn,'칸↑:',len(o),'곳 합',sum(q[0] for q in o),[(q[0],q[1],q[2]+X0,int(H1[q[3],q[2]])+1,q[3]+Z0) for q in o[:14]])
