import os,sys,numpy as np
B=r"C:\Users\처리\Desktop\베어타이쿤 월드맵"
sys.path.insert(0,B+r"\CLI작업장\Source"); import b31_io as io
D=os.path.dirname(os.path.abspath(__file__)); O=B+r"\CLI작업장\백업\04-1E"; SN=os.path.join(D,'c25snap'); N=io.REG.names
boxes={'r.8.3.mca':(4296,70,1889,4474,218,2018),'r.10.4.mca':(5331,75,2094,5581,228,2274)}
def vol(raw,f,box):
    rx,rz=map(int,f.split('.')[1:3]); x0,y0,z0,x1,y1,z1=box; tot=0; fl=[]
    for cz in range((z0-rz*512)//16,(z1-rz*512)//16+1):
        for cx in range((x0-rx*512)//16,(x1-rx*512)//16+1):
            _,c=io.parse(io.payload(raw,cz*32+cx)); v=io.chunk_volume(c)
            AIR=[i for i,n in enumerate(N) if n in('air','cave_air','void_air')]; W=[i for i,n in enumerate(N) if n in('water','bubble_column')]
            sub=v[y0+64:y1+65]
            # count enclosed-ish: air/water below the column top solid
            s=~np.isin(sub,AIR+W)
            top=np.where(s.any(0),sub.shape[0]-1-np.argmax(s[::-1],0),-1)
            yy=np.arange(sub.shape[0])[:,None,None]
            tot+=int((~s & (yy<top[None])).sum())
            a=np.isin(v,AIR); so=~a&~np.isin(v,W)
            f_=so[1:-1,1:-1,1:-1]&a[2:,1:-1,1:-1]&a[:-2,1:-1,1:-1]&a[1:-1,2:,1:-1]&a[1:-1,:-2,1:-1]&a[1:-1,1:-1,2:]&a[1:-1,1:-1,:-2]
            for y,z,x in zip(*np.nonzero(f_)): fl.append((rx*512+cx*16+x+1,y+1-64,rz*512+cz*16+z+1,N[v[y+1,z+1,x+1]]))
    return tot,fl
for f,b in boxes.items():
    a=vol(open(os.path.join(O,f),'rb').read(),f,b); c=vol(open(os.path.join(SN,f),'rb').read(),f,b)
    print(f,'덮인 빈칸(공기+물) 전',a[0],'후',c[0],'배',round(c[0]/a[0],2),'| 뜬 블록 후',[x for x in c[1] if b[1]<=x[1]<=b[4] and b[0]<=x[0]<=b[3] and b[2]<=x[2]<=b[5]][:5])
# tp read-back
import re
for l in re.findall(r'/tp (\d+) (\d+) (\d+)',open(B+r"\CLI작업장\산출물\04-1E_보고.md",encoding='utf-8').read()):
    x,y,z=map(int,l); f='r.%d.%d.mca'%(x//512,z//512); _,c=io.parse(io.payload(open(os.path.join(SN,f),'rb').read(),((z%512)//16)*32+(x%512)//16))
    v=io.chunk_volume(c); n=lambda yy:N[v[yy+64,z%16,x%16]]
    print(x,y,z,n(y-1),n(y),n(y+1))
