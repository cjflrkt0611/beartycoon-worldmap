from 공통검 import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
d=np.load('검토/_칸.npz'); sh=tuple(d['sh']); P,S,L=[np.unpackbits(d[k])[:np.prod(sh)].reshape(sh).astype(bool) for k in 'PSL']; X0,Z0,Y0=4230,1250,-40
st=np.zeros(sh,bool); st[1:-1]=P[1:-1]&P[2:]&S[:-2]; st|=L; ID=np.full(sh,-1,np.int32); N=int(st.sum()); ID[st]=np.arange(N); print('서는 칸',N)
def comp(block=None):
    s=st.copy()
    if block:
        for x0,x1,y0,y1,z0,z1 in block: s[y0-Y0:y1-Y0+1,z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]=False
    A=[];B=[]
    def add(m,a,b): A.append(a[m]); B.append(b[m])
    I=np.where(s,ID,-1)
    for ax in(1,2):
        f=lambda W,lo: W[:,:-1] if (ax==1 and lo) else W[:,1:] if ax==1 else W[:,:,:-1] if lo else W[:,:,1:]
        a,b=f(I,1),f(I,0); m=(a>=0)&(b>=0); add(m,a,b)
        # 한 칸 위: 낮은 쪽 머리 위 두 칸이 비어야
        for u,v,Pu in((a,b,f(P,1)),(b,a,f(P,0))):
            m=(u[:-3]>=0)&(v[1:-2]>=0)&Pu[2:-1]; add(m,u[:-3],v[1:-2])
    m=(I[:-1]>=0)&(I[1:]>=0)&(L[:-1]|L[1:]); add(m,I[:-1],I[1:])
    A=np.concatenate(A);B=np.concatenate(B); k,l=connected_components(coo_matrix((np.ones(len(A),bool),(A,B)),shape=(N,N)),directed=False); return l
if __name__=='__main__':
    y,z,x=np.nonzero(st); y=y+Y0; z=z+Z0; x=x+X0
    TOP=dict(서=(4600,140,1905),북서=(4640,160,1605),가운데=(5055,163,2005),북동=(5370,153,1640),남=(5060,133,2130),남동=(5290,146,2110)); GND=dict(서밖=(4300,-6,1890),남밖=(4925,-6,2392))
    def near(p): return int(((x-p[0])**2+(y-p[1])**2*4+(z-p[2])**2).argmin())
    for tag,bl in(('그대로',None),('굴 들머리 둘 막음',[(4308,4336,-20,25,1950,1982),(5330,5364,-20,25,2232,2262)]),('다리 일곱도 막음',[(4308,4336,-20,25,1950,1982),(5330,5364,-20,25,2232,2262),(4629,4639,100,180,1700,1760),(4772,4778,100,180,1600,1640),(4680,4710,100,180,1889,1899),(5050,5060,100,180,2050,2080),(5273,5283,100,180,2000,2030),(5351,5357,100,180,1670,1700),(5215,5235,100,180,2171,2181)])):
        l=comp(bl); print(tag,{k:int(l[near(p)]) for k,p in {**TOP,**GND}.items()})
    np.save('검토/_덩이.npy',l); g=l[near(GND['서밖'])]
    # 아래에서 막힌 채로 중간에 남은 계단 덩이
    sz=np.bincount(l); big=np.unique([l[near(p)] for p in {**TOP,**GND}.values()]); o=np.argsort(l,kind='stable'); st_=np.r_[0,np.cumsum(sz)]; R=[]
    for c in np.nonzero((sz>=14)&(sz<6000))[0]:
        if c in big: continue
        q=o[st_[c]:st_[c+1]]; h=int(y[q].max()-y[q].min())
        if h>=10: R.append((h,int(sz[c]),(int(x[q].min()),int(x[q].max())),(int(y[q].min()),int(y[q].max())),(int(z[q].min()),int(z[q].max()))))
    R.sort(reverse=True); print('중간에 남은, 10칸 넘게 오르는 덩이',len(R)); [print('  오름',r[0],'칸',r[1],'x',r[2],'y',r[3],'z',r[4]) for r in R[:60]]
    # 아래 땅 덩이가 절벽을 얼마나 높이 오르나
    q=np.nonzero(l==g)[0]; print('아래 땅에서 굴 없이 오르는 가장 높은 곳',int(y[q].max())); h=q[y[q]>=70]; 
    if len(h):
        m=np.zeros(sh[1:],bool); m[z[h]-Z0,x[h]-X0]=1; lb,k=ND.label(ND.binary_dilation(m,iterations=4)); lb*=m
        for j in range(1,k+1): 
            w=h[lb[z[h]-Z0,x[h]-X0]==j]; print('   y70↑',len(w),'x',int(x[w].min()),int(x[w].max()),'y',int(y[w].min()),int(y[w].max()),'z',int(z[w].min()),int(z[w].max()))
