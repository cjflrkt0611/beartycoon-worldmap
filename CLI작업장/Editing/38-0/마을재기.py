"""38-0 마을이 왜 마을 같지 않나: 건물 사이·사람·앞마당 살림을 셈(정본 읽기만). python 마을재기.py"""
import sys,os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../37-1'); sys.path[:0]=['.','../22-0','../../Source']
from 공용 import *; import 건물대조 as GG, collections; from 걷는땅 import BOX,read,walk; from 카드 import G; import scipy.ndimage as ND; from multiprocessing import Pool; from scipy.spatial import cKDTree
LOG=GG.log_entries()
살림=('barrel','chest','crafting_table','composter','hay_block','cauldron','campfire','loom','anvil','grindstone','smoker','furnace','bell','decorated_pot','flower_pot','potted','_shelf','lectern','stonecutter','cartography','fletching','beehive','_bed','item_frame','banner','_sign')
def f(v):
    b=BOX[v]; V,nm=read(b); air,sol,st,ok,L=walk(V,nm); sky=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); c=np.bincount(L[ok&sky]); W=L==c.argmax(); 밖=(W&sky); area=int(밖.any(0).sum())
    B=[]
    for i,e in enumerate(LOG):
        q=e.get('box') if isinstance(e,dict) else None
        if not q: continue
        x=(q['x1']+q['x2'])/2; z=(q['z1']+q['z2'])/2; w,d,h=abs(q['x2']-q['x1'])+1,abs(q['z2']-q['z1'])+1,q['y2']-q['y1']+1
        if b[0]<=x<b[1] and b[2]<=z<b[3] and min(w,d)>=9 and h>=9 and max(w,d)<90: B.append((x,z,w,d,h))
    # 겹친 기록은 하나로
    K=[]
    for q in sorted(B,key=lambda q:-q[2]*q[3]):
        if all(abs(q[0]-k[0])>(k[2]+q[2])/3 or abs(q[1]-k[1])>(k[3]+q[3])/3 for k in K): K.append(q)
    gap=[]
    for a in K:
        o=[max(abs(a[0]-k[0])-(a[2]+k[2])/2,abs(a[1]-k[1])-(a[3]+k[3])/2,0) for k in K if k is not a]
        if o: gap.append(min(o))
    P=[p for g in G for p in g['사람'].values() if b[0]<=p[0]<b[1] and b[2]<=p[2]<b[3]]; has=np.array([any(q in n for q in 살림) for n in nm]+[False])[V]; near=ND.binary_dilation(밖,iterations=2); prop=int((has&near).sum())
    # 한 사람이 서서 24칸 안에 보이는 것: 마을 길 아무 데나 400곳
    pts=np.argwhere(밖.any(0)); 
    if K: hull=[k for k in K]; m=np.zeros(area and 밖.any(0).shape,bool); yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]; [m.__ior__((abs(xx+b[0]-k[0])<k[2]/2+16)&(abs(yy+b[2]-k[1])<k[3]/2+16)) for k in K]; pts=np.argwhere(밖.any(0)&m)
    rng=np.random.default_rng(0); q=pts[rng.choice(len(pts),min(800,len(pts)),replace=False)]+[b[2],b[0]]; q=q[:,::-1]
    pp=np.array([(p[0],p[2]) for p in P]) if P else np.zeros((0,2)); n24=np.array([(np.hypot(*(pp-a).T)<24).sum() for a in q]) if len(pp) else np.zeros(1); pr=np.argwhere((has&near).any(0))+[b[2],b[0]]; t=cKDTree(pr[:,::-1]) if len(pr) else None; np8=np.array([len(t.query_ball_point(a,12)) for a in q]) if t else np.zeros(1)
    return v,len(K),round(np.median(gap),1) if gap else None,round(max(gap),1) if gap else None,len(P),len(pts),prop,round(prop/max(1,len(pts))*1000,1),round(len(pts)/max(1,len(K))),f'{(n24==0).mean():.0%}',f'{(np8==0).mean():.0%}',[ (int(k[0]),int(k[1]),k[2],k[3],k[4]) for k in K] if v=='새벽녘마을' else ''
if __name__=='__main__':
    print('마을 | 건물 | 이웃 건물과 사이(가운데값) | 최대 | 사람 | 건물 둘레 걷는 땅 | 밖에 놓인 살림 | 1000칸마다 살림 | 건물 하나마다 빈 땅 | 24칸 안에 사람이 없는 땅 | 12칸 안에 살림이 없는 땅')
    with Pool(4) as p:
        for r in p.imap(f,['새벽녘마을','매마린마을','모락모락마을','소곤잎새마을','그믐달마을','휘파람마을','삐거덕마을','뭉게굴뚝단지']): print(*r,sep=' | ',flush=True)
