"""한 기둥(x,z)에서 지붕 있는 턱이 일정한 간격(5~13)으로 4번↑ 되풀이되는 곳 = 나선·지그재그 길 자국. 인자 없음: 지금, 전: 이번 목록을 되돌린 상태"""
from 공통검 import *
d=np.load('검토/_칸.npz'); sh=tuple(d['sh']); P,S=[np.unpackbits(d[k])[:np.prod(sh)].reshape(sh).astype(bool) for k in 'PS']; X0,Z0,Y0=4230,1250,-40
def run(S,tag):
    A=~S; st=np.zeros(sh,bool); st[1:-1]=A[1:-1]&A[2:]&S[:-2]
    # 다리·윗면 밑 제외: 고체가 위로 4칸 이내 얇은 판(다리)은 무시하려고 y 150 위와 다리 열 제외
    br=np.zeros(sh[1:],bool)
    for x0,x1,z0,z1 in((4627,4641,1600,1890),(4770,4780,1555,1685),(4655,4735,1889,1899),(5050,5060,2000,2125),(5271,5285,1915,2100),(5349,5359,1635,1735),(5190,5256,2171,2181)): br[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]=1
    # 바깥 가까운 것만(하늘 트임까지 수평 6칸 안)
    sky=np.cumprod(A[::-1],0,dtype=np.uint8)[::-1].astype(bool); N=np.zeros(sh[1:],np.int16); PR=np.zeros(sh[1:],np.float32); YL=np.zeros(sh[1:],np.int16); YH=np.zeros(sh[1:],np.int16)
    s=st&~sky; s[:20]=0; s[192:]=0; cnt=s.sum(0); cnt[br]=0
    for z,x in np.argwhere(cnt>=4):
        y=np.nonzero(s[:,z,x])[0]; g=np.diff(y); best=0
        for p in np.arange(5,13.1,.25):
            r=np.round((y-y[0])/p); e=np.abs((y-y[0])-r*p); 
            for y0 in y[:4]:
                r=np.round((y-y0)/p); ok=np.abs((y-y0)-r*p)<=1.05; n=len(np.unique(r[ok])); sp=r[ok].max()-r[ok].min()+1
                sc=n if n>=.75*sp else 0
                if sc>best: best=sc; bp=p; yl,yh=y[ok].min(),y[ok].max()
        if best>=4: N[z,x]=best; PR[z,x]=bp; YL[z,x]=yl+Y0; YH[z,x]=yh+Y0
    l,k=ND.label(ND.binary_dilation(N>0,np.ones((3,3)),iterations=3)); l*=N>0; R=[]
    for i,a in enumerate(ND.find_objects(l),1):
        if a is None: continue
        q=l[a]==i; c=int(q.sum())
        if c>=3: R.append((c,int(N[a][q].max()),round(float(np.median(PR[a][q])),1),[int(a[1].start+X0),int(a[1].stop-1+X0)],[int(YL[a][q].min()),int(YH[a][q].max())],[int(a[0].start+Z0),int(a[0].stop-1+Z0)]))
    R.sort(key=lambda r:-r[0]*r[1]); print(tag,'자국 덩이(열,되풀이,간격,x,y,z)',len(R)); [print('  ',r) for r in R[:40]]; return N
N1=run(S,'지금')
S0=S.copy(); 
import glob
for f in glob.glob('합_절벽_*.npz'):
    q=np.load(f,allow_pickle=True); c=q['c']; ky=ids(q['keys']); b=ky[q['b']]; so=~(TT['air']|TT['plant'])[b]&~TT['tree'][b]&~TT['fluid'][b]; m=(c[:,1]>=Y0)&(c[:,1]<Y0+sh[0]); S0[c[m,1]-Y0,c[m,2]-Z0,c[m,0]-X0]=so[m]
N0=run(S0,'바꾸기 전')
