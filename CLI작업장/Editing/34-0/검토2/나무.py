"""_wood·_log 줄기 밑동: 묻힘·밑 빔"""
from 세계 import *
A,V=two(); na,nv=names(A),names(V); EA,EV=E_(A),E_(V); T=TT; ch=A!=V
lg=(np.char.endswith(na,'_log')|np.char.endswith(na,'_wood'))&T['tree'][A]; l,k=ND.label(lg,np.ones((3,3,3))); so=lambda W:~(E_(W)|T['fluid'][W]|T['tree'][W]); sa,sv=so(A),so(V); n=0
F6=ND.generate_binary_structure(3,1)
for j,s in enumerate(ND.find_objects(l),1):
    s2=tuple(slice(max(a.start-1,0),a.stop+1) for a in s); m=l[s2]==j
    if m.sum()<4: continue
    r=ND.binary_dilation(m,F6)&~m; dn=np.zeros_like(m); dn[:-1]=m[1:]; dn&=~m; low=np.argwhere(m)[:,0].min()
    ra,rv=int((r&sa[s2]).sum()),int((r&sv[s2]).sum()); da,dv=int((dn&sa[s2]).sum()),int((dn&sv[s2]).sum())
    if (ra,da)!=(rv,dv): n+=1; q=np.argwhere(m)[0]; print('줄기',int(m.sum()),'밑',(int(q[2]+s2[2].start+X0),int(q[0]+s2[0].start+Y0),int(q[1]+s2[1].start+Z0)),str(na[s2][m][0]),'닿은 땅 면',ra,'→',rv,'밑받침',da,'→',dv,'둘레 바뀐 칸',int((ND.binary_dilation(m,np.ones((3,3,3)))&ch[s2]).sum()))
print('달라진 나무',n)
for (x,z) in((1668,4512),(1825,4531),(1880,4538),(1881,4538)):
    print((x,z),[(y,str(na[y-Y0,z-Z0,x-X0]),str(nv[y-Y0,z-Z0,x-X0])) for y in range(-15,-6)])
