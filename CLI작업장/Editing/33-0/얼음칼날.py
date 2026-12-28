"""33-0 얼음 칼날 다듬기 안. 인자 가|나|다 → 합_얼음칼날_<안>.npz + 그림. 정본 쓰기 없음(고르신 뒤)"""
from 도구 import *; k=sys.argv[1]; b=(3560,3800,290,412,20,176); A=rdw(*b); O=(b[0],b[4],b[2]); B=Bd(A,O); V=B.V; n=names(A); X0,Y0,Z0=O; H,Z,X=V.shape
ice=np.isin(n,['packed_ice','blue_ice','ice']); lb,m=ND.label(ice,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; o=np.argsort(-sz)[:2]; big=np.isin(lb,o)
g=hmap(np.where(ice,AIR,A),O); yy,zz,xx=np.mgrid[b[4]:b[5],b[2]:b[3],b[0]:b[1]].astype(np.float32); rn=np.random.default_rng(3); ns=ND.gaussian_filter(rn.normal(0,1,V.shape),2.2); ns/=ns.std()
near=(xx>3600)&(xx<3760)&(zz>325)&(zz<395)
if k!='나':                   # 두 덩이와 곁에 붙은 얼음 부스러기를 모두 걷음(땅속 얼음은 눈으로 덮인 곳만 둠)
    V[ice&near]=AIR
    for y,z,x in np.argwhere(ice&near):
        if y+Y0<=g[z,x]: V[y,z,x]=B.id('stone')
def blade(p,q,W0,T0,rot,sag=0.,edge=.80,fil=None):
    """p 밑동, q 끝. 납작한 마름모 단면이 끝으로 가며 한 점으로 모임"""
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); e=(q-p)/L; up=np.array([0,1,0.]); w1=np.cross(np.cross(e,up),e); w1/=np.linalg.norm(w1); w2=np.cross(e,w1); w=np.cos(rot)*w1+np.sin(rot)*w2; t=np.cross(e,w); d=np.stack([xx-p[0],yy-p[1],zz-p[2]],-1); s=d@e/L
    c=sag*4*np.clip(s,0,1)*(1-np.clip(s,0,1)); a=d@w-c*L*.0-sag*L*.0-c; th=d@t; f=np.clip(1-s,0,1); Wd=W0*f**.82*(1-.22*np.exp(-(s/.07)**2)); Td=np.maximum(T0*f**.7,.62)
    q_=np.abs(a)/np.maximum(Wd,.5)+np.abs(th)/Td; so=(s>-.12)&(s<1.0)&(q_<1.0); so|=(s>.3)&(s<.995)&(np.abs(a)<np.maximum(Wd*.45,.55))&(np.abs(th)<.58)
    lb_,kk=ND.label(so,np.ones((3,3,3))); z_=np.bincount(lb_.ravel()); z_[0]=0; so=lb_==z_.argmax(); u=np.abs(a)/np.maximum(Wd,.5)
    bl=B.id('blue_ice'); pk=B.id('packed_ice'); ic=B.id('ice'); m_=np.where((u<.16)|((u<.30)&(ns>1.1)),bl,np.where((u>edge)&(Wd>2.2),ic,pk)); pl=so&(TT['air']|TT['plant'])[V]|so&np.isin(names(V),['snow','snow_block','powder_snow']); V[pl]=m_[pl]; return so
if k=='가': s1=blade((3738.5,45,357),(3659,152,340),10.2,3.5,.35,3.0); s2=blade((3648.5,37,386),(3639,86,346),6.4,2.4,-.3,-1.6)
if k=='다':
    s1=blade((3728,42,355),(3703,150,349),7.6,2.7,.4,1.5); s2=blade((3738,46,358),(3752,112,366),5.0,2.0,-.4,1.0); blade((3722,40,350),(3676,96,336),4.6,1.8,.9,1.2); blade((3648.5,37,386),(3640,88,360),5.2,1.9,-.3,-1.2)
if k=='나':
    V[ice&near&~big]=AIR
    for i,(p,q,W0,T0) in zip(o,(((3737,47,357),(3664,137,341),5.6,4.4),((3648.5,37,386),(3640,75,354),4.6,3.6))):
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); e=(q-p)/L; d=np.stack([xx-p[0],yy-p[1],zz-p[2]],-1); s=d@e; r=np.linalg.norm(d-s[...,None]*e,axis=-1); f=np.clip((L-s)/(L*.55),0,1); cut=(lb==i)&(r>W0*f+.35)&(s>L*.1); V[cut]=AIR; V[(lb==i)&(s>L)]=AIR
# 밑동: 눈과 바위가 칼날을 물고 있게
I2=np.isin(names(V),['packed_ice','blue_ice','ice']); foot=ND.binary_dilation(I2[:int(60-Y0)].any(0),iterations=2)
s26=~(TT['air']|TT['plant']|TT['fluid'])[V]; l2,kk=ND.label(s26,np.ones((3,3,3))); z2=np.bincount(l2.ravel()); z2[0]=0; fl=s26&(l2!=z2.argmax())&ND.binary_dilation(V!=A); print('뜬 칸',int(fl.sum())); V[fl&I2]=AIR
V[:]=orphan(V,A); ch=V!=A; I2=np.isin(names(V),['packed_ice','blue_ice','ice']); tp=np.argwhere(I2&near); print(k,'얼음',int((ice&near).sum()),'→',len(tp),'꼭대기',int(tp[:,0].max()+Y0),'꼭대기 층 칸 수',[int(I2[y].sum()) for y in range(tp[:,0].max(),tp[:,0].max()-14,-3)],'인공 바뀜',int((TT['art'][A]&ch).sum())); lst(f'합_얼음칼날_{k}',A,V,O)
E=[('남쪽에서',(3690,70,410),(3692,92,347),88),('남서쪽 멀리',(3566,74,409),(3690,86,347),78)]
nm=dict(가='가. 다시 벼린 칼날',나='나. 붙은 것만 깎기',다='다. 곧게 솟은 칼날 무리')[k]; eyes(V,O,[(nm+' · '+q[0],)+q[1:] for q in E],f'_칼_{k}.png'); 
if k=='가': eyes(A,O,[('지금 · '+q[0],)+q[1:] for q in E],'_칼_지금.png')
