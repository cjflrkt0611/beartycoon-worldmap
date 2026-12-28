from 공통검 import *
B=[('북서-서',4631,'z',1616,1872),('북서-가운데',4772,'z',1566,1674),('서-가운데',1891,'x',4661,4729),('가운데-남',5052,'z',2012,2118),('가운데-남동',5275,'z',1926,2094),('북동-가운데',5351,'z',1643,1730),('남-남동',2173,'x',5201,5250)]
ks=[int(a) for a in sys.argv[1:]] or range(7); M=26
for k in ks:
    t,a,ax,e0,e1=B[k]; b=(a-14,a+21,e0-M,e1+M+1,100,200) if ax=='z' else (e0-M,e1+M+1,a-14,a+21,100,200); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,[f'다리{k}']); tr=(lambda v:v) if ax=='z' else (lambda v:np.swapaxes(v,1,2)); V,A=tr(V),tr(A); n=names(V); H,N,Q=V.shape; P0=e0-M; keys=np.array(io.REG.keys+['?'])
    so=~E(V)&~TT['fluid'][V]&~TT['tree'][V]
    # 상판: 줄마다 7칸
    wood=np.isin(n,['spruce_planks','spruce_slab']); top=np.where(wood.any(0),H-1-wood[::-1].argmax(0),-1); q0=14
    R=[]; 
    for i in range(e0-P0,e1-P0+1):
        c=np.nonzero(top[i]>=0)[0]; 
        y=[top[i,q]+100+(1. if n[top[i,q],i,q]=='spruce_planks' else (1. if 'type=top' in str(keys[V[top[i,q],i,q]]) else .5)) for q in c]; R.append((i+P0,int(c.min())-q0 if len(c) else None,int(c.max())-q0 if len(c) else None,len(c),y))
    lat=collections.Counter((r[1],r[2],r[3]) for r in R); print(t,'줄',len(R),'폭(왼,오른,칸수)별 줄 수',dict(lat))
    cen=[]; tilt=0; 
    for i in range(e0-P0,e1-P0+1):
        q=q0+3; y=top[i,q]; cen.append(np.nan if y<0 else y+100+(1. if n[y,i,q]=='spruce_planks' else .5))
    cen=np.array(cen); d=np.diff(cen); print('  가운데 높이 처음/끝/최저',cen[0],cen[-1],np.nanmin(cen),'빈 줄',int(np.isnan(cen).sum()),'한 줄 최대 단',np.nanmax(np.abs(d)))
    # 같은 높이로 이어지는 길이 열
    runs=[]; s=0
    for i in range(1,len(cen)+1):
        if i==len(cen) or cen[i]!=cen[s]: runs.append((s+e0,i-s,cen[s])); s=i
    sg=[np.sign(runs[i+1][2]-runs[i][2]) for i in range(len(runs)-1)]; print('  계단 길이:',' '.join(f"{r[1]}" for r in runs)); rev=[runs[i+1][0] for i in range(len(sg)-1) if sg[i]!=sg[i+1]]; print('  오르내림이 바뀌는 곳',rev)
    ln=np.array([r[1] for r in runs],float); jump=[(runs[i][0],int(ln[i]),int(ln[i+1])) for i in range(1,len(ln)-2) if max(ln[i],ln[i+1])/min(ln[i],ln[i+1])>=3 ]; print('  간격이 3배↑ 갑자기 달라지는 곳(자리,길이,다음길이)',jump)
    # 양 끝 이어짐: 가운데 줄 ± 3, 끝에서 10칸 바깥까지 땅 높이
    gr=np.where(so.any(0),H-1-so[::-1].argmax(0),-1)+101
    for nm_,i0,s in(('시작',e0-P0,-1),('끝',e1-P0,1)): 
        print('  ',nm_,'끝줄 윗면',[r for r in (R[0][4] if s==-1 else R[-1][4])],'바깥 1~8칸 가운데 땅',[int(gr[i0+s*j,q0+3]) for j in range(1,9)],'폭 7칸 바깥 1칸',[int(v) for v in gr[i0+s,q0:q0+7]],'바깥 2칸',[int(v) for v in gr[i0+2*s,q0:q0+7]],'재질',[str(n[gr[i0+s*j,q0+3]-101,i0+s*j,q0+3]) for j in(1,2,3,4)])
    # 머리 위 막힘
    hd=0
    for i in range(e0-P0,e1-P0+1):
        for q in range(q0+1,q0+6):
            y=top[i,q]
            if y>=0 and not E(V)[y+1:y+3,i,q].all(): hd+=1
    fe=np.isin(n,['spruce_fence']); ed=[(i+P0,q-q0) for i in range(e0-P0+1,e1-P0) for q in(np.nonzero(top[i]>=0)[0][[0,-1]] if (top[i]>=0).any() else []) if n[top[i,q]+1,i,q] not in('spruce_fence','spruce_log')]; print('  머리 막힘',hd,'난간 없는 가장자리',len(ed),ed[:8])
    # 난간 자리 밑이 땅인지
    # 남은 다리 부재
    W=np.isin(n,['spruce_planks','spruce_slab','spruce_fence','spruce_stairs','stripped_spruce_log','iron_chain','chain','lantern','spruce_trapdoor','spruce_log']); mm=np.zeros_like(W); 
    for i in range(e0-P0,e1-P0+1):
        c=np.nonzero(top[i]>=0)[0]
        for q in c: mm[max(top[i,q]-0,0):top[i,q]+4,i,q]=1
    ex=W&~mm; l,m_=ND.label(ex,np.ones((3,3,3))); print('  다리 밖 가문비 부재 덩이',m_,[(int(p[2]+a-14),int(p[0]+100),int(p[1]+P0),str(n[tuple(p)]),int((l==j).sum())) for j in range(1,min(m_,10)+1) for p in [np.argwhere(l==j)[0]]])
    print('  새 다리 밑 받침',collections.Counter(n[(V!=A)&~E(V)].tolist()).most_common(8))
    np.savez_compressed(f'_다리{k}.npz',cen=cen)
