"""12/24 사용자 수정: 13·21·22·24·30·31·32·34·35호 판. 인자: 번호 [씨앗] → 판/<번호>.json. 좌표 (i,r): i 는 +x(들어가며 왼쪽), r 은 +z(안쪽)"""
import sys,json,random,itertools,time; from collections import deque; from pathlib import Path; from 퍼즐판2 import bfs,D4
OUT=Path(__file__).resolve().parent/'판'; T0=time.time()
def g13():          # 물 높이(전 버전 조작): 첫 방은 채우기·비우기·옮겨 붓기, 나머지는 옮겨 붓기만. 어디서든 풀 길이 남는 판
    o=[]
    for n,lo,hi,mx in((2,4,4,8),(3,4,4,9),(3,6,6,10)):
        while 1:
            cap=sorted(random.sample(range(2,mx+1),n),reverse=True)
            if n==2: H=[('붓',0,1),('붓',1,0),('채',0,0),('채',1,1),('비',0,0),('비',1,1)]; s0=(0,0)
            else: H=[('붓',a,b) for a in range(3) for b in range(3) if a!=b]; s0=(cap[0],0,0)
            def act(s,h):
                t=list(s); k,a,b=h
                if k=='붓': v=min(t[a],cap[b]-t[b]); t[a]-=v; t[b]+=v
                else: t[a]=cap[a] if k=='채' else 0
                return tuple(t)
            nx=lambda s:[(j,act(s,h)) for j,h in enumerate(H) if act(s,h)!=s]; al={s0}; q=[s0]
            for s in q: [(al.add(t),q.append(t)) for _,t in nx(s) if t not in al]
            tg=random.choice(sorted(al)); w,_,_=bfs(s0,nx,lambda s:s==tg)
            if not w or not lo<=len(w)<=hi or (n==3 and sum(v>0 for v in tg)<2) or tg[0]==cap[0]: continue
            if n==2 and (min(tg)!=0 or cap[0]<5): continue
            if all(bfs(s,nx,lambda s:s==tg)[0] is not None or s==tg for s in al): break
        o.append({'통':cap,'처음':s0,'목표':tg if n==3 else (tg[0] or None,tg[1] or None),'손잡이':H,'답':w})
    return o
def g21():          # 보이지 않는 외길: 마디 아홉 줄, 꺾이는 곳마다 촛불(셋째 방은 곧은 곳에도)
    o=[]
    for H,lo,hi,c0,c1,fk in((4,12,15,6,8,0),(5,21,25,11,13,0),(7,35,40,17,20,4)):
        while 1:
            p=[(random.randrange(9),0)]; v=0
            while 1:
                q=[k for k in range(4) if k!=(v+2)%4 and 0<=p[-1][0]+D4[k][0]<9 and 0<=p[-1][1]+D4[k][1]<H and (p[-1][0]+D4[k][0],p[-1][1]+D4[k][1]) not in p]
                if not q or len(p)>hi or (p[-1][1]==H-1 and len(p)>=lo and random.random()<.4): break
                v=random.choice(q+[v]*(v in q)*2); p.append((p[-1][0]+D4[v][0],p[-1][1]+D4[v][1]))
            if p[-1][1]!=H-1 or not lo<=len(p)<=hi: continue
            f=[(p[0][0],-1)]+p+[(p[-1][0],H)]; tn=[b for a,b,c in zip(f,f[1:],f[2:]) if (b[0]-a[0],b[1]-a[1])!=(c[0]-b[0],c[1]-b[1])]; sr=[c for c in p if c not in tn]
            if c0<=len(tn)<=c1 and len(sr)>=fk: break
        k=tn+random.sample(sr[1:] if len(sr)>fk else sr,fk); o.append({'W':9,'H':H,'길':p,'촛불':[c for c in p if c in k],'꺾임':len(tn),'답':tn,'길이':3*(len(p)-1)+5})
    return o
def g22():          # 물길: 손잡이 하나 = 색 하나
    o=[]
    for W,H,C,G,Dn,mn,gn in((4,3,3,1,1,2,6),(5,4,5,2,1,3,11),(5,4,6,2,2,3,13)):
        while 1:
            N=[(i,r) for i in range(W) for r in range(H)]; E=[((i,r),(i+1,r)) for i in range(W-1) for r in range(H)]+[((i,r),(i,r+1)) for i in range(W) for r in range(H-1)]; src=(W//2,0); S={src}; T=[]; random.shuffle(E)
            while len(S)<len(N): e=random.choice([e for e in E if (e[0] in S)!=(e[1] in S)]); T.append(e); S|=set(e)
            T+=[e for e in E if e not in T][:random.randint(1,3)]; gt={e:(random.randrange(C),random.random()<.4) for e in random.sample(T,min(gn,len(T)))}
            if len({c for c,_ in gt.values()})<C: continue
            def wet(st):
                op=[e for e in T if e not in gt or (st>>gt[e][0]&1)^gt[e][1]]; S={src}; ch=1
                while ch:
                    ch=0
                    for a,b in op:
                        if (a in S)!=(b in S): S|={a,b}; ch=1
                return S
            ws=[wet(v) for v in range(1<<C)]; far=[n for n in N if n!=src and n[1]>0]; best=None
            for _ in range(200):
                m=random.randrange(1<<C)
                if not mn<=bin(m).count('1')<C: continue
                y=[q for q in far if q in ws[m]]; z=[q for q in far if q not in ws[m]]
                if len(y)<G or len(z)<Dn: continue
                go,dr=random.sample(y,G),random.sample(z,Dn); s_=sorted((bin(v).count('1'),v) for v in range(1<<C) if all(q in ws[v] for q in go) and not any(q in ws[v] for q in dr))
                if s_[0][0]>=mn and len(s_)==1 and min(abs(q[0]-src[0])+q[1] for q in go)>=(2,3,3)[len(o)]: best=(go,dr,s_[0][1]); break
            if best: break
        go,dr,v=best; o.append({'W':W,'H':H,'색수':C,'샘':src,'그릇':go,'구멍':dr,'이음':[[a,b,*(gt.get((a,b),(None,0)))] for a,b in T],'손잡이':[[c] for c in range(C)],'답':[j for j in range(C) if v>>j&1]})
    return o
def g24():          # 화살 바닥: 1 도랑(못 감) 2 노란 자리(멈춤) 3 푸른 자리(모든 화살이 거꾸로) 4~7 화살. 서는 곳은 자리뿐이고 나머지는 모두 흐르는 길
    import os; from concurrent.futures import ProcessPoolExecutor as PE; sd=random.randrange(10**6)
    with PE(6) as ex: R=list(ex.map(one24,[(lv,sd+q*7+lv) for lv in range(3) for q in range(4)]))
    return [max((r for r in R[4*lv:4*lv+4] if r),key=lambda r:r[0])[1] for lv in range(3)]
def one24(a):
    lv,sd=a; random.seed(sd); n,K,sw,mn=((13,14,0,7),(15,19,0,11),(15,17,1,10))[lv]; t1=time.time(); best=None; inn=lambda c:0<=c[0]<n and 0<=c[1]<n
    while time.time()-t1<34:
        s=(n//2,0); g=(random.randrange(1,n-1),n-1); ND=[s,g]; tr=0
        while len(ND)<K and tr<400:
            tr+=1; c=(random.randrange(n),random.randrange(1,n-1))
            if all(max(abs(c[0]-q[0]),abs(c[1]-q[1]))>=3 for q in ND): ND.append(c)
        ns=set(ND); LN=[]; used={}          # 길 = [처음 자리, 칸들, 끝 자리]
        def add(tries):
            for _ in range(tries):
                u=random.choice(ND); d=random.randrange(4); c=(u[0]+D4[d][0],u[1]+D4[d][1])
                if u==g or not inn(c) or c in used or c in ns: continue
                p=[c]; end=None
                while len(p)<12:
                    q=[(d,.6),((d+1)%4,.2),((d+3)%4,.2)]; q=[(k,w) for k,w in q for x in[(p[-1][0]+D4[k][0],p[-1][1]+D4[k][1])] if inn(x) and x not in p and x!=u and x not in used]
                    if not q: break
                    d=random.choices([k for k,_ in q],[w for _,w in q])[0]; x=(p[-1][0]+D4[d][0],p[-1][1]+D4[d][1])
                    if x in ns: end=x; break
                    p.append(x)
                if end is None or len(p)<2 or end==s and random.random()<.5: continue
                if end!=g and u!=s and random.random()<.0: pass
                L=[u,p,end]; LN.append(L); [used.__setitem__(c,L) for c in p]
        add(400); bl=set(random.sample([c for c in ND if c not in(s,g)],3)) if sw else set()
        def solve():
            def nx(st):
                c,rv=st; q=[]
                for k,(a,b) in enumerate(D4):
                    x=(c[0]+a,c[1]+b)
                    if x in used: e=used[x][0 if rv else 2]; q.append((k,(e,rv^(e in bl))))
                return q
            end=lambda st:st[0]==g; w,P_,rev=bfs((s,0),nx,end); ok=set(); Q=[st for st in P_ if end(st)]
            while Q:
                st=Q.pop()
                if st not in ok: ok.add(st); Q+=rev.get(st,[])
            return w,P_,len(P_)-len(ok),nx
        def val(z): w,P_,dead,nx=z; return -99+len(P_)*.1 if not w else len(w)+len(P_)*(.12 if not sw else .06)-dead*.8+len(used)/n/n*5
        cur=solve(); cv=val(cur)
        for it in range(260):
            keep=[[L[0],L[1][:],L[2]] for L in LN]; kb=set(bl); w=cur[0]; m=random.random()
            if m<.5: L=random.choice(LN); (L[2]!=g) and (L.__setitem__(slice(None),[L[2],L[1][::-1],L[0]]))
            elif m<.85:
                for L in random.sample(LN,random.choice((1,1,2))): LN.remove(L); [used.pop(c) for c in L[1]]
                add(60)
            elif sw: bl.discard(random.choice(sorted(bl))); bl.add(random.choice([c for c in ND if c not in bl and c not in(s,g)]))
            new=solve(); v=val(new)
            if v>=cv-(.7 if it<120 else 0): cur,cv=new,v
            else: LN[:]=keep; used.clear(); [used.__setitem__(c,L) for L in LN for c in L[1]]; bl.clear(); bl.update(kb)
        add(200); w,P_,dead,nx=cur=solve()
        if not w or dead or len(w)<mn: continue
        st=(s,0); far=back=tg=0
        for k in w: x=(st[0][0]+D4[k][0],st[0][1]+D4[k][1]); L=used[x]; j=L[1].index(x); far+=(j+1 if st[1] else len(L[1])-j); e=L[0 if st[1] else 2]; back+=e[1]<st[0][1]; tg+=e in bl; st=(e,st[1]^(e in bl))
        if sw and tg<2: continue
        cov=len(used)/n/n; sc=len(w)*2+back*1.5+cov*25+len(P_)*.1
        if cov<.5 or best and sc<=best[0]: continue
        G=[[1]*n for _ in range(n)]; V=[[0]*n for _ in range(n)]
        for c in ND: G[c[0]][c[1]]=3 if c in bl else 2
        for u,p,e in LN:
            z=[u]+p+[e]
            for j in range(1,len(z)-1): a,b,c=z[j-1],z[j],z[j+1]; G[b[0]][b[1]]=4+D4.index((c[0]-b[0],c[1]-b[1])); V[b[0]][b[1]]=4+D4.index((a[0]-b[0],a[1]-b[1]))
        best=(sc,{'n':n,'들':s[0],'날':g[0],'판':G,'거꾸로':V if sw else None,'답':w,'탄':len(w),'칸':far,'뒤로':back,'돌림':tg,'메움':round(cov,2),'상태':len(P_)})
    return best
def g30():          # 대포 섬: 세 줄 × R(간격 8~11칸), 섬이 드문드문해 멀리 남
    o=[]; CX=[-11,-1,10]
    for R,mn,far,tl in((3,5,2,12),(5,7,3,20)):
        best=None; t1=time.time()
        while time.time()-t1<tl or not best:
            I={(i,r) for i in range(3) for r in range(R) if random.random()<(.6 if R==3 else .45)}; d={c:random.randrange(4) for c in I}; red={c for c in I if random.random()<.6}; sw={c for c in I if random.random()<.45}; s=random.randrange(3)
            if not any(c[0]==s for c in I): continue
            def fire(c,k):
                i,r=c
                while 1:
                    i+=D4[k][0]; r+=D4[k][1]
                    if (i,r) in I: return (i,r)
                    if r==R: return '끝'
                    if not(0<=i<3 and 0<=r<R): return None
            def nx(st):
                c,t=st; q=[]; x=fire(c,(d[c]+(t if c in red else 0))%4)
                if x: q.append(('쏨',(x,t)))
                if c in sw: q.append(('돌림',(c,(t+1)%4)))
                return q
            end=lambda st:st[0]=='끝'; s0=next((s,r) for r in range(R) if (s,r) in I); w,P,rev=bfs((s0,0),nx,end)
            if not w: continue
            sh=w.count('쏨'); tn=len(w)-sh; ds=[8*(s0[1]+1)]; st=(s0,0)
            for m in w:
                t=dict(nx(st))[m]
                if m=='쏨': ds.append(8*(R-st[0][1]) if t[0]=='끝' else abs(CX[t[0][0]]-CX[st[0][0]])+8*abs(t[0][1]-st[0][1]))
                st=t
            if sum(x>=16 for x in ds)<far or sum(ds)/len(ds)<(13 if R==3 else 15) or max(ds)<(21 if R==3 else 24): continue
            sc=sh+tn*.5+sum(ds)*.06+sum(x>=20 for x in ds)*1.5
            if len(w)<=(12 if R==3 else 17) and sh>=mn and tn>=(1 if R==3 else 2) and (not best or sc>best[0]): best=(sc,{'R':R,'쪽':[[*c,d[c],int(c in red),int(c in sw)] for c in sorted(I)],'들':s,'답':w,'거리':ds})
        o.append(best[1])
    return o
def g31():          # 구르는 주사위: 마주 보는 면끼리 같은 색(0 빨강 1 파랑 2 노랑). 방향 = (x축 색, y축 색, z축 색)
    roll=lambda u,q:(u[0],u[2],u[1]) if q%2==0 else (u[1],u[0],u[2]); o=[]
    for W,H,nd,wl,cf,mn,mx,tl in((5,5,1,4,0,7,14,5),(6,6,1,6,9,12,24,10),(7,6,2,6,7,14,30,22)):
        best=None; t1=time.time()
        while time.time()-t1<tl or not best:
            C=[(i,r) for i in range(W) for r in range(H)]; random.shuffle(C); wa=set(C[:wl]); fl={c:random.randrange(3) for c in C[wl:wl+cf]}; rest=C[wl+cf:]; dc=rest[:nd]; gl=rest[nd:2*nd]; gc=random.sample(range(3),nd); u0=[tuple(random.sample(range(3),3)) for _ in range(nd)]
            if any(g[1]<H-3 for g in gl) or any(c[1]>2 for c in dc): continue
            def reach(b,p):
                S={p}; Q=[p]
                while Q:
                    i,r=Q.pop()
                    for x,z in D4:
                        t=(i+x,r+z)
                        if -1<=t[0]<=W and -1<=t[1]<=H and t not in wa and t not in b and t not in S: S.add(t); Q.append(t)
                return S
            def nx(st):
                bs,p=st; b={c for c,_ in bs}; S=reach(b,p); q=[]
                for j,(c,u) in enumerate(bs):
                    for d,(x,z) in enumerate(D4):
                        t=(c[0]+x,c[1]+z)
                        if (c[0]-x,c[1]-z) not in S or not(0<=t[0]<W and 0<=t[1]<H) or t in wa or t in b: continue
                        v=roll(u,d)
                        if t in fl and fl[t]!=v[1]: continue
                        B=bs[:j]+((t,v),)+bs[j+1:]; q.append(((j,d),(B,min(reach({k for k,_ in B},c)))))
                return q
            end=lambda st:all(any(c==g and u[1]==k for c,u in st[0]) for g,k in zip(gl,gc)); s0=(tuple(zip(dc,u0)),(-1,-1)); w,P,_=bfs(s0,nx,end,14000 if nd==1 else 26000)
            if not w or not mn<=len(w)<=mx: continue
            ps=sum(abs(c[0]-g[0])+abs(c[1]-g[1]) for c,g in zip(dc,gl)); sc=len(w)-ps*.4+len({m[0] for m in w})*2
            if not best or sc>best[0]: best=(sc,{'W':W,'H':H,'벽':sorted(wa),'색칸':[[*c,k] for c,k in sorted(fl.items())],'주사위':[[*c,*u] for c,u in zip(dc,u0)],'자리':[[*g,k] for g,k in zip(gl,gc)],'답':w,'상태':len(P)})
        o.append(best[1])
    return o
def g34():          # 광차 갈림길: 큰 칸(간격 3) 위 선로. 갈림길은 줄기에서 들어올 때 고른 가지로 가고 저절로 넘어감. 가지에서 들어오면 줄기로
    o=[]
    from collections import Counter
    for W,H,m,gm,mn,tl in((6,4,3,2,24,6),(6,5,4,3,36,14),(6,5,5,4,45,22)):
        best=None; t1=time.time(); cnt=Counter()
        while time.time()-t1<tl or not best:
            if time.time()-t1>45: print(m,cnt,flush=True); break
            N=[(i,r) for i in range(W) for r in range(H)]; s=(random.randrange(1,W-1),0); g=(random.randrange(W),H-1); adj={c:set() for c in N}
            # 출발→끝 길 하나를 놓고, 돌아가는 옆길(갈림길 둘)과 막다른 길(갈림길 하나)을 덧붙임
            def walk(c,ends,mnl):
                p=[c]
                while 1:
                    q=[x for x in((p[-1][0]+a_,p[-1][1]+b_) for a_,b_ in D4) if x in adj and x not in p and (not adj[x] or (x in ends and len(p)>=mnl)) and x not in(s,) and x not in adj[p[-1]] and (x!=g or g in ends)]
                    if not q: return p
                    p.append(random.choice(q))
                    if p[-1] in ends: return p
            def lay(p): [(adj[x].add(y),adj[y].add(x)) for x,y in zip(p,p[1:])]
            p=walk(s,{g},5)
            if p[-1]!=g: cnt['차수']+=1; continue
            lay(p); dn=[]; bad=0
            for kind in [1]*(m//2)+[0]*(m%2):
                two=[c for c in N if len(adj[c])==2]; u=random.choice(two); p=walk(u,set(two)-{u} if kind else set(),1)
                if kind and (p[-1] not in two or p[-1]==u): bad=1; break
                if not kind:
                    if len(p)<2: bad=1; break
                    p=p[:random.randint(2,max(2,len(p)))]; dn.append(p[-1])
                lay(p)
            J={c for c in N if len(adj[c])==3}; S={c for c in N if adj[c]}
            if bad or len(J)!=m or any(len(adj[c])>3 for c in N) or not all(len(adj[c])==1 for c in[s,g]+dn): cnt['끊김']+=1; continue
            D={c:d for c,d in((c,[D4.index((t[0]-c[0],t[1]-c[1])) for t in adj[c]]) for c in S)}; jn=sorted(J,key=lambda c:(c[1],-c[0])); stem={c:random.choice(D[c]) for c in jn}; br={c:sorted(d for d in D[c] if d!=stem[c]) for c in jn}
            def run(bits):          # (끝, 지나간 큰 칸들의 이음, 길이)
                b={c:bits>>j&1 for j,c in enumerate(jn)}; c=s; d=D[s][0]; E=[]; 
                for _ in range(90):
                    t=(c[0]+D4[d][0],c[1]+D4[d][1]); E.append((c,d)); c=t; back=(d+2)%4
                    if c==s or c==g or c in dn: return c,E
                    if c in J:
                        if back==stem[c]: d=br[c][b[c]]; b[c]^=1
                        else: d=stem[c]
                    else: d=next(x for x in D[c] if x!=back)
                return None,E
            R=[run(v) for v in range(1<<m)]
            if any(r[0] is None for r in R): cnt['맴돎']+=1; continue
            win=[v for v in range(1<<m) if R[v][0]==g and mn<=3*len(R[v][1])<=170]
            if not win or max(len(r[1]) for r in R)>62: cnt['짧거나 김']+=1; continue
            ed=lambda c,d:min((c,d),((c[0]+D4[d][0],c[1]+D4[d][1]),(d+2)%4)); hit=None
            for v in random.sample(win,len(win)):
                es=sorted({ed(*q) for q in R[v][1]})
                for _ in range(40):
                    if len(es)<gm: break
                    ge=random.sample(es,gm); so=[u for u in range(1<<m) if R[u][0]==g and set(ge)<={ed(*q) for q in R[u][1]}]
                    if len(so)==1 and v not in(0,): hit=(v,ge); break
                if hit: break
            if not hit: cnt['답 여럿']+=1; continue
            v,ge=hit; rep=len(R[v][1])-len({ed(*q) for q in R[v][1]}); sc=len(R[v][1])*.5+rep*1.2+bin(v).count('1')
            if not best or sc>best[0]: best=(sc,{'W':W,'H':H,'들':s,'날':g,'이음':[[*c,d] for c in sorted(S) for d in D[c] if d<2],'갈림':[[*c,stem[c],*br[c]] for c in jn],'보석':[[*c,d] for c,d in ge],'답':[j for j in range(m) if v>>j&1],'길이':3*len(R[v][1]),'되풀이':rep,'막다름':dn})
        q=best[1]; v=[int(j in q['답']) for j in range(m)]; fl=sorted(random.sample(range(m),{3:2,4:3,5:3}[m])); q.update({'정답값':v,'처음':[v[j]^(j in fl) for j in range(m)],'답':fl}); o.append(q)          # 처음 값은 답과 두세 곳 다르게
    return o
def g35():          # 보이지 않는 벽: 칸 n×n, 간격 sp(3 = 두 칸 폭, 2 = 한 칸 폭). 바닥 표시 없음
    o=[]
    for n,sp,mn,mx in((5,3,9,13),(5,3,14,19),(8,2,24,34)):
        while 1:
            s=(random.randrange(n),0); S={s}; op=set(); st=[s]
            while st:
                c=st[-1]; q=[(c[0]+a,c[1]+b) for a,b in D4 if 0<=c[0]+a<n and 0<=c[1]+b<n and (c[0]+a,c[1]+b) not in S]
                if not q: st.pop(); continue
                t=random.choice(q); S.add(t); op.add(tuple(sorted((c,t)))); st.append(t)
            g=(random.randrange(n),n-1); w,_,_=bfs(s,lambda c:[((c[0]+a,c[1]+b),(c[0]+a,c[1]+b)) for a,b in D4 if tuple(sorted((c,(c[0]+a,c[1]+b)))) in op],lambda c:c==g)
            if w and mn<=len(w)<=mx: break
        o.append({'n':n,'간격':sp,'들':s[0],'날':g[0],'뚫림':sorted(op),'답':[s]+w})
    return o
if __name__=='__main__':
    k=int(sys.argv[1]); random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 7); r=globals()[f'g{k}'](); json.dump(r,open(OUT/f'{k}.json','w',encoding='utf8'),ensure_ascii=False); print(k,round(time.time()-T0),'초',[len(q['답']) for q in r],[{a:q[a] for a in('탄','칸','뒤로','돌림','메움','거리','상태','길이','되풀이') if a in q} for q in r],flush=True)
