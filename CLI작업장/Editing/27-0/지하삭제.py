"""지하 1·2층, 가운데 구덩이, 내려가는 굴, 왕의 방 되돌이 사다리를 사암으로 메움(목록만 만듦)."""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections
ED2=Path(__file__).resolve().parent; CX,CZ=4968,3493; b=(CX-170,CX+171,CZ-170,CZ+171,-64,200)
A=C.load_box(Path(L.AR),*b); d=np.load(ED2/'지금_피라미드.npz'); assert (A==ids(d['keys'])[d['v']]).all(),'정본이 읽은 판과 다름'
V=A.copy(); NM=np.array(io.REG.names+['?']); SS=R('sandstone'); T=C.tables()
yy,zz,xx=np.ogrid[-64:200,-170:171,-170:171]
m=np.zeros(V.shape,bool)
m|=(yy>=-62)&(yy<=-13)&(abs(xx)<=63)&(abs(zz)<=63)                       # 지하 1·2층과 구덩이(안벽 꾸밈까지)
m|=(yy>=-34)&(yy<=2)&(xx>=-39)&(xx<=-34)&(zz>=0)&(zz<=40)                 # 내려가는 굴(1층 바닥 Y3 아래)
m|=(yy>=3)&(yy<=9)&(xx>=-38)&(xx<=-34)&(zz>=1)&(zz<=39)                   # 굴 어귀(회랑 안쪽)
m|=(yy>=-62)&(yy<=45)&(xx==-13)&(zz==-25)                                 # 되돌이 사다리
n0=NM[V]; tgt=m&~np.isin(n0,['sandstone','bedrock']); print('메울 칸',int(tgt.sum()),collections.Counter(n0[tgt].tolist()).most_common(14))
V[tgt]=SS
# 1층 회랑 안쪽 벽(x=-39, z36~39)과 왕의 방 바닥 한 칸은 둘레 재질로
for z in range(36,40):
    for y in range(4,10): V[y+64,z+170,-39+170]=V[y+64,z+170-8,-39+170]
V[45+64,-25+170,-13+170]=V[45+64,-25+170,-12+170]
near=V[4+64-1,170-20:170+40,-39+170]; 
air=T['air'][V]; lb,n=ndi.label(air[:, 60:281,60:281]); 
low=air[:52,100:241,100:241]; print('Y-13 아래 남은 빈칸(가운데 141칸 안)',int(low.sum()), '사다리', int((NM[V]=='ladder').sum()),[(int(c-170),int(a-64),int(e-170)) for a,e,c in np.argwhere(NM[V]=='ladder')[::12]])
df=V!=A; y,z,x=np.nonzero(df); print('바뀔 칸',len(y),'x',x.min()-170,x.max()-170,'y',y.min()-64,y.max()-64,'z',z.min()-170,z.max()-170)
u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y); np.savez_compressed(ED2/'27-0_지하삭제.npz',c=np.c_[x+b[0],y+b[4],z+b[2]].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u]))
q=np.isin(NM[V],['chest']); print('남는 상자',[(int(c-170),int(a-64),int(e-170)) for a,e,c in np.argwhere(q)])
print('회랑 새 벽 재질',[NM[V[y+64,37+170,-39+170]] for y in range(4,11)])
