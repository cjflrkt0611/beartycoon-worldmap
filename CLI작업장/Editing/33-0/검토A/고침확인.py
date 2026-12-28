import sys; sys.path.insert(0,'검토A'); from 공 import *; import glob
for f in sorted(glob.glob('*고침_*.npz')+glob.glob('합_깃발조각.npz')+['합_학원땅_가.npz','합_얼음칼날_가.npz']):
    t=f[:-4]; c,b,a,k=load(t); bx=box([t],2,2); V=rdw(*bx); I=ids(k); q=V[c[:,1]-bx[4],c[:,2]-bx[2],c[:,0]-bx[0]]; print(t,len(c),'x',c[:,0].min(),c[:,0].max(),'y',c[:,1].min(),c[:,1].max(),'z',c[:,2].min(),c[:,2].max(),'후와 같음',int((q==I[a]).sum()))
def cur(x0,x1,z0,z1,y0,y1): return rdw(x0,x1,z0,z1,y0,y1),(x0,y0,z0)
def flo(V,O,lab):
    s=~TT['air'][V]&~TT['fluid'][V]; l,k=ND.label(s,np.ones((3,3,3))); on=np.zeros(k+1,bool)
    for f in (l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): on[np.unique(f)]=1
    on[0]=1; n=names(V); print(lab,'뜬 덩이',int((~on).sum()))
    for i in np.nonzero(~on)[0][:14]: q=np.argwhere(l==i); print('   ',len(q),P(O,q[0]),sorted(set(n[tuple(q.T)].tolist()))[:4])
V,O=cur(3060,3176,3165,3275,76,125); n=names(V); print('빨간 깃발 자리',[str(n[y-76,3242-3165,x-3060]) for x,y in((3131,93),(3131,94),(3132,94),(3131,95),(3133,95))],'담장',str(n[91-76,3243-3165,3128-3060])); flo(V,O,'분수')
V,O=cur(796,906,1045,1146,16,86); print('신전 담',str(names(V)[40-16,1095-1045,865-796])); flo(V,O,'신전')
V,O=cur(1310,1480,2675,2815,-30,64); n=names(V); print('울타리',[str(n[y+30,z-2675,x-1310]) for x,y,z in((1416,-5,2735),(1414,-5,2737),(1418,-5,2736),(1418,-4,2736))]); flo(V,O,'숲마을')
for y in (24,20,19,16,10,2,-4): print(y,[''.join({'water':'~','air':'.','cave_air':','}.get(str(n[y+30,z-2675,x-1310]),'#') for x in range(1318,1340)) for z in range(2730,2746)])
w=n=='water'; so=np.array(['level=0' in k for k in io.REG.keys]+[False])[V]&w; air=TT['air'][V]|(TT['plant'][V]&~TT['fluid'][V]); bad=[]
for y,z,x in np.argwhere(so):
    if not(1<y<V.shape[0]-1 and 0<z<V.shape[1]-1 and 0<x<V.shape[2]-1): continue
    X_,Y_,Z_=P(O,(y,z,x))
    if not(1318<=X_<=1445 and 2726<=Z_<=2756): continue
    for dz,dx in((1,0),(-1,0),(0,1),(0,-1)):
        if air[y,z+dz,x+dx] and not w[y-1,z+dz,x+dx]: bad.append(((X_,Y_,Z_),str(n[y-1,z+dz,x+dx])))
print('샐 원천',len(bad),bad[:12])
E=[('폭포 정면',(1356,-2,2738),(1330,8,2738),75),('폭포 옆',(1345,14,2722),(1329,12,2738),75),('폭포 위에서',(1345,32,2738),(1328,18,2738),70),('폭포 남쪽',(1345,8,2756),(1329,10,2738),75)]
eyes(V,O,E,'_검토A_8폭포새.png')
