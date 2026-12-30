"""던전 입구로 정한 자리에서 포탈이 설 만한 빈 곳 찾기(정본은 읽기만). python 던전자리.py 이름"""
import sys; _n=sys.argv[1]; from 틀 import *
S={'던2':(1020,2880,75,-16,70),'던3':(4968,3492,130,-30,110),'던4산속':(880,1095,85,10,110),'던4중턱':(1190,1262,75,85,170),'던5':(5062,1776,90,110,230),'던6':(4487,567,60,35,130),'던7':(2872,4565,55,-30,50),'던8':(1760,4830,110,-20,110),'던9':(2885,1605,70,-30,40)}
x,z,R,y0,y1=S[_n]; O=(x-R,y0,z-R); V=rdw(x-R,x+R+1,z-R,z+R+1,y0,y1); np.savez_compressed(f'_{_n}.npz',V=0) if 0 else None
P=TT['air'][V]|TT['plant'][V]|np.isin(names(V),['rail','candle','torch','wall_torch'])|np.char.endswith(names(V),'_carpet'); H=P.shape[0]
up=np.zeros(V.shape,np.int16); 
for h in range(H-2,-1,-1): up[h]=np.where(P[h],up[h+1]+1,0)
roof=(up+np.arange(H)[:,None,None])<H-2; st=np.zeros_like(P); st[1:]=P[1:]&~P[:-1]&~TT['fluid'][V[:-1]]; c8=st&(up>=8)
d=np.zeros(V.shape,np.float32)
for h in range(1,H-8):
    if c8[h].any(): d[h]=ND.distance_transform_edt(P[h:h+8].all(0)&((up[h]>=8)))
d*=c8; top=hmap(V,O); s=None
sx,sz=[(q,w) for q,w in((3,R),(2*R-3,R),(R,3),(R,2*R-3))][3]; L=[]
for a,b in((R,2*R-3),(3,R),(2*R-3,R),(R,3)):
    y=int(top[b,a])+1
    if y+2<y1 and P[y-O[1],b,a]: _,D=걷기(V,O,(a+O[0],y,b+O[2]),{}); L.append((len(D),(a+O[0],y,b+O[2]),D))
L.sort(key=lambda q:-q[0]); n,s,D=L[0]; print(_n,'걸어 들어온 자리',s,'닿는 칸',n)
W=np.zeros_like(P); k=np.array(list(D)); W[k[:,0],k[:,1],k[:,2]]=True; ds=np.zeros(V.shape,np.int32); ds[k[:,0],k[:,1],k[:,2]]=list(D.values())
for t,m in(('지붕 밑',W&roof),('하늘 트임',W&~roof)):
    q=np.where(m,np.minimum(d,9)-.02*np.hypot(*(np.indices(V.shape)[i]-R for i in(1,2))),-99) ; out=[]
    for _ in range(6):
        i=np.unravel_index(q.argmax(),q.shape)
        if q[i]<-50 or d[i]<2: break
        out.append(((int(i[2]+O[0]),int(i[0]+O[1]),int(i[1]+O[2])),'반지름',round(float(d[i]),1),'높이',int(min(up[i],99)),'걸음',int(ds[i]),names(V[i[0]-1,i[1],i[2]]).item())); yy,zz,xx=np.indices(V.shape,sparse=True); q[(np.abs(xx-i[2])<14)&(np.abs(zz-i[1])<14)&(np.abs(yy-i[0])<9)]=-99
    print(' ',t); [print('   ',*o) for o in out]
