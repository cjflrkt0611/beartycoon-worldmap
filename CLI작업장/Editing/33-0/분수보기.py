from 도구 import *; b=(3050,3185,3150,3290,70,190); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V)
eyes(V,O,[('위쪽 정자',(3130,118,3232),(3117,113,3219),70),('광장 남에서',(3117,95.6,3256),(3117,100,3219),80),('광장 깃발',(3095,96,3250),(3112,93,3236),75),('동에서',(3150,95.6,3219),(3117,104,3219),80)],'_분수2.png')
w=np.char.endswith(n,'_wool')|(np.char.find(n,'banner')>=0); l,k=ND.label(w,np.ones((3,3,3))); lan=np.isin(n,['lantern','soul_lantern'])
R=[]
for i in range(1,k+1):
    y,z,x=np.nonzero(l==i); 
    if len(y)<=14: cx,cz=x.mean()+b[0],z.mean()+b[2]; d=np.hypot(cx-3117,cz-3219); y0=int(y.min()); xx,zz=int(x.mean()),int(z.mean()); near=lan[max(0,y0-6):y0+4,max(0,zz-3):zz+4,max(0,xx-3):xx+4].sum(); R.append((round(d),int(cx),int(y.min()+b[4]),int(cz),len(y),str(n[y[0],z[0],x[0]]),int(near)))
for r in sorted(R)[:40]: print(r)
