from g6_대칭 import *
import sys
T=C.tables(); air=T['air'][v]|T['plant'][v]; 
# 바깥 공기(위로 트인 곳에서 이어진 공기) 주변만
lab,_=ndi.label(air); big=np.bincount(lab.ravel())[1:].argmax()+1; vis=ndi.binary_dilation(lab==big)&~air
MM=np.maximum(abs(gx),abs(gz)); rng=np.zeros(v.shape,bool)
for y in range(-13,132): rng[y+64]=(MM>=(98 if y<26 else min(98,124-y)-2))&(MM<=152)
SAND={'sandstone','cut_sandstone','smooth_sandstone','chiseled_sandstone'}
def shape(i):
    a=nm[i]
    if T['air'][i] or T['plant'][i]: return 'air'
    if a=='water': return 'water'
    if a.endswith(('_stairs','_slab')): return a.rsplit('_',1)[1]
    if a in SAND: return '사암'
    return a
def key2(i,rt,mir,mode):
    a=CL.get(nm[i],nm[i]); s=shape(i)
    if mode=='모양': a='꽉' if s not in('air','water','stairs','slab') and a not in('end_rod','lily_pad','iron_chain','lantern','campfire','candle') else s
    elif mode=='재질': a=a if a not in('sand',) else a
    p=dict(pr[i]) if s in('stairs','slab') else {}
    p.pop('shape',None); p.pop('waterlogged',None)
    if p.get('facing') in F:
        j=(F.index(p['facing'])+rt)%4
        if mir: j={0:0,2:2,1:3,3:1}[j]
        p['facing']=F[j]
    return a+str(sorted(p.items()))
def cv2(rt,mir,mode):
    t=np.zeros(len(nm),np.int64)
    for i in np.unique(v): t[i]=ids_.setdefault(key2(int(i),rt,mir,mode),len(ids_)+1)
    return t[v]
inv2=lambda i:{b:a for a,b in ids_.items()}.get(int(i))
import g6_대칭 as g6
for mode in('모양','재질'):
    base=cv2(0,False,mode)
    for t,B,vb in [(f'{k}번 돌림',rotarr(cv2(k,False,mode),k),rotarr(vis,k)) for k in(1,2)]+[('좌우 거울',np.flip(cv2(0,True,mode),2),np.flip(vis,2))]:
        D=(base!=B)&(vis|vb)&rng
        if mode=='재질': D&=(ch|(rotarr(ch,1)))
        g6.inv={b:a for a,b in ids_.items()}; rep(f'[{mode}] {t}',D,base,B,int(sys.argv[1]) if len(sys.argv)>1 else 25)
