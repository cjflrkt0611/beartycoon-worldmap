"""던6 빙하 동굴: 눈꽃고리 성소 남쪽 들머리 안, 바닥에서 솟은 얼음이 가운데가 갈라진 문"""
from 틀 import *
O=(4440,50,535); A=rdw(4440,4535,535,625,50,112); V=A.copy(); l=L_(V,O,4487,64,579,'south'); n3=noise((60,60,60),1.7,6); N=lambda u,h,v:n3[(h+20)%60,(v+30)%60,(u+30)%60]
from scipy.interpolate import interp1d
M=np.zeros((23,30,17),np.int8); K=lambda u,h,v:(u+11,h+1,v+8)
def 얼음(b,d,ln,r):
    b=np.array(b,float); d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,0,1.]); a/=np.linalg.norm(a); c=np.cross(d,a)
    for i,j,k in np.ndindex(M.shape):
        q=np.array([i-11,j-1,k-8])-b; t=q@d
        if not -2<=t<=ln: continue
        x,y=abs(q@a),abs(q@c); hx=max(x,x*.5+y*.866); rr=r if t<ln*.6 else r*(1-(t-ln*.6)/(ln*.4))+.2
        if hx<=rr: M[i,j,k]=max(M[i,j,k],2 if hx<rr-1.1 else 1)
얼음((-3.6,-1,0),(-.13,1,.02),19,3.9); 얼음((3.7,-1,.3),(.16,1,0),16.5,3.7); 얼음((0,-1,.8),(-.05,1,.05),14.5,3.4)
얼음((-6.4,-1,-1.2),(-.38,1,-.12),10,2.1); 얼음((6.6,-1,-.8),(.42,1,-.1),8.5,2.0); 얼음((-6.2,-1,2.4),(-.3,1,.35),8,1.7); 얼음((6.2,-1,2.4),(.25,1,.4),11,1.9)
W=interp1d([-1,0,6.5,8.5,11,14,18,30],[3.2,3.5,3.4,2.7,1.7,1.0,.6,.5]); X=interp1d([-1,5,8,10,12.5,15,18,30],[0,0,.2,-.7,.3,-.5,.1,.1])
for i,j,k in np.ndindex(M.shape):
    if not M[i,j,k]: continue
    u,h,v=i-11,j-1,k-8; e=abs(u-float(X(h)))-float(W(h))-.35*N(u,h,v)*(h>7)
    if e<=0 and h>=0: continue
    if h<0 and l.soft(u,h,v): continue
    n='blue_ice' if e<1.15 else 'packed_ice' if N(u,h,v)<.75 else 'light_blue_concrete' if 0 else 'snow_block' if N(u,h,v)>1.5 else 'packed_ice'
    if e<1.15 and h in(3,8,12) and abs(v)<=1 and (h+u)%2==0: n='sea_lantern'
    if l.soft(u,h,v) or h<0: l.s_(u,h,v,n)
for u in range(-10,11):                                   # 얼음 턱에 쌓인 눈
    for v in range(-7,8):
        for h in range(20,2,-1):
            if l.g(u,h,v) in('packed_ice',) and l.air(u,h+1,v) and V[l.idx(u,h,v)]!=A[l.idx(u,h,v)]:
                if N(u,h,v)>-.1: l.s_(u,h+1,v,'snow',layers=str(1+int((N(u,h,v)+1)*1.3)%4))
                break
r=np.random.default_rng(6)                                # 바닥으로 뻗은 금: 파란 얼음을 바닥과 같은 높이로
for a0 in(-150,-118,-92,-60,-28,28,152):
    u,v,a=0.,0.,np.radians(a0)
    for t in range(15):
        a+=r.normal()*.28; u+=np.cos(a); v+=np.sin(a); q=(int(round(u)),-1,int(round(v)))
        if not l.soft(*q) and l.soft(q[0],0,q[2]) and l.g(*q) not in('packed_ice','blue_ice'): l.s_(*q,'blue_ice' if t<7 else 'packed_ice')
PO=((4487,64+3.9,579),2.7,3.8,(.35,.8,1.),'z'); POT=l.w(0,0,0)
if __name__=='__main__': 던마무리(l,V,A,O,'던6','갈라진얼음',[('시안 · 계단에서',눈(l,1,1.0,-24),눈(l,0,8,0),72),('시안 · 정면',눈(l,0,1.7,-14),눈(l,0,7.6,0),86),('시안 · 안쪽에서 비스듬히',눈(l,-15,1.7,11),눈(l,0,7,0),74)],False,PO)
