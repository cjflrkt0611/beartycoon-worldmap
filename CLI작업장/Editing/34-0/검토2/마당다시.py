from 세계2 import *
A,M,V=three(); H,Z,X=V.shape; ii,jj=np.mgrid[:Z,:X]; Y=np.arange(H)[:,None,None]; na=names(A); EA=E_(A); T=TT
art=~(EA|T['tree'][A]|T['fluid'][A]|np.isin(na,NAT)); ab=np.cumsum(art[::-1],0)[::-1]>0; roof=np.zeros_like(ab); roof[:-2]=ab[2:]; up=np.zeros_like(EA); up[:-1]=EA[1:]; rk=np.isin(na,['stone','andesite','cobblestone','mossy_cobblestone','tuff']); bx=((jj+X0>=1786)&(jj+X0<=1864)&(ii+Z0>=4545)&(ii+Z0<=4662))[None]&(Y+Y0>=2)&(Y+Y0<=8)
for t,W in(('앞판',M),('지금',V)): c=(A!=W)&bx&up; q=c&~roof&rk&~E_(W); r=c&roof&~EA; print(t,'트인 돌바닥 바뀜',int(q.sum()),P(np.argwhere(q)[:5]),'지붕 밑',int(r.sum()),P(np.argwhere(r)[:5]))
gA,gM,gV=top(A),top(M),top(V); m=(jj+X0>=1849)&(jj+X0<=1880)&(ii+Z0>=4497)&(ii+Z0<=4545); print('동쪽 풀 언덕 처음 높이로 되돌아간 열 비율 앞판/지금',round(float((gM==gA)[m].mean()),2),round(float((gV==gA)[m].mean()),2))
