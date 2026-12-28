"""32-0 베른협곡: 30-3에서 세운 바위기둥과 골짜기를 메운 돌비탈을 걷고 전 땅으로. 바닷가 넷만 남김"""
from 도구 import *
KEEP=[20,21,65,67]; x0,x1,z0,z1=2830,3400,4820,5340; O=(x0,-40,z0); V=rdw(x0,x1,z0,z1,-40,90); B=CC.C.load_box(Path('../30-0/바탕섬'),x0,x1,z0,z1,-40,90)[:130,:z1-z0,:x1-x0]; D=np.load('_베른기둥.npz'); l,h,b=D['l'],D['h'],D['b']; art=np.array([bool(CC.C.ART(q)) for q in io.REG.names]+[False])
aa=ND.binary_dilation((art[V]|art[B]).any(0),iterations=1); m=(h-b>=2)&~aa; kp=ND.binary_dilation(np.isin(l,KEEP),iterations=5); m&=~kp; sea=b<-19; 
m|=ND.binary_dilation(m,iterations=2)&(h-b>=1)&~aa&~kp; Y=np.arange(130)[:,None,None]-40; N=V.copy(); B2=np.where(TT['tree'][B],AIR,B); q=m[None]&(Y>=np.minimum(h,b)-4); N[q]=B2[q]
N=treefix(N,V,m,O); N=orphan(N,V)
# 기둥이 기울어 옆 열 허공에 걸친 띠
r=ND.binary_dilation(m,iterations=5)&~m&~aa&~kp; so=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[N]; lb,k=ND.label(so); z=np.bincount(lb.ravel()); z[0]=0; fl=(z>0)&(z<400)&(np.arange(k+1)!=z.argmax()); w=fl[lb]&r[None]; print('떠서 걷은 칸',int(w.sum())); N[w]=AIR
h2=hmap(N,O); print('되돌린 열',int(m.sum()),'칸',int((N!=V).sum()),'인공 바뀜',int(((N!=V)&art[V]).sum())+0,'나무 바뀜',int(((N!=V)&TT['tree'][V]).sum()))
pl=(TT['plant'][N]); pl[1:]&=(TT['air'][N[:-1]]); pl[0]=0; print('밑 빈 풀',int(pl.sum()),'전',int((TT['plant'][V][1:]&TT['air'][V[:-1]]).sum()))
# 반쪽 나무
wd=TT['tree'][N]; lt,k=ND.label(wd,np.ones((3,3,3))); s2=~TT['air'][N]&~wd&~TT['plant'][N]; t=ND.binary_dilation(s2)&wd; ok=np.zeros(k+1,bool); ok[np.unique(lt[t])]=1; print('땅 안 닿는 나무 덩이',int((~ok[1:]).sum()))
# 바닥 폭: 협곡 바닥에서 이어진 땅(턱 1 이하 걷기) 폭
def passw(hh,V): 
    st=np.zeros(hh.shape,bool); f=np.array(hh,int); low=(f<=0)&(f>-19); g=low.copy()
    for ax in(0,1):
        for s in(1,-1): g&=np.abs(np.roll(f,s,ax)-f)<=2
    return ND.distance_transform_edt(g),low
for t,hh in(('전(30-3 앞)',b),('지금',h),('안',h2)): d,low=passw(hh,None); print(t,'골짜기 걸을 땅',int((d>0).sum()),'폭 5칸 넘는 땅',int((ND.distance_transform_edt(d<=2.5)<=2.5).sum()))
res=(h2-b>=3)&~aa; l2,k=ND.label(res); print('아직 3칸 넘게 솟은 덩이',[(int(np.argwhere(l2==i)[0][1]+x0),int(np.argwhere(l2==i)[0][0]+z0),int((l2==i).sum())) for i in range(1,k+1) if (l2==i).sum()>8][:12])
lst('합_베른기둥',V,N,O); topmap(N,O,'_베른_후.png',2,50); np.savez_compressed('_베른_후.npz',v=N,keys=np.array(io.REG.keys))
