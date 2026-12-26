"""낸 길을 따라 실제 블록 높이를 읽어 걸음 재기"""
import sys; from 걸음 import *
nm=sys.argv[1]; V=load(nm)[0]; H,K=feet(V); d=np.load(ED/f'길_{nm}.npz'); T=C.tables()
N_=['서: 골짜기→굴','서: 북쪽 산자락→굴','서: 굴→정상','동: 옛 돌길→연못','동: 골짜기→연못','동: 연못→정상']
for i,n in enumerate(N_):
    q=d[f'q{i}']; c=[]; 
    for z,x,h in q:
        k=(int(round(z)),int(round(x)))
        if not c or c[-1][:2]!=k: c.append((*k,h))
    f=[]; miss=0; bad=[]; ps=[]
    for z,x,h in c:
        y=[v for v in range(int(h)+40-6,int(h)+40+7) if H[v,z,x]>=0]; 
        if not y: miss+=1; bad.append((x+1440,round(h,1),z+3440)); continue
        f.append(H[min(y,key=lambda v:abs(v+1-40-h-1)),z,x]/2); ps.append((x+1440,z+3440))
    f=np.array(f); dh=np.diff(f); w=np.array([np.abs(f[a+4]-f[a]) for a in range(len(f)-4)]); run=mx=0
    for u in dh: run=run+1 if u>=1 else 0; mx=max(mx,run)
    print(n,'칸',len(c),'못 서는 칸',miss,'높이',f[0]-40,'→',f[-1]-40,'한 칸 턱',int((np.abs(dh)==1).sum()),'두 칸↑ 턱',int((np.abs(dh)>1).sum()),'잇단 턱 최대',mx,'평균 기울기 1:%.1f'%(len(c)/max(1,abs(f[-1]-f[0]))),'네 칸에 오름 최대',w.max(), '못 섬', bad[:4], '두칸턱', [ps[i] for i in np.nonzero(np.abs(dh)>1)[0]][:6])

# 길턱(과 굴) 안으로만 걸어 끝까지 가는지, 잇단 턱
from 오르기 import graph, gentle
m=ndi.binary_dilation(d['mask'],iterations=2)[60:660,60:620]; A,pos,idx,hv=graph(V,60,660,60,620); ok=m[pos[:,1],pos[:,2]]; A=A[ok][:,ok]; pos,hv=pos[ok],hv[ok]
def near(q): z,x,h=q; e=np.abs(pos[:,1]+60-z)+np.abs(pos[:,2]+60-x)+np.abs(hv/2-41-h)*2; return int(e.argmin())
for i,n in enumerate(N_): a,b=near(d[f'q{i}'][14 if i == 0 else 0]),near(d[f'q{i}'][-1]); print(n,'길턱만 따라',gentle(A,hv,a,b,pos),'/ 내려올 때',gentle(A,hv,b,a,pos)[:2])
