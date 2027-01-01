"""빈 땅에 새 구경거리 자리를 고르게(읽기만). 큰 것 24칸 높이·중간 13칸·작은 것 6칸. python 새끌림.py → 본/새끌림.json"""
from 끌림 import *; import heapq
z=np.load('../43-0/본/끌림.npz'); cnt=z['cnt'].copy(); sec=z['sec'].copy(); S=json.load(open('../43-0/본/끌림_있는것.json',encoding='utf8')); Dp=cKDTree([s[:2] for s in S]); near0=np.zeros(len(Q),bool)
for s in S: near0[TQ.query_ball_point(s[:2],72)]=1      # 숲속처럼 안 보여도 코앞이면 만난 것으로 침
cov=(cnt>0)|near0; print('처음: 보이거나 72칸 안',f'{cov.mean():.0%}')
간격=float(sys.argv[1]) if len(sys.argv)>1 else 240; 조용={5,6}; 사막안=lambda x,z:math.hypot(x-4990,z-3480)<760
# 놓을 자리: 24칸 눈금, 둘레 11칸이 땅·평평(7칸 안), 지은 것 없음, 물 없음, 나무 적음, 둘레보다 조금 높은 곳이 좋음
art2=ND.maximum_filter(art,21); gf=g.astype(np.float32); flat=ND.maximum_filter(gf,11)-ND.minimum_filter(gf,11); wet=ND.maximum_filter((fl>g),13); tr=ND.uniform_filter(tree.astype(np.float32),13); rise=gf-ND.uniform_filter(gf,129); C=[]
bear=json.load(open('../40-1/자리.json',encoding='utf8')); BT=cKDTree([(v['곰자리'][0],v['곰자리'][2]) for v in bear.values()])
강=np.zeros((6000,6000),bool)
for cz in range(12,5990,24):
    for cx in range(12,5990,24):
        if not(land[cz,cx] and 밖[cz,cx]) or art2[cz,cx] or wet[cz,cx] or flat[cz,cx]>7 or tr[cz,cx]>.45: continue
        q=Dp.query((cx,cz))[0]; r=int(R[cz//4,cx//4]); lim=(1.3 if r in 조용 or 사막안(cx,cz) else 1.)*간격
        if q<lim*.68 or BT.query((cx,cz))[0]<30: continue
        C.append((cx,cz,r,lim))
print('놓을 수 있는 자리',len(C)); V={}
def 덮(c,h): x,z_,r,lim=c; v=보임(x,z_,float(g[z_,x])+h); n=np.array(TQ.query_ball_point((x,z_),72),dtype=int); return np.union1d(v,n)
H1={k:덮(c,13) for k,c in enumerate(C)}; 고름=[]; hp=[(-len(v)*(1+.004*max(0,min(25,rise[C[k][1],C[k][0]]))),k) for k,v in H1.items()]; heapq.heapify(hp); c2=cov.copy()
def gain(k): v=H1[k]; return (~c2[v]).sum()+.25*((cnt2[v]==1).sum())
cnt2=cnt.copy(); 곡=[]
while hp:
    _,k=heapq.heappop(hp); x,z_,r,lim=C[k]
    if any(math.hypot(x-a[0],z_-a[1])<max(lim,a[3]) for a in 고름): continue
    w=gain(k)*(1+.004*max(0,min(25,rise[z_,x])))
    if hp and w<-hp[0][0]-1e-9: heapq.heappush(hp,(-w,k)); continue
    if w<6: break
    c2[H1[k]]=1; cnt2[H1[k]]+=1; 고름.append([x,z_,r,lim,len(H1[k])]); 곡.append(round(float(c2.mean()),3))
print('새 자리',len(고름),'덮은 땅 10곳마다',곡[9::10],'끝',곡[-1])
# 크기: 둘레 600칸에서 가장 잘 보이는 것을 큰 것으로, 나머지는 잘 보이는 순으로 중간·작은 것
O=sorted(range(len(고름)),key=lambda i:-고름[i][4]); 크={}; 
for i in O: 크[i]='큰' if all(math.hypot(고름[i][0]-고름[j][0],고름[i][1]-고름[j][1])>900 for j in 크 if 크[j]=='큰') else None
rest=[i for i in O if 크[i] is None]
for r_ in {a[2] for a in 고름}:
    q=[i for i in rest if 고름[i][2]==r_]; [크.__setitem__(i,'중간' if n<len(q)*.45 else '작은') for n,i in enumerate(q)]   # 지역 안에서 섞이게
cov3=cov.copy(); cn=cnt.copy(); se=sec.copy(); N=[]
for i,a in enumerate(고름):
    h={'큰':24,'중간':13,'작은':6}[크[i]]; v=보임(a[0],a[1],float(g[a[1],a[0]])+h); n=np.array(TQ.query_ball_point(a[:2],72),dtype=int); cov3[v]=1; cov3[n]=1; cn[v]+=1; se[v,((np.arctan2(a[1]-Q[v,1],a[0]-Q[v,0])/math.pi*4)%8).astype(int)]=1; N.append(dict(x=a[0],z=a[1],y=int(g[a[1],a[0]]),지역=이름[a[2]],크기=크[i],본땅=round(len(v)*576)))
import collections; print(collections.Counter(n['크기'] for n in N)); print('하나라도 보임',f'{(cnt>0).mean():.0%} → {(cn>0).mean():.0%}','보이거나 코앞',f'{cov.mean():.0%} → {cov3.mean():.0%}','두 쪽 이상',f'{(sec.sum(1)>1).mean():.0%} → {(se.sum(1)>1).mean():.0%}')
# 아무 데서나 가장 가까운 것까지
T0=cKDTree([s[:2] for s in S]); T1=cKDTree([s[:2] for s in S]+[(n['x'],n['z']) for n in N]); a,b=T0.query(Q)[0]/5.612,T1.query(Q)[0]/5.612; print('달려서 가장 가까운 것까지 초: 가운데',round(np.median(a)),'→',round(np.median(b)),' 90%',round(np.percentile(a,90)),'→',round(np.percentile(b,90)),' 40초 넘는 땅',f'{(a>40).mean():.0%} → {(b>40).mean():.0%}')
표=[]
for i,nm in enumerate(이름):
    m=RQ==i; k=m.sum()*576/1e6
    if k: p0=sum(s[4]==i for s in S); p1=sum(n['지역']==nm for n in N); 표.append([nm,round(k,2),p0,p1,round(float(cov[m].mean()),2),round(float(cov3[m].mean()),2),round(k*1e6/max(p0+p1,1)/1e4,1)]); print(f'  {nm:10s} {k:5.2f}km² 있는 {p0:3d} 새 {p1:3d}  {cov[m].mean():4.0%} → {cov3[m].mean():4.0%}  하나당 {k*100/max(p0+p1,1):.1f}만칸')
json.dump(dict(새=N,표=표),open('../43-0/본/새끌림.json','w',encoding='utf8'),ensure_ascii=False); np.savez('../43-0/본/새끌림.npz',cov=cov,cov3=cov3)
