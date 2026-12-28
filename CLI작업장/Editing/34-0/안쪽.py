"""별채 담 안쪽(마당·길)과 유적·선돌·나무 밑동 잠금 지도 → _잠금.npz (origin x1630,z4420)"""
from 공전 import *
b=(1630,1935,4420,4812,-35,75); A=rdw(*b); X0,Z0,Y0=b[0],b[2],b[4]; H,Z,X=A.shape; ii,jj=np.mgrid[:Z,:X]; xx,zz=jj+X0,ii+Z0; T=TT
E=(T['air']|T['plant'])[A]; tree=T['tree'][A]; fl=T['fluid'][A]; art=~(E|tree|fl|isn(A,NATL)); s=~(E|tree); s[-1]=False; g=H-1-s[::-1].argmax(0); Y=np.arange(H)[:,None,None]
ac=(art&(Y>=g-6)).any(0); r=5; k=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r; box=(xx>1775)&(zz>4540)&(zz<4705); p=np.pad(ac&box,8); inn=ND.binary_fill_holes(ND.binary_closing(p,k))[8:-8,8:-8]|(ac&box)
# 선돌: 둘레(9×9 가운데값)보다 2칸 넘게 솟은 돌, 흙이 아닌 꼭대기
md=ND.median_filter(g,13); top=np.take_along_axis(A,g[None],0)[0]; st=(g-md>=2)&isn(top,RK+['moss_block'])&~ac; l,n=ND.label(st,np.ones((3,3))); sz=np.bincount(l.ravel()); st&=(sz[l]<=60)
soil_st=(g-md>=2)&~ac; l,n=ND.label(soil_st,np.ones((3,3))); sz=np.bincount(l.ravel()); soil_st&=(sz[l]<=12)&(l>0); st|=soil_st; fr=ND.percentile_filter(g,70,13)-ND.percentile_filter(g,30,13); l,n=ND.label(st,np.ones((3,3))); mn=ND.minimum(fr,l,np.arange(n+1)); st&=(mn[l]<=1)&(l>0)
w=ends(A,WOOD)&(Y<=g+3)&(Y>=g-1); tk=w.any(0); ru=np.hypot(xx-1746,zz-4436)
np.savez('_잠금.npz',inn=inn,st=st,tk=tk,ru=ru,g=g,ac=ac)
for t,(x,z) in {'마당1':(1845,4626),'마당2':(1835,4588),'구멍':(1858,4629),'파임':(1835,4591),'선1':(1716,4444),'선2':(1716,4460),'선3':(1780,4454),'선4':(1764,4457),'흙':(1776,4434),'밑동':(1728,4469),'꼭대기':(1704,4428),'나1':(1668,4512),'나2':(1825,4531),'나3':(1880,4538)}.items(): i,j=z-Z0,x-X0; print(t,'안쪽',bool(inn[i,j]),'선돌',bool(st[i-1:i+2,j-1:j+2].any()),'밑동',bool(tk[i-1:i+2,j-1:j+2].any()),'유적거리',round(float(ru[i,j])))
print('안쪽',int(inn.sum()),'선돌',int(st.sum()),'밑동',int(tk.sum())); C=np.zeros((Z,X,3),np.uint8); C[...]=(np.clip(90+(g-20)*4,20,230)[...,None]).astype(np.uint8); C[inn]=(80,120,255); C[ac]=(200,200,255); C[st]=(255,60,60); C[tk]=(60,220,60); C[ru<26]=C[ru<26]//2+np.array((100,80,0),np.uint8); Image.fromarray(C).resize((X*3,Z*3),0).save(PV/'_잠금.png')
