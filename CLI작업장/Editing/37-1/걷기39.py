"""37-9 (읽기만) ① 말 없는 매머드 두 마리 자리 ② 걸어 다닐 사람의 길 ③ 옮긴 사람을 볼 자리. 결과 걷기39.json. 자리39.py 뒤에 돌림"""
from 자리39 import *; from 움직임 import look
WPO={'서기','편히','들기','걷기','뛰기','한손허리','허리손','팔짱','안기','손흔듦','어깨짐','메기','짐지기','이고서기','높이들기','가리킴','읽기','쓸기','기댐'}
def path(a):
    n,PP,view,*bs=a; from 전원 import E; k,v=list(PP.items())[0]; out={}
    b,sc,name=body(k); m=b.meta; fn=E[k][2].__name__; mv=max(1.6,min(3.,rad(vox(b,sc))*1.6))
    V,O=load(v,20); W,air,sol,st,hot=weight(V); x,y,z,yaw=v[:4]; iy=int(y)-O[1]; P=vox(b,sc); r=rad(P)
    wetb=np.array([q.endswith(('_leaves','ice')) for q in np.array(io.REG.names).astype(str)]+[False])[V]; S=st[iy]&~hot[iy-1:iy+2].any(0)&~wetb[iy-1]; sky=~(~air)[iy+1:].any(0)
    ok=lambda X,Z: S[int(Z//1)-O[2],int(X//1)-O[0]]
    def body_ok(X,Z): R=max(.45,r*.75); return all(ok(X+R*math.cos(t),Z+R*math.sin(t)) for t in np.linspace(0,2*np.pi,9)[:-1]) and ok(X,Z)
    if len(PP)==1 and fn in('human','lava2') and m.get('자세') in WPO and not m.get('뜸') and not m.get('앉') and k not in FIXED and y==int(y) and '돌' not in b.J and k not in('buseureo',):
        best=None
        for t in range(0,360,15):
            dx,dz=math.sin(math.radians(t)),math.cos(math.radians(t)); L=0
            while L<14 and body_ok(x+dx*(L+.25),z+dz*(L+.25)) and over(P,W,O,x+dx*(L+.25),y,z+dz*(L+.25),-t)<.012: L+=.25
            s=L-.15*(math.hypot(x+dx*L/2-view[0],z+dz*L/2-view[2])>9)
            if L>=3 and (best is None or s>best[0]): best=(s,L,t,dx,dz)
        if best: out['길']=(k,round(best[1],2),(-best[2]+180)%360-180,bool(sky[int(z//1)-O[2],int(x//1)-O[0]]),fn,m.get('자세'))
    # 보는 자리: 사람과 겹치거나 막히면 다시
    Q=[(q[0],q[2],rad(vox(*body(i)[:2])),body(i)[0].height()*.9375/16*body(i)[1]) for i,q in PP.items()]; cx=sum(q[0] for q in Q)/len(Q); cz=sum(q[1] for q in Q)/len(Q); hh=max(q[3] for q in Q); full=W.max(-1)>.45
    if bs and bs[0]: k_,q=bs[0]; b_,s_,_=body(k_); QB=[(q[0],q[2],rad(vox(b_,s_)),b_.height()*.9375/16*s_)]
    else: QB=[]
    def los(X,Y,Z):
        for q in Q+QB:
            for h in((.35,.6,.88) if q not in QB else (.4,.6,.85)):
                e=np.array([X,Y+1.62,Z]); t=np.array([q[0],y+q[3]*h,q[1]]); d=np.linalg.norm(t-e); nstep=int(d*5)+2
                for s in np.linspace(0,max(0,1-(q[2]*.28)/d),nstep):
                    c=e+(t-e)*s; i=(int(c[1]//1)-O[1],int(c[2]//1)-O[2],int(c[0]//1)-O[0])
                    if full[i]: return False
        return True
    far=lambda X,Z: min(math.hypot(X-q[0],Z-q[1])-q[2] for q in Q)
    def sep(X,Z):   # 짝이 서로 가리지 않게 벌어져 보이는 각
        A=[math.degrees(math.atan2(q[0]-X,q[1]-Z)) for q in Q]; return min([abs((a-b+180)%360-180) for i,a in enumerate(A) for b in A[:i]] or [60])
    X,Y,Z=view; f=np.mean([[-math.sin(math.radians(q[3])),math.cos(math.radians(q[3]))] for q in PP.values()],0); fr=lambda X,Z:(np.array([X-cx,Z-cz])@f)/max(.1,math.hypot(X-cx,Z-cz)); one_=len(PP)==1
    if not((1.4 if hh<2.2 else 2.4)<far(X,Z)<8 and los(X,Y,Z) and 24<sep(X,Z)<85 and not QB and (not one_ or fr(X,Z)>.35)):
        c=[]
        for i in range(-10,11):
            for j in range(-10,11):
                X,Z=math.floor(cx)+i+.5,math.floor(cz)+j+.5; d=far(X,Z)
                if not (1.4 if hh<2.2 else 2.4)<d<9: continue
                if QB:   # 짐승이 함께 보이게: 둘 다 3칸 넘게 떨어지고 한 화면에
                    u1=np.array([Q[0][0]-X,Q[0][1]-Z]); u2=np.array([QB[0][0]-X,QB[0][1]-Z]); ang=math.degrees(math.acos(np.clip(u1@u2/np.hypot(*u1)/np.hypot(*u2),-1,1)))
                    if np.hypot(*u1)<2.6 or np.hypot(*u2)<QB[0][2]+2.6 or not 16<ang<50: continue
                for dy in(0,1,-1,2):
                    if st[iy+dy,int(Z//1)-O[2],int(X//1)-O[0]] and not hot[iy+dy,int(Z//1)-O[2],int(X//1)-O[0]]: v_=np.array([X-cx,Z-cz]); c.append((abs(d-2.2-hh*.55)+abs(dy)*.8-(4.5 if one_ else 2)*(v_@f)/np.hypot(*v_),X,y+dy,Z)); break
        c.sort(); L_=[q for q in c if los(*q[1:])]; g=next((q for q in L_ if 24<sep(q[1],q[3])<85),None) or next(iter(L_),None); out['보기']=list(g[1:]) if g else None; out['앞']=round(float(fr(g[1],g[3])),2) if g else None
    return n,out
if __name__=='__main__':
    from 카드 import G; g={q['번호']:q for q in G}; Z={}
    for n,k,d in((144,'짐매머드',(4.5,-4.5)),(145,'아기매머드',(3,2))):
        p=list(g[n]['사람'].values())[0]; b,sc,_=body(k); _,o,i,_=solve((n,{k:(p[0]+d[0],p[1],p[2]+d[1],p[3])},p[:3],9.)); P=vox(b,sc); Z[k]=o[k]; print(k,o,i,'사람과',round(math.hypot(o[k][0]-p[0],o[k][2]-p[2]),1),'칸 몸 반지름',round(rad(P),1))
    with Pool(7) as p: L=p.map(path,[(q['번호'],q['사람'],q['보기'],{144:('짐매머드',Z['짐매머드']),145:('아기매머드',Z['아기매머드'])}.get(q['번호'])) for q in G if not q.get('무리')],chunksize=3)
    ways={n:o['길'] for n,o in L if '길' in o}; views={n:o['보기'] for n,o in L if '보기' in o}
    json.dump(dict(짐승=Z,길=ways,보기=views),open('걷기39.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    import collections; print('걸을 수 있는 사람',len(ways),collections.Counter(g[n]['마을'] for n in ways)); print('앞에서 못 봄',[(n,g[n]['마을'],o['앞']) for n,o in L if len(g[n]['사람'])==1 and o.get('앞') is not None and o['앞']<.35]); print('볼 자리 다시',len(views),'못 찾음',[n for n,v in views.items() if not v]); print(g[127]['사람'],views.get(127)); None
