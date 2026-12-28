"""고원 다리 다시 놓기: 옛 상판을 걷고, 양 끝 고원 가장자리 사이를 곡선 하나로. 인자: 번호 → 합_다리<k>.npz"""
from 공 import *
#   이름, 옛 상판 줄 범위, 새 줄 시작, 축, 옛 시작~끝, 가운데 쉼터
B=[('북서-서',4628,4639,4631,'z',1617,1870,True),('북서-가운데',4772,4778,4772,'z',1559,1682,False),('서-가운데',1891,1897,1891,'x',4658,4731,False),('가운데-남',5052,5058,5052,'z',2005,2117,False),('가운데-남동',5273,5283,5275,'z',1921,2097,True),('북동-가운데',5351,5357,5351,'z',1639,1731,False),('남-남동',2173,2179,2173,'x',5194,5252,False)]
#   새 끝: (줄, 고원 윗면 블록 높이) 두 개
END={0:((1616,159),(1872,137)),1:((1566,156),(1674,156)),2:((4661,139),(4729,161)),3:((2012,162),(2118,131)),4:((1926,162),(2094,145)),5:((1643,152),(1730,166)),6:((5201,132),(5250,143))}
def build(k):
    t,o0,o1,a,ax,p0,p1,rest=B[k]; M=34; W0=a-16; b=(W0,W0+39,p0-M,p1+M,60,215) if ax=='z' else (p0-M,p1+M,W0,W0+39,60,215); A0=rdw(*b); O=(b[0],b[4],b[2]); V0=A0.copy()
    tr=(lambda v:v) if ax=='z' else (lambda v:np.swapaxes(v,1,2)); A=tr(A0); V=tr(V0); Y0=60; P0=p0-M; H,N,Q=V.shape; n=names(A); air=lambda W:(TT['air']|TT['plant'])[W]; BB=Bd(V0,O); I=BB.id
    wood=np.isin(n,['spruce_planks','spruce_slab','spruce_fence','spruce_stairs','lantern','stripped_spruce_log','spruce_log','spruce_trapdoor','iron_chain','chain']); wood[:,:p0-P0-1]=False; wood[:,p1-P0+2:]=False; wood[:,:,:o0-W0-1]=False; wood[:,:,o1-W0+2:]=False
    lb,m=ND.label(wood,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); sz[0]=0; old=lb==sz.argmax(); V[old]=AIR; extra=wood&~old; print(t,'걷는 옛 다리',int(old.sum()),'남기는 나무',int(extra.sum()))
    sol=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]; soft=sol&np.isin(names(V),['grass_block','dirt','stone','andesite','coarse_dirt','tuff','gravel','cobblestone','mossy_cobblestone','moss_block','stone_brick_stairs','cobblestone_slab','polished_andesite','polished_andesite_slab','smooth_stone','calcite','rooted_dirt'])
    g=np.where(soft.any(0),H-1-soft[::-1].argmax(0)+Y0,0); cs=slice(a-W0,a-W0+7); (e0,L0),(e1,L1)=END[k]; e0-=P0; e1-=P0; fill=0; oldc=old.any(0)
    for lo,hi,L in((p0-P0-2,e0+1,L0),(e1-1,p1-P0+3,L1)):
        for i in range(lo,hi+1):
            for q in range(Q):
                y=g[i,q]
                if oldc[i,q] and L-7<=y<L:
                    for yy in range(y,L+1): V[yy-Y0,i,q]=I('grass_block') if yy==L else I('dirt') if yy>L-3 else I('stone'); fill+=1
                    g[i,q]=L
    h0,h1=L0+1.,L1+1.; L=e1-e0; s=abs(h1-h0)/L; bow=min(.47-s,max(s+.09,.12)); z=np.arange(N); tt=((z-e0)/L).clip(0,1); h=h0+(h1-h0)*tt-bow*L*tt*(1-tt); h=ND.gaussian_filter1d(h,2.2,mode='nearest'); hq=np.round(h*2)/2
    if rest:
        c=int(np.argmin(h[e0:e1]))+e0; hq[c-5:c+6]=hq[c]
    for i in range(e0,e1+1): hq[i]=np.clip(hq[i],hq[i-1]-.5,hq[i-1]+.5)
    d=np.diff(hq[e0:e1+1]); print('  끝',e0+P0,e1+P0,'높이',h0,h1,'길이',L,'처짐',round(bow*L/4,1),'가장 낮은 곳',hq[e0:e1+1].min(),'한 칸 최대 오르내림',np.abs(d).max(),'홈 메움',fill)
    sl=np.diff(ND.gaussian_filter1d(hq,3))[e0:e1]; print('  기울기 꺾임(8칸 사이 변화 최대)',round(float(np.abs(sl[8:]-sl[:-8]).max()),3)); inside=np.zeros((N,Q),bool); dk={}
    for i in range(e0,e1+1):
        w=2 if rest and abs(i-c)<=5 else 0; y=int(np.floor(hq[i]-.01))-Y0; half=hq[i]%1==.5
        for q in range(a-W0-w,a-W0+7+w):
            edge=q in(a-W0-w,a-W0+6+w) or (w and abs(i-c)==5 and not(a-W0<q<a-W0+6)); 
            for yy in range(y+1,y+5):
                if not air(V)[yy,i,q] or V[yy,i,q]!=AIR: V[yy,i,q]=AIR
            V[y,i,q]=I('spruce_planks') if (edge or not half) else B_slab(BB); inside[i,q]=True; dk[(i,q)]=(y,edge); gp=y+Y0-1-g[i,q]
            if 0<gp<=3: V[y-gp:y,i,q]=I('stone')
    ps='z' if ax=='z' else 'x'; F={k_:v[0]+1 for k_,v in dk.items() if v[1]}
    for (i,q),y in F.items():
        if (i<=e0+0 or i>=e1-0): continue
        lnk=lambda di,dq: F.get((i+di,q+dq))==y or bool(sol[y,i+di,q+dq])
        nb={'n':lnk(-1,0),'s':lnk(1,0),'w':lnk(0,-1),'e':lnk(0,1)}; 
        if ax=='x': nb={'w':nb['n'],'e':nb['s'],'n':nb['w'],'s':nb['e']}
        V[y,i,q]=BB.id('spruce_fence',east=nb['e'],west=nb['w'],north=nb['n'],south=nb['s'],waterlogged=False)
    if rest:
        for i in(c-5,c+5):
            for q in(a-W0-2,a-W0+8): y=dk[(i,q)][0]; V[y+1,i,q]=BB.id('spruce_log',axis='y'); V[y+2,i,q]=BB.id('spruce_log',axis='y')
    V0[:]=orphan(V0,A0); chg=V0!=A0; s26=~(TT['air']|TT['plant']|TT['fluid'])[V0]; lb,m=ND.label(s26,np.ones((3,3,3))); ed=np.unique(np.concatenate([lb[0].ravel(),lb[:,0].ravel(),lb[:,-1].ravel(),lb[:,:,0].ravel(),lb[:,:,-1].ravel()])); f=s26&~np.isin(lb,ed); s0=~(TT['air']|TT['plant']|TT['fluid'])[A0]; print('  뜬 칸',int((f&chg).sum()),'새로 뜬 것',int((f&~chg).sum()),'물 바뀜',int((TT['fluid'][A0]&chg).sum()),'나무 바뀜',int((TT['tree'][A0]&chg&~tr(old)).sum()))
    # 걷기
    dk0=tr(V0); st=lambda W,i,q,y: min([yy for yy in range(1,H-2) if air(W)[yy,i,q] and air(W)[yy+1,i,q] and not air(W)[yy-1,i,q]],key=lambda v:abs(v+Y0-y))
    qm=a-W0+3; w0=walk(dk0,(st(dk0,e0-3,qm,L0+1),e0-3,qm))[0]; R=[w0]; far=lambda D,r0,r1: int((D[:,r0:r1]>=0).any(0).sum()); print('  걸어 닿는 칸: 앞쪽 고원',far(w0,0,e0-6),'뒤쪽 고원',far(w0,e1+6,N))
    lst(f'합_다리{k}',A0,V0,O); return A0,V0,O,t,ax,a,e0+P0,e1+P0
def B_slab(BB): return BB.id('spruce_slab',type='bottom',waterlogged=False)
if __name__=='__main__':
    for k in sys.argv[1:]: build(int(k))
