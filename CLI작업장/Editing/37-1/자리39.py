"""37-9 새 몸이 정본의 블록에 파묻히지 않는 자리를 찾음(읽기만). 결과 자리39.json {id:[x,y,z,yaw]}. python 자리39.py [번호…]"""
from 공용 import *; from 후보자리 import grid
import math,scipy.ndimage as ND; from multiprocessing import Pool
FIXED={'ssaegeun','cheombeong','pongdang'}; REF=.22   # 앉은 세 사람은 그 자리 그대로
def vox(b,sc):   # 몸 안쪽 점(칸 단위, 몸 좌표)
    u=.9375/16*sc; P=[]
    for q in b.L:
        n=[max(2,int(np.ceil(h*2*u/REF))+1) for h in q['h']]; g=np.stack(np.meshgrid(*[np.linspace(-.92,.92,k) for k in n],indexing='ij'),-1).reshape(-1,3)*q['h']; P.append((g@q['R'].T+q['t'])*u)
    P=np.concatenate(P); K=np.unique(np.floor(P/REF).astype(int),axis=0); P=(K+.5)*REF; return P[P[:,1]>.12]
def weight(V):
    nm=np.array(io.REG.names).astype(str); ky=np.array(io.REG.keys).astype(str); air,sol,st=grid(V,nm); has=lambda *w:np.array([any(q in k for q in w) for k in nm]+[False])[V]; W=np.where(sol,1.,.6); W[has('carpet','pressure_plate','_sign','torch','button','rail','ladder','vine','lichen','snow','banner')&~has('snow_block')]=0; W[has('leaves')]=.35; W[has('lantern','chain','candle','pot')]=.4; W[has('lava','fire','magma')]=1.5; W[air|(TT['fluid'][V]&~has('lava'))]=0
    lo=np.array(['slab' in k and 'type=bottom' in q for k,q in zip(nm,ky)]+[False])[V]; up=np.array(['slab' in k and 'type=top' in q for k,q in zip(nm,ky)]+[False])[V]; hot=np.array([k in('campfire','soul_campfire','lava','fire','magma_block','cactus','sweet_berry_bush','powder_snow') for k in nm]+[False])[V]
    return np.stack([W*np.where(up,0,1)*np.where(lo,1.6,1),W*np.where(lo,0,1)*np.where(up,1.6,1)],-1),air,sol,st,ND.binary_dilation(hot,np.ones((3,3,3)))   # 위·아래 반칸 따로
def over(P,W,O,x,y,z,yaw):
    a=math.radians(yaw); c,s=math.cos(a),math.sin(a); X=P[:,0]*c-P[:,2]*s+x; Z=P[:,0]*s+P[:,2]*c+z; Y=P[:,1]+y; i=np.floor(np.stack([Y-O[1],Z-O[2],X-O[0]],1)).astype(int); h=((Y%1)>=.5).astype(int)
    ok=((i>=0)&(i<W.shape[:3])).all(1); w=np.ones(len(P)); w[ok]=W[i[ok,0],i[ok,1],i[ok,2],h[ok]]; return float(w.sum())/len(P)
def rad(P): return float(np.percentile(np.hypot(P[:,0],P[:,2]),90))
def load(c,H,up=12): cx,cy,cz=(int(math.floor(v)) for v in c[:3]); lo=max(-64,cy-6); V=rdw(cx-H,cx+H,cz-H,cz+H,lo,cy+up); return V,(cx-H,lo,cz-H)
def body(k):
    from 전원 import E; from 새인물2 import 짐승
    if k in 짐승: f,kw,sc=짐승[k]; return f(**kw),sc,k
    u,name,f,kw,sc=E[k]; return f(**kw),sc,name
def solve(a):
    n,PP,view,mv=a; nt=[]; c=list(PP.values())[0]; H=18+int(mv); V,O=load(c,H); W,air,sol,st,hot=weight(V); furn=np.array([any(w in k for w in('barrel','chest','table','furnace','smoker','loom','composter','anvil','cauldron','lectern','stonecutter','grindstone','bookshelf','crate','hay_block','cushion','bell','trapdoor','fence','wall')) for k in np.array(io.REG.names).astype(str)]+[False])[V]; out={}; info=[]; done=[]
    for k,v in PP.items():
        b,sc,name=body(k); P=vox(b,sc); r=rad(P); hh=b.height()*.9375/16*sc*.72; x,y,z,yaw=v[:4]; y0=y-b.meta.get('seat',0)*.9375/16*sc if k in FIXED else y; o0=over(P,W,O,x,y0,z,yaw)
        if k in FIXED: out[k]=[x,y,z,yaw]; info.append((k,name,round(o0,3),round(o0,3),0,round(r,2))); done.append((x,z,r)); continue
        best=None
        for i in range(int(-mv*2),int(mv*2)+1):
            for j in range(int(-mv*2),int(mv*2)+1):
                d=math.hypot(i,j)/2
                if d>mv: continue
                X,Z=x+i/2,z+j/2; ix,iz=int(X//1)-O[0],int(Z//1)-O[2]; ix2,iz2=int((X-.01)//1)-O[0],int((Z-.01)//1)-O[2]
                for dy in((0,) if d<1 else (0,1,-1) if mv<5 else (0,1,-1,2,-2)):
                    Y=y+dy; iy=int(Y)-O[1]
                    if not(0<iy<st.shape[0]-3) or not(st[iy,iz,ix] and (d==0 or st[iy,iz2,ix2])) or (d>0 and (hot[iy-1:iy+1,iz,ix].any() or furn[iy-1,iz,ix])): continue
                    pen=sum(max(0,(r+q[2])*1.12-math.hypot(X-q[0],Z-q[1]))*1.6 for q in done); vd=math.hypot(X-view[0],Z-view[2]); pen+=max(0,r+.9-vd)*.5*(mv<5); base=d*(.03 if mv<5 else .008)+abs(dy)*.05+pen
                    if best and base>=best[0]: continue
                    for t in(0,-20,20,-45,45,-70,70,-110,110,180):
                        s=base+abs(t)*.0009
                        if best and s>=best[0]: continue
                        s+=over(P,W,O,X,Y,Z,yaw+t)*3
                        th=math.radians(yaw+t); s+=.13*any(W[int(Y+hh)-O[1],int((Z+math.cos(th)*q)//1)-O[2],int((X-math.sin(th)*q)//1)-O[0]].max()>.5 for q in(r+.45,r+1.1))   # 얼굴 바로 앞이 벽
                        if best is None or s<best[0]: best=(s,X,Y,Z,yaw+t)
        if best is None: out[k]=[x,y,z,yaw]; info.append((k,name,round(o0,3),None,0,round(r,2))); done.append((x,z,r)); continue
        s,X,Y,Z,t=best; out[k]=[X,Y,Z,((t+180)%360)-180]; done.append((X,Z,r)); info.append((k,name,round(o0,3),round(over(P,W,O,X,Y,Z,t),3),round(math.hypot(X-x,Z-z),1),round(r,2)))
    for k,q in out.items():   # 돌아볼 때 벽에 박히는 사람
        b,sc,_=body(k); P=vox(b,sc); m=max(over(P,W,O,q[0],q[1],q[2],t) for t in range(0,360,20))
        if m>.13 and k not in FIXED: nt.append(k)
    return n,out,info,nt
if __name__=='__main__':
    from 카드 import G0 as G; S=set(map(int,sys.argv[1:])); big={195:6.,144:4,145:4}
    from 새자리 import 짝; W_={k:g for g in G for k in g['사람']}; P_={a:k for k,(a,_) in 짝.items()}   # 짝은 함께 풀어 서로 겹치지 않게
    J=[]
    for g in G:
        k=list(g['사람'])[0]
        if g.get('무리') or k in 짝 or S and g['번호'] not in S: continue
        J.append((g['번호'],{**g['사람'],**(W_[P_[k]]['사람'] if k in P_ else {})},g['보기'],big.get(g['번호'],3.)))
    with Pool(7) as p: L=p.map(solve,J,chunksize=2)
    p_=Path('자리39.json'); A=json.loads(p_.read_text(encoding='utf8')) if S and p_.exists() else {}; I=[]
    NT=set(json.loads(Path('안돌기39.json').read_text(encoding='utf8'))) if S and Path('안돌기39.json').exists() else set()
    for n,o,i,t in L: NT=(NT-set(o))|set(t)
    json.dump(sorted(NT),open('안돌기39.json','w',encoding='utf8')); print('몸은 안 돌리는 사람',len(NT),sorted(NT))
    for n,o,i,_ in L: A.update(o); I+=[(n,*q) for q in i]
    json.dump(A,open(p_,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    print('앞이 바뀐 사람',len(I)); print('겹침 2% 넘음: 원래',sum(q[3]>.02 for q in I),'→',sum((q[4] or 0)>.02 for q in I),'옮긴 사람',sum(q[5]>.1 for q in I),'못 찾음',[q[:3] for q in I if q[4] is None]); [print(q,A[q[1]]) for q in sorted(I,key=lambda q:-(q[4] if q[4] is not None else 9))[:26]]
