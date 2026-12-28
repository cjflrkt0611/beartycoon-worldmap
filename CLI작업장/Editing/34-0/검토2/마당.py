"""별채 마당·길 바닥 바뀜: 어느 목록, 지붕 밑도 바뀌었나, 그림"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); H,Z,X=V.shape; T=TT; ii,jj=np.mgrid[:Z,:X]; EA,EV=E_(A),E_(V); Y=np.arange(H)[:,None,None]
NAT=['dirt','grass_block','coarse_dirt','rooted_dirt','podzol','packed_mud','mud','granite','dripstone_block','stone','andesite','diorite','tuff','deepslate','cobblestone','mossy_cobblestone','moss_block','gravel','sand','clay','calcite','coal_ore','iron_ore','copper_ore','muddy_mangrove_roots','moss_carpet']
art=~(EA|T['tree'][A]|T['fluid'][A]|np.isin(na,NAT)); above=np.cumsum(art[::-1],0)[::-1]>0; roof=np.zeros_like(above); roof[:-2]=above[2:]
rk=np.isin(na,['stone','andesite','cobblestone','mossy_cobblestone','tuff'])
bx=(jj+X0>=1786)&(jj+X0<=1864)&(ii+Z0>=4545)&(ii+Z0<=4662); up=np.zeros_like(EA); up[:-1]=EA[1:]; ch=(A!=V)&bx[None]&(Y+Y0>=2)&(Y+Y0<=8)
q=ch&roof&up&~EA; print('지붕 밑 바닥(y2~8) 바뀐 칸',int(q.sum()),collections.Counter([f'{a}→{b_}' for a,b_ in zip(na[q],nv[q])]).most_common(8),P(np.argwhere(q)[:10]))
q=ch&~roof&up&rk&~EV&(A!=V); print('하늘 트인 돌바닥 바뀐 칸',int(q.sum()),collections.Counter([f'{a}→{b_}' for a,b_ in zip(na[q],nv[q])]).most_common(12))
S={tuple(p) for p in P(np.argwhere(q))}
for f in L:
    d=np.load(f'합_{f}.npz',allow_pickle=True); print(' ',f,'이 바닥에 손댄 칸',sum(tuple(c) in S for c in d['c'].tolist()))
g=np.where(bx&(q.any(0)),1,0); z,x=np.nonzero(q.any(0)); print('범위 x',x.min()+X0,x.max()+X0,'z',z.min()+Z0,z.max()+Z0)
E=[('마당 동쪽(위에서)',(1868,20,4640),(1846,3,4622),65),('마당 가운데(위에서)',(1850,18,4602),(1836,3,4588),65)]; o=(1770,-20,4530); s=np.s_[-20-Y0:,4530-Z0:4680-Z0,1770-X0:1890-X0]; im=[eyes(W[s].copy(),o,[(t+' '+k,*r) for t,*r in E],'검토2_가_마당.png',size=(800,520),cols=1) for k,W in(('전',A),('후',V))]; w,h=im[0].size; I=Image.new('RGB',(w*2,h)); I.paste(im[0],(0,0)); I.paste(im[1],(w,0)); I.save(PV/'검토2_가_마당.png')
