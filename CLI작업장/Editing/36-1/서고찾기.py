from 틀 import *
b=(1650,1880,4720,4950,-20,230); O=(b[0],b[4],b[2]); V=rdw(*b); n=np.char.find(names(V),'bookshelf')>=0; s=ND.uniform_filter(n.astype(np.float32),(9,17,17)); 
for _ in range(7):
    i=np.unravel_index(s.argmax(),s.shape)
    if s[i]<=0.002: break
    print('책장 밀집',(int(i[2]+O[0]),int(i[0]+O[1]),int(i[1]+O[2])),'칸',int(round(s[i]*9*17*17))); yy,zz,xx=np.indices(s.shape,sparse=True); s[(abs(yy-i[0])<14)&(abs(zz-i[1])<24)&(abs(xx-i[2])<24)]=0
print('책장 모두',int(n.sum()))
P=TT['air'][V]|TT['plant'][V]|np.char.endswith(names(V),'_carpet'); H=P.shape[0]; up=np.zeros(V.shape,np.int16)
for h in range(H-2,-1,-1): up[h]=np.where(P[h],up[h+1]+1,0)
roof=(up+np.arange(H)[:,None,None])<H-2; st=np.zeros_like(P); st[1:]=P[1:]&~P[:-1]; d=np.zeros(V.shape,np.float32); y0=45-O[1]
for h in range(y0,H-10):
    m=st[h]&(up[h]>=8)&roof[h]
    if m.any(): d[h]=np.minimum(ND.distance_transform_edt(P[h:h+7].all(0)),12)*m
for _ in range(8):
    i=np.unravel_index(d.argmax(),d.shape)
    if d[i]<3: break
    print('방',(int(i[2]+O[0]),int(i[0]+O[1]),int(i[1]+O[2])),'반지름',round(float(d[i]),1),'높이',int(up[i]),names(V[i[0]-1,i[1],i[2]]).item()); yy,zz,xx=np.indices(d.shape,sparse=True); d[(abs(yy-i[0])<9)&(abs(zz-i[1])<18)&(abs(xx-i[2])<18)]=0
