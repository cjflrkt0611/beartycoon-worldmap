from 창설계 import *
for no in map(int,sys.argv[1:]):
    w=World(no,'후',m=5); b=B(no,w); W=b.design()[0]; got={(f[0],f[1],f[4]) for f in W}; o=w.o; r=[]
    for d,(dx,dz) in D.items():
        sx=(0,1) if dz else (1,0); f=(b.N=='white_terracotta')&sh(b.free,-dz,-dx)&np.roll(b.post,sx,(1,2))&np.roll(b.post,(-sx[0],-sx[1]),(1,2)); lb,k=ND.label(f,np.array([[[0,0,0],[0,1,0],[0,0,0]]]*3))
        for q in ND.find_objects(lb):
            y0,y1,z,x=q[0].start,q[0].stop-1,q[1].start,q[2].start; ln,u=(z,x) if dz else (x,z)
            if (d,ln,u) in got: continue
            up=[str(b.N[y,z,x]) for y in range(y0-1,y1+3)]; be=[str(b.N[y,z-dz,x-dx]) for y in range(y0-1,y1+3)]; fr=[str(b.N[y,z+dz,x+dx]) for y in range(y0-1,y1+3)]
            r.append((d,x+o[0],y0+o[1],z+o[2],'높이',y1-y0+1,'벽',up,'안',be,'앞',fr))
    print('==',no,E[no]['label'],len(r)); [print('  ',q) for q in r[:7]]
