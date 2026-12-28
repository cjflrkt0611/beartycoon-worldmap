import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('숲_깨끗.npz'); X0,Y0,Z0=O; T=C.tables() ; N=Nm(V); so=~(T['air'][V]|T['fluid'][V]|T['plant'][V]|T['tree'][V])
for x,y,z in((1125,-3,2739),(1132,-4,2742),(1155,-10,2914),(1132,-10,2822),(980,-7,3002),(967,-6,2900)):
    print((x,y,z)); 
    c=so[:,z-Z0-5:z-Z0+6,x-X0-5:x-X0+6]; c=c[:46]; h=np.where(c.any(0),45-np.argmax(c[::-1],0),0)+Y0; t=NM[np.take_along_axis(V[:,z-Z0-5:z-Z0+6,x-X0-5:x-X0+6],(h-Y0)[None],0)[0]]
    for i in range(11): print(' '.join('%4d'%v for v in h[i]),'  ',' '.join(q[:4] for q in t[i]))
