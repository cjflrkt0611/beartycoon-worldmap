import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy import ndimage as nd
g=load('ground',False).astype(np.float32); f=load('fluid',False)
gs=nd.gaussian_filter(g,3)
def crest(name,cx,cz,r0,r1,angs=(0,360)):
    R=[];Hh=[]
    for a in np.radians(np.arange(*angs,2)):
        rr=np.arange(r0,r1); xs=(cx+rr*np.cos(a)).astype(int); zs=(cz+rr*np.sin(a)).astype(int)
        h=gs[zs,xs]; i=np.argmax(h); R.append(rr[i]); Hh.append(h[i])
    R=np.array(R);Hh=np.array(Hh)
    o=dict(이름=name,중심=[cx,cz],능선반지름평균=round(float(R.mean()),1),능선반지름변동=round(float(R.std()/R.mean()),3),능선높이범위=[int(Hh.min()),int(np.median(Hh)),int(Hh.max())],능선높이변동=round(float(Hh.std()/(Hh.mean()-g[cz,cx])),3))
    print(o); return o
def edge(name,cx,cz,r0,r1,angs):
    wet=f>g; R=[]
    for a in np.radians(np.arange(angs[0],angs[1],2)):
        rr=np.arange(r0,r1); xs=(cx+rr*np.cos(a)).astype(int); zs=(cz+rr*np.sin(a)).astype(int)
        v=wet[zs,xs]; last=np.nan; dry=0
        for k in range(len(rr)):
            if v[k]: last=rr[k]; dry=0
            else:
                dry+=1
                if dry>=40 and not np.isnan(last): break
        R.append(last)
    R=np.array(R); R=R[~np.isnan(R)]
    o=dict(이름=name,중심=[cx,cz],물가반지름평균=round(float(R.mean()),1),물가반지름변동=round(float(R.std()/R.mean()),3),각도=list(angs)); print(o); return o
res=[crest('엘프 고리 언덕 능선',985,2870,120,460),
     crest('황혼 운석구 능선',2760,1420,200,700),
     edge('늪 남쪽 반원 물가(각 20–160°)',1798,4400,100,700,(20,160,1)),
     edge('늪 전체 물가',1798,4440,100,700,(0,360,1))]
# 늪 북쪽 직선: z 3985-4005 사이 물 경계의 z 위치 분포 (x 1350–2250)
wet=f>g; zs=[]
for x in range(1350,2250):
    col=wet[3940:4100,x]; i=np.nonzero(col)[0]
    if len(i): zs.append(3940+i[0])
zs=np.array(zs); print('늪 북쪽 물 시작 z: 중앙',np.median(zs),'±1 안 비율',np.mean(np.abs(zs-np.median(zs))<=1), '±3',np.mean(np.abs(zs-np.median(zs))<=3), len(zs))
res.append(dict(이름='늪 북쪽 가장자리 직선',x범위=[1350,2250],z중앙=float(np.median(zs)),비율_1칸안=float(np.mean(np.abs(zs-np.median(zs))<=1)),비율_3칸안=float(np.mean(np.abs(zs-np.median(zs))<=3))))
json.dump(res,open(A/'crest.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
