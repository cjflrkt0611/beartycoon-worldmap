import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy import ndimage as nd
g=load('ground',False).astype(np.float32); f=load('fluid',False); cls=load('cls',False); gn=load('gname',False)
wet=f>g
def radial(M, cz, cx, n=360):
    """M: bool [z,x] 채운 모양. 중심에서 바깥 경계 반지름(마지막 참 칸)"""
    H,W=M.shape; R=[]
    rr=np.arange(0,max(H,W),0.5)
    for a in np.linspace(0,2*np.pi,n,endpoint=False):
        zs=(cz+rr*np.sin(a)).astype(int); xs=(cx+rr*np.cos(a)).astype(int)
        ok=(zs>=0)&(zs<H)&(xs>=0)&(xs<W); v=np.zeros(len(rr),bool); v[ok]=M[zs[ok],xs[ok]]
        idx=np.nonzero(v)[0]; R.append(rr[idx[-1]] if len(idx) else 0)
    R=np.array(R); return R
def metrics(name, M, x0, z0, ring_inner=None):
    lab,n=nd.label(M); 
    if n==0: return
    sz=np.bincount(lab.ravel()); sz[0]=0; M=lab==np.argmax(sz)
    Mf=nd.binary_fill_holes(M)
    cz,cx=nd.center_of_mass(Mf)
    R=radial(Mf,cz,cx)
    A_=Mf.sum(); P=(Mf ^ nd.binary_erosion(Mf)).sum()
    circ=4*np.pi*A_/(P*1.11)**2 if P else 0   # 8방향 경계 칸 보정
    # 거울 대칭: 중심 지나는 세로·가로축 기준 IoU
    zc,xc=int(round(cz)),int(round(cx)); h=min(zc,Mf.shape[0]-zc-1); w=min(xc,Mf.shape[1]-xc-1)
    sub=Mf[zc-h:zc+h+1,xc-w:xc+w+1]
    iou_lr=(sub&sub[:,::-1]).sum()/max((sub|sub[:,::-1]).sum(),1); iou_ud=(sub&sub[::-1]).sum()/max((sub|sub[::-1]).sum(),1)
    out=dict(이름=name, 중심=[int(cx+x0),int(cz+z0)], 면적=int(A_), 평균반지름=round(float(R.mean()),1), 반지름변동=round(float(R.std()/R.mean()),3), 원형도=round(float(circ),3), 좌우대칭IoU=round(float(iou_lr),3), 상하대칭IoU=round(float(iou_ud),3))
    if ring_inner is not None:
        Ri=radial(~M & Mf, cz, cx) if False else None
    print(out); return out
res=[]
# 1 화산 돌 원판
x0,z0,x1,z1=150,150,2050,2100; s=(slice(z0,z1),slice(x0,x1))
stoneish=np.isin(gn[s],[i for i,n in enumerate(BL) if n in ('stone','andesite','tuff','basalt','smooth_basalt','blackstone','gravel','cobblestone','magma_block','obsidian','sulfur','potent_sulfur')])|wet[s]
M=nd.binary_closing(stoneish,iterations=6)
res.append(metrics('화산 돌 원판',M,x0,z0))
# 2 늪 물+섬 외곽
x0,z0,x1,z1=1200,3950,2400,4950; s=(slice(z0,z1),slice(x0,x1))
M=nd.binary_closing(wet[s]|np.isin(gn[s],[BL.index('mud')]),iterations=12)
res.append(metrics('늪 물 외곽',M,x0,z0))
# 3 엘프 고리 언덕
x0,z0,x1,z1=540,2410,1440,3310; s=(slice(z0,z1),slice(x0,x1)); G=g[s]
base=np.percentile(G,40); M=G>base+12
res.append(metrics('엘프 고리 언덕(바깥)',M,x0,z0))
# 4 황혼 운석구 고리
x0,z0,x1,z1=2100,880,3450,1980; s=(slice(z0,z1),slice(x0,x1)); G=g[s]
base=np.percentile(G,40); M=G>base+25
res.append(metrics('황혼 운석구 고리 능선(바깥)',M,x0,z0))
# 5 쌍둥이산 덩어리 대칭
x0,z0,x1,z1=1450,3500,2150,3990; s=(slice(z0,z1),slice(x0,x1)); G=g[s]
M=G>110
res.append(metrics('쌍둥이산(Y110 이상)',M,x0,z0))
# 6 사막 외벽 고리
x0,z0,x1,z1=3950,2500,5950,4350; s=(slice(z0,z1),slice(x0,x1))
M=np.isin(gn[s],[i for i,n in enumerate(BL) if 'terracotta' in n or n in ('red_sand',)])
M=nd.binary_closing(M,iterations=8)
res.append(metrics('사막 외벽(테라코타) 고리',M,x0,z0))
# 7 바람 고원 6개 (Y200 이상 덩어리)
x0,z0,x1,z1=4150,1350,5700,2450; s=(slice(z0,z1),slice(x0,x1)); G=g[s]
lab,n=nd.label(G>200); sz=np.bincount(lab.ravel()); 
for j in np.argsort(-sz)[1:8]:
    if sz[j]<3000: continue
    res.append(metrics(f'바람 고원 #{j}',lab==j,x0,z0))
json.dump(res,open(A/'rings.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
