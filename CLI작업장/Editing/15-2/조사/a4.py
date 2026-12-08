import numpy as np, json, itertools
from scipy import ndimage as ndi
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg']; hs=d['hs']; art=d['art']; hga=d['hga']
ocean=np.load("Editing/15-2/조사/ocean.npy")
S=4
HS=ndi.maximum_filter(hs,size=S)[::S,::S].astype(np.float32)
HG=hg[::S,::S].astype(np.float32)
# 1) 전역 높은 지점 상위(NMS 400) - hs 기준(나무 포함), 그리고 hga 기준
def nms(A,r,k):
    A=A.copy(); res=[]
    for _ in range(k):
        i=np.unravel_index(np.argmax(A),A.shape); v=A[i]; res.append((int(i[1]*S),int(i[0]*S),int(v)))
        z,x=i; rr=r//S; A[max(0,z-rr):z+rr+1,max(0,x-rr):x+rr+1]=-999
    return res
HA=ndi.maximum_filter(hga,size=S)[::S,::S].astype(np.float32)
base=np.load("Editing/15-2/조사/base4.npy")
top_hs=nms(HS,400,14); top_ga=nms(HA,400,14)
big=ndi.median_filter(HG,size=129)  # 516칸 기준면
def prom(x,z,v): return int(v-big[z//S,x//S])
print('윗면(나무·건물 포함) 상위'); [print(t,prom(*t)) for t in top_hs]
print('땅+인공 상위'); [print(t,prom(*t)) for t in top_ga]
# 2) 이름 붙은 랜드마크 (실측 최고점 자리)
LM=[('화산 정상',1048,1204,299),('툰드라 북부 최고봉',3664,340,309),('바람 중앙 고원 신전',5048,1752,308),('레아루카리아 학원',1788,4820,280),
('황혼 최고 능선',3176,1280,258),('엘프 고목',852,2852,255),('쌍둥이산 서봉',1749,3775,244),('로비 풍차(고원)',2908,3200,244),('쌍둥이산 동봉',1838,3787,235),
('툰드라 성채 탑',4160,956,201),('사막 큰 피라미드',4968,3492,200),('황혼 남쪽 언덕',2490,1762,190),
('거인 뼈',2742,2100,121),('봉화탑',1602,2306,124),('그루터기',1848,2348,116),('무너진 성문',2401,2557,95),('팔각 영묘',2134,2722,93),('왕의 거상',1421,2633,101),('분홍 샘',2505,1873,114),('삼각3 망루',1018,2302,130)]
# 실제 최고값 다시 잼(±12)
LM2=[]
for n,x,z,y in LM:
    s=np.s_[z-12:z+13,x-12:x+13]; v=int(hs[s].max()); LM2.append((n,x,z,v))
print(LM2)
def los(px,pz,py,tx,tz,ty):
    dd=np.hypot(tx-px,tz-pz); n=int(dd/S)
    if n<3: return True
    t=np.linspace(0,1,n+1)[1:-1]
    xs=px+(tx-px)*t; zs=pz+(tz-pz)*t; ys=py+(ty-py)*t
    keep=(t*dd>6)&((1-t)*dd>10)
    occ=HS[(zs/S).astype(int).clip(0,1499),(xs/S).astype(int).clip(0,1499)]
    return bool(np.all(occ[keep]<ys[keep]))
# 3) 가운데 들 격자에서 보이는 것
x0,x1,z0,z1=1350,2800,1650,2900
pts=[(x,z) for z in range(z0+16,z1,32) for x in range(x0+16,x1,32) if not ocean[z,x] and hs[z,x]<=hg[z,x]+1]
res={n:[] for n,*_ in LM2}
cnt320=[];cnt512=[];cntany=[];big320=[];big512=[];bigany=[]
for (px,pz) in pts:
    py=hg[pz,px]+1.6; c3=c5=ca=b3=b5=ba=0
    for (n,x,z,y) in LM2:
        dd=np.hypot(x-px,z-pz)
        if dd>1500: continue
        v=los(px,pz,py,x,z,y-1)
        if v:
            res[n].append(dd); ca+=1
            bigm = y>=190
            if dd<=320: c3+=1; b3+=bigm
            if dd<=512: c5+=1; b5+=bigm
            ba+=bigm
    cnt320.append(c3);cnt512.append(c5);cntany.append(ca);big320.append(b3);big512.append(b5);bigany.append(ba)
cnt320=np.array(cnt320);cnt512=np.array(cnt512);big320=np.array(big320);big512=np.array(big512);bigany=np.array(bigany)
o=dict(격자점=len(pts),
 아무것도_320안_안보임=round(float((cnt320==0).mean()),3), 아무것도_512안_안보임=round(float((cnt512==0).mean()),3),
 큰랜드마크Y190이상_320안_보임=round(float((big320>0).mean()),3), 큰랜드마크_512안_보임=round(float((big512>0).mean()),3), 큰랜드마크_1500안_거리무시_보임=round(float((bigany>0).mean()),3))
o['랜드마크별_보이는격자비율(거리무시,1500안)']={n:[round(len(v)/len(pts),3), int(np.min(v)) if v else None, int(np.median(v)) if v else None] for n,v in res.items()}
o['랜드마크별_320안_보이는격자비율']={n:round(sum(1 for q in v if q<=320)/len(pts),3) for n,v in res.items()}
# 가장 가까운 큰 랜드마크까지 거리 (가운데 들 중심)
cx,cz=2075,2275
o['들중심']=[cx,cz]; o['들중심에서_랜드마크거리']={n:int(np.hypot(x-cx,z-cz)) for n,x,z,y in LM2}
# 4) 큰 랜드마크 서로 보임
B=[l for l in LM2 if l[3]>=190]
M=[]
for a,b in itertools.combinations(B,2):
    dd=int(np.hypot(a[1]-b[1],a[2]-b[2]))
    v=los(a[1],a[2],a[3]+0.5,b[1],b[2],b[3]-1)
    M.append([a[0],b[0],dd,v])
o['큰랜드마크_서로보임(꼭대기끼리, 거리)']=M
o['윗면상위']=[[*t,prom(*t)] for t in top_hs]; o['땅인공상위']=[[*t,prom(*t)] for t in top_ga]; o['랜드마크실측']=LM2
json.dump(o,open("Editing/15-2/조사/a4.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in o.items() if k not in('윗면상위','땅인공상위')},ensure_ascii=False,indent=0))
