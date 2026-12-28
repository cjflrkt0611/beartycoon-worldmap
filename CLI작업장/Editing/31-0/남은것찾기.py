"""줄기 없이 남은 잎, 땅·줄기와 떨어진 가지, 받침 없는 덩굴·풀·눈(정본 전체, 읽기만). <몫> <나눔> → 남_<rx>_<rz>.npz"""
import sys,time; sys.path.insert(0,'../26-0'); from 공통 import *
AR=Path(L.AR); M=24; Y0,Y1=-40,320; S26=np.ones((3,3,3),bool)
FULL=lambda n: not(n.endswith(('_slab','_stairs','_fence','_wall','_pane','_door','_trapdoor','_button','_plate','_sign','_carpet','_torch','_bed','_rail','_banner','lantern','chain','candle')))
def run(rx,rz):
    f=Path(f'남_{rx}_{rz}.npz')
    if f.exists(): return
    t=time.time(); X,Z=rx*512,rz*512; x0,z0=X-M,Z-M; V=C.load_box(AR,x0,X+512+M,z0,Z+512+M,Y0,Y1); T=C.tables(); N=np.array(io.REG.names+['?']); n=len(N); g=lambda k:np.resize(T[k],n)
    air,pl,fl=g('air'),g('plant'),g('fluid'); lf=np.array([a.endswith('_leaves') for a in N]); wd=np.array([a.endswith(('_log','_wood','_stem','_hyphae','mangrove_roots','mushroom_block')) for a in N]); vn=np.isin(N,['vine']); so=~(air|pl|fl); so|=wd; so[-1]=0; de=so&~lf&~wd&~np.array([a.endswith(('stained_glass','froglight')) or a in('glowstone','sea_lantern','shroomlight') for a in N])
    core=np.zeros(V.shape[1:],bool); core[M:M+512,M:M+512]=1; W=wd[V]; Lf=lf[V]; De=de[V]; O={}
    top=np.flatnonzero((W|Lf).any((1,2))); 
    if len(top):
        h=min(top[-1]+3,V.shape[0]); W,Lf,De=W[:h],Lf[:h],De[:h]
        # 가지: 26방으로 이은 나무 덩이가 땅·구조물에 안 닿음
        lb,k=ndi.label(W,S26); tc=np.zeros(k+1,bool); tc[np.unique(lb[ndi.binary_dilation(De,S26)&W])]=1; 
        for e in(lb[:,0],lb[:,-1],lb[:,:,0],lb[:,:,-1]): tc[np.unique(e)]=1
        tc[0]=1; q=~tc[lb]; q&=core; O['가지']=np.argwhere(q); O['가지_k']=lb[q]
        # 잎: 잎을 따라 줄기(땅에 이어진)까지 8걸음 넘음
        r=(W&tc[lb]); 
        for _ in range(9): r=(ndi.binary_dilation(r,S26)&Lf)|r
        q=Lf&~r&core; O['잎']=np.argwhere(q)
    # 받침 없는 풀·눈·카펫·덩굴
    up=np.zeros(V.shape,bool); s=so[V]; w_=g('water')[V]; bl=np.zeros_like(s); bl[1:]=s[:-1]; vv=vn[V]; ok=np.zeros_like(s); 
    for a,b in((1,1),(1,-1),(2,1),(2,-1)): ok|=np.roll(s,b,a)
    sup=np.zeros(V.shape[1:],bool); bad=np.zeros_like(s)
    for y in range(V.shape[0]-2,-1,-1): sup=vv[y]&(ok[y]|s[y+1]|sup); bad[y]=vv[y]&~sup
    O['덩굴']=np.argwhere(bad&core)
    P_=pl&~vn&~np.isin(N,['pale_hanging_moss','hanging_roots','glow_lichen','cobweb','spore_blossom','cave_vines','cave_vines_plant','weeping_vines','weeping_vines_plant','kelp','kelp_plant','twisting_vines','twisting_vines_plant','light','tripwire','lily_pad','ladder','fire','soul_fire'])&~wd&~np.array([a.endswith(('_fan','torch','_button','lever','_sign','_banner','vine','head','skull','lichen')) for a in N])
    p=P_[V]; ab=np.zeros_like(p); ab[1:]=(air|fl)[V[:-1]]; ab[0]=0; wt=np.zeros_like(p); q=p&ab&~w_&core; O['풀']=np.argwhere(q); O['풀v']=N[V[q]].astype(str); hm=np.isin(N,['pale_hanging_moss','hanging_roots','spore_blossom'])[V]; ab[:]=0; ab[:-1]=air[V[1:]]; O['매달']=np.argwhere(hm&ab&core)
    np.savez_compressed(f,**{k:(v+[Y0,z0,x0] if v.ndim==2 else v) for k,v in O.items()}); print(rx,rz,{k:len(v) for k,v in O.items() if len(v) and k not in('가지_k','풀v')},round(time.time()-t),'초',flush=True)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); R=[(x,z) for x in range(12) for z in range(12) if (AR/f'r.{x}.{z}.mca').exists()]
    for q in R[a::b]: run(*q)
