"""던9 심연 균열: 별똥별 구덩이 바닥, 큰 운석 남쪽 면이 쪼개져 보랏빛이 새는 틈. 양옆에서 검은 돌이 떠받침"""
from 틀 import *
O=(2840,-44,1570); A=rdw(2840,2920,1570,1660,-44,36); V=A.copy(); l=L_(V,O,2878,-25,1614,'south'); n3=noise((70,70,70),1.7,9); N=lambda u,h,v:n3[(h+20)%70,(v+35)%70,(u+35)%70]
from scipy.interpolate import interp1d
n5=noise((30,20),(2.6,1.6),4)
W=interp1d([-1,0,3,7,9,12,15,18,40],[2.7,3.1,3.2,2.9,2.1,1.2,.8,.5,.4]); X=interp1d([-1,4,7,9.5,12,14.5,17,40],[0,0,.3,-.6,.5,-.7,.2,.2])
B=lambda u,h,v:'blackstone' if N(u,h,v)>-.75 else 'smooth_basalt' if N(u,h,v)>-1.5 else 'obsidian'
for u in range(-9,10):                                     # 앞바닥을 고르게(발 높이 0), 원래 바닥 재료로
    for v in range(-11,1):
        d=np.hypot(max(abs(u+.3*np.sin(v))-5.5,0),max(-v-8,0)); hi=int(d*1.1+.4*N(u,3,v)*(d>0)); hi=max(hi,0)
        for h in range(hi,hi+4 if d>0 else 12):
            if l.g(u,h,v) in('stone','andesite','tuff','dirt','coarse_dirt','gravel','deepslate','grass_block','cobbled_deepslate','blackstone','smooth_basalt','basalt','crying_obsidian','obsidian') and (d<=2.5) and v<0: l.s_(u,h,v,'air')
        if d<4:
            for h in(-1,-2,-3): 
                if l.soft(u,h,v): l.s_(u,h,v,'tuff' if N(u,h,v)>.2 else 'deepslate' if N(u,h,v)>-.8 else 'blackstone')
for u in range(-10,11):                                    # 운석 앞면을 더 솟게: 갈라지며 들린 두 어깨
    for h in range(0,19):
        for v in range(-1,9):
            top=15.5-.10*(u+1.5)**2-.32*max(v-3,0)**1.5+1.6*N(u,0,v); fr=-.4+.05*abs(u)**1.55+.16*max(h-7,0)+.5*N(u,h,0)
            if h<top and v>=fr and l.soft(u,h,v): l.s_(u,h,v,B(u,h,v))
for v in range(-2,8):                                      # 틈
    s=1 if v<=4 else 1-(v-4)*.2
    for u in range(-6,7):
        for h in range(0,24):
            e=abs(u-float(X(h)))-float(W(h))*s-.3*N(u,h,v)*(h>7)
            if e<=0: l.s_(u,h,v,'air')
            elif e<1.05 and not l.soft(u,h,v): l.s_(u,h,v,'crying_obsidian' if n5[h+3,v+5]>.55 else 'obsidian')
            if e<=0 and h==0 and l.soft(u,-1,v): l.s_(u,-1,v,'obsidian')
for u in range(-5,6):                                      # 틈 안쪽 끝에서 새어 나오는 빛
    for h in range(0,20):
        e=abs(u-float(X(h)))-float(W(h))
        if e<=.3 : l.s_(u,h,8,'purple_stained_glass' if e<-.9 or h<9 and e<-.4 else 'crying_obsidian'); l.s_(u,h,9,'pearlescent_froglight',axis='h')
for u in range(-6,7):
    for h in range(7,20):
        if l.soft(u,h,9) and abs(u-float(X(h)))<float(W(h))+1.9: l.s_(u,h,9,'obsidian')
# 바닥 금: 유리로 덮어 발이 빠지지 않음
rg=np.random.default_rng(9); 
for a0,n,w0 in((-92,11,1.25),(-140,8,.7),(-38,9,.7)):
    u,v,a=0.,-1.,np.radians(a0)
    for t in range(n*2):
        a+=rg.normal()*.22-(a-np.radians(a0))*.1; u+=np.cos(a)*.5; v+=np.sin(a)*.5; w=w0*(1-t/(n*2.2))
        for du in(-1,0,1):
            q=(int(round(u+du)),int(round(v)))
            if abs(q[0]-u)<=max(w,.5) and not l.soft(q[0],-1,q[1]) and l.soft(q[0],0,q[1]) and not l.soft(q[0],-2,q[1]): l.s_(q[0],-1,q[1],'purple_stained_glass'); l.s_(q[0],-2,q[1],'pearlescent_froglight',axis='h')
def 돌기둥(b,t,r):                                         # 떠받친 네모 검은 돌
    b=np.array(b,float); t=np.array(t,float); d=t-b; L=np.linalg.norm(d); d/=L; a=np.cross(d,[0,0,1.]); a/=np.linalg.norm(a); c=np.cross(d,a); lo=np.floor(np.minimum(b,t)-r-1).astype(int); hi=np.ceil(np.maximum(b,t)+r+1).astype(int)
    for u in range(lo[0],hi[0]+1):
        for h in range(max(lo[1],-2),hi[1]+1):
            for v in range(lo[2],hi[2]+1):
                q=np.array([u,h,v])-b; k=q@d
                if 0<=k<=L and max(abs(q@a),abs(q@c))<=r*(1-.25*k/L) and not(abs(u)<=3 and 0<=h<=7): l.s_(u,h,v,'polished_blackstone_bricks' if .14<k/L<.86 and not .44<k/L<.56 else 'polished_blackstone')
돌기둥((-7.6,-1,-4.2),(-2.6,13.2,-.6),1.35); 돌기둥((7.8,-1,-4.0),(2.8,12.0,-.6),1.35)
돌기둥((-9.0,-1,-1.6),(-6.4,8.4,.8),1.0); 돌기둥((9.2,-1,-1.2),(6.6,9.4,.8),1.0)
for u,h in((-5,0),(5,0)):
    for v in(-9,): 
        if l.soft(u,0,v) and not l.soft(u,-1,v): l.s_(u,0,v,'polished_blackstone'); l.lamp(u,1,v,False,'soul_lantern')
for p in((-4,-6),(5,-5),(-6,-7),(4,-8),(6,-3)):
    if l.soft(p[0],0,p[1]) and not l.soft(p[0],-1,p[1]) and l.g(p[0],-1,p[1])!='purple_stained_glass': l.s_(p[0],0,p[1],'amethyst_cluster',facing='up',waterlogged='false')
PO=((2878,-25+3.9,1614-3),2.6,3.7,(.62,.22,1.),'z'); POT=l.w(0,0,3)
GD.EM['pearlescent_froglight']=(.55,.35,.62); GD.EM['crying_obsidian']=(.10,.02,.20); GD.EM['purple_stained_glass']=(.34,.12,.52)
if __name__=='__main__': 던마무리(l,V,A,O,'던9','심연균열',[('시안 · 구덩이 남쪽 비탈에서',눈(l,1,9.5,-17),눈(l,0,5.5,0),72),('시안 · 정면',눈(l,0,1.7,-11),눈(l,0,7,0),92),('시안 · 비스듬히',눈(l,5.5,2.2,-10.5),눈(l,-1.5,6.8,0),88)],False,PO)
