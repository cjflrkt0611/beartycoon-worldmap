from 위지도 import *; from collections import Counter
M=load('황혼'); o=M['o']; bn=M['bn'][M['bio']].astype(str); m=np.char.startswith(bn,'beartycoon'); sf=M['names'][M['sf']].astype(str); lf=np.char.endswith(sf,'_leaves'); 
f=ndi.gaussian_filter(lf.astype(float),6)>.12; l,_=ndi.label(f); k=np.bincount(l.ravel()); k[0]=0; F=ndi.binary_fill_holes(l==k.argmax()); zz,xx=np.nonzero(F); print('숲 덩어리',xx.min()+o[0],xx.max()+o[0],zz.min()+o[1],zz.max()+o[1])
# 나무 잎 끝 자리: 서쪽 끝 x 가 z마다 어디인가
def run(v,t): 
    b=0; best=(0,0)
    for i in range(1,len(v)):
        if abs(v[i]-np.median(v[b:i+1]))>t: b=i
        if i-b>best[0]: best=(i-b,b)
    return best
L=lf&(np.arange(lf.shape[1])[None]+o[0]>2040)&(np.arange(lf.shape[1])[None]+o[0]<3560)
w=np.array([ (np.nonzero(L[z])[0][0]+o[0]) if L[z].any() else -999 for z in range(900-o[1],1950-o[1])]); w8=np.array([w[i:i+8].min() for i in range(0,len(w)-8,8)]); print('서쪽 잎 끝 x(8줄마다)',np.percentile(w8,[5,25,50,75,95]),'2060~2072 비율',((w8>=2058)&(w8<=2074)).mean().round(2))
G=lf[850-o[1]:,:]; s=np.array([ (np.nonzero(lf[1700-o[1]:1960-o[1],x-o[0]])[0][-1]+1700) if lf[1700-o[1]:1960-o[1],x-o[0]].any() else -1 for x in range(2070,3100)]); s8=np.array([s[i:i+8].max() for i in range(0,len(s)-8,8)]); print('남쪽 잎 끝 z',np.percentile(s8,[5,25,50,75,95]),'1940~1955 비율',((s8>=1938)&(s8<=1956)).mean().round(2))
# 색 섞임: 64칸 창에 색이 몇 가지
b=np.where(m,M['bio'],-1); r=[]; 
for z in range(900-o[1],1950-o[1]-64,64):
    for x in range(2070-o[0],3480-o[0]-64,64):
        q=b[z:z+64,x:x+64][lf[z:z+64,x:x+64]]; 
        if len(q)>400: c=np.bincount(q+1); r.append(c.max()/c.sum())
r=np.array(r); print('64칸 창 잎 한 색 비율 중앙',np.median(r).round(2),'한 색 95%↑ 창',(r>.95).mean().round(2))
# 바이옴 경계의 곧은 선
d=(b[:,1:]!=b[:,:-1])&(b[:,1:]>=0)&(b[:,:-1]>=0); runs=[]
for x in range(d.shape[1]):
    q=np.r_[0,d[:,x].astype(int),0]; e=np.flatnonzero(np.diff(q)); runs+=[(e[i+1]-e[i],x+o[0],e[i]+o[1]) for i in range(0,len(e),2)]
d2=(b[1:]!=b[:-1])&(b[1:]>=0)&(b[:-1]>=0)
for z in range(d2.shape[0]):
    q=np.r_[0,d2[z].astype(int),0]; e=np.flatnonzero(np.diff(q)); runs+=[(e[i+1]-e[i],e[i]+o[0],-(z+o[1])) for i in range(0,len(e),2)]
print('색 경계 곧은 선 긴 것',sorted(runs)[::-1][:8],'32칸↑',sum(a[0]>=32 for a in runs))
bx=[int(c) for c in Counter((sf[np.char.find(sf,'_fence')>0]).tolist()).values()][:1]
D=json.load(open(WS/'QA/22-8/건물재기.json',encoding='utf8')); print('황혼 안 건물',[(e['이름'],e['자리']) for e in D if 2060<e['자리'][0]<3500 and 880<e['자리'][2]<1960])
# 바람: 고원 위 맨잔디 흙 반점
M=load('바람'); o=M['o']; t=M['names'][M['top']].astype(str); s=M['names'][M['sf']].astype(str); hi=M['hg']-64>125; q=(t=='coarse_dirt')&(s=='coarse_dirt')&hi; l,n=ndi.label(ndi.binary_closing(q)); a=np.bincount(l.ravel())[1:]; big=np.flatnonzero(a>=30)+1; cir=[]
for k,sl in zip(range(1,n+1),ndi.find_objects(l)):
    if a[k-1]>=30: z=(l[sl]==k); p=(z&~ndi.binary_erosion(z)).sum(); cir.append(4*np.pi*z.sum()/max(1,(p*1.1))**2)
print('고원 위 거친 흙 반점(30칸↑)',len(big),'넓이 중앙',np.median(a[big-1]),'둥근 정도 중앙',np.round(np.median(cir),2))
