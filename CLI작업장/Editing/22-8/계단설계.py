"""22-8 ② 사다리 → 계단 시안(정본은 읽기만). 건물마다 자리를 찾아 나선·벽 계단을 놓고, 층이 뛰지 않고 이어지는지 재고, 바뀔 칸 목록과 전후 배열을 남김.
python 계단설계.py [번호...] → QA/22-8/계단/<번호>.json · .npz"""
import sys, json, importlib.util; from pathlib import Path; from collections import deque, Counter; from concurrent.futures import ProcessPoolExecutor
WS=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(WS/'Source'),str(WS/'Editing/22-0')]
import numpy as np, b31_io as io, b94_lib as L, 건물대조 as G
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
sp=importlib.util.spec_from_file_location('W',WS/'Source/12-20_걷기.py'); W=importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
SPR=dict(st='spruce_stairs',fl='spruce_planks',rail='spruce_fence',post='dark_oak_log',floor='spruce_planks'); DOK=dict(st='dark_oak_stairs',fl='dark_oak_planks',rail='dark_oak_fence',post='dark_oak_log',floor='dark_oak_planks')
SAN=dict(st='smooth_sandstone_stairs',fl='smooth_sandstone',rail='acacia_fence',post='acacia_log',floor='acacia_planks'); COP=dict(st='waxed_cut_copper_stairs',fl='waxed_cut_copper',rail='iron_bars',post='polished_blackstone_bricks',floor='dark_oak_planks')
# 방식, 서는 높이들, 사다리(x,z,y0,y1), 재료, 씨앗(방 안 칸), 찾는 범위 반지름
SPEC={4:('나선',[130,134,138,144],[(3242,3220,130,143),(3241,3217,125,138)],SPR,(3238,3220)),5:('나선',[99,103,107,111,115,119],[(3076,3627,94,117)],SPR,(3072,3627)),
 8:('나선',[111,116,120,124,128],[(3160,3026,111,126)],SPR,(3160,3028)),9:('나선',[97,101,105,109,113],[(3017,3303,97,111)],SPR,(3017,3299)),
 109:('곧은',[92,97,101,105],[(3053,3302,92,104)],SPR,(3050,3299)),23:('벽돌이',[16,44],[(3290,5129,16,43)],COP,(3286,5129)),
 49:('곧은',[-10,-6,-1],[(5191,3176,-10,-2)],SAN,(5190,3178)),54:('곧은',[-10,-5,-1],[(5190,3119,-10,-2)],SAN,(5188,3117)),55:('곧은',[-10,-5,0],[(5165,3127,-10,-1)],SAN,(5163,3125)),
 133:('곧은',[14,20],[(3186,4365,15,19)],DOK,(3183,4366)),136:('곧은',[0,5],[(3204,4552,0,9)],DOK,(3200,4552)),142:('곧은',[-6,-2,2,6],[(2909,4509,-6,8)],DOK,(2911,4506)),
 10:('나선',[98,102,106,110,114,118],[(3305,3140,93,116)],SPR,(3305,3144)),141:('벽돌이',[-9,19],[(2977,4534,-9,18)],COP,(2977,4530)),143:('곧은',[-5,-1,3,7],[(2919,4489,-5,9)],DOK,(2921,4486))}
D={'north':(-1,0),'south':(1,0),'east':(0,1),'west':(0,-1)}; NM={v:k for k,v in D.items()}
def sid(n,**p):
    if n.endswith('_stairs'): p={'half':'bottom','shape':'straight','waterlogged':'false',**p}
    if n.endswith('_log'): p={'axis':'y',**p}
    if n.endswith('fence') or n=='iron_bars': p={**{k:'false' for k in('east','north','south','west','waterlogged')},**p}
    i=io.REG.get(n,**p); return i
def run(no):
    mode,FL,LAD,M,seed=SPEC[no]; e=G.log_entries()[no%100 if no==109 else no]['box']; bx=[e['x1']-3,e['x2']+4,e['z1']-3,e['z2']+4,e['y1'],e['y2']+3]; V=C.load_box(L.AR,*bx); X0,Z0,Y0=bx[0],bx[2],bx[4]
    nm=lambda i:io.REG.names[i]; I=lambda x,y,z:(y-Y0,z-Z0,x-X0)
    furn=lambda n:any(s in n for s in('barrel','table','lantern','carpet','pot','cauldron','loom','lectern','stonecutter','anvil','composter','furnace','smoker','candle','fence','bookshelf','brewing','banner','cobweb','trapdoor','stairs','slab','chain','rod','head','skull','grindstone','hay','wool'))
    keep=lambda n:any(s in n for s in('chest','_bed','door')) and 'trap' not in n
    air=lambda n:n.endswith('air') or n=='ladder'
    N0=V.copy()
    for x,z,a,b in LAD:
        for y in range(a,b+1): N0[I(x,y,z)]=io.AIR
        for f in FL[1:]:                                             # 사다리 구멍 메움(그 층 바닥 재료)
            if a<=f-1<=b+1 and nm(V[I(x,f-1,z)]) in('ladder','air'):
                nb=[V[I(x+q,f-1,z+p)] for p,q in D.values()]; nb=[i for i in nb if nm(i).endswith('planks') or nm(i) in('smooth_sandstone','polished_deepslate')]; N0[I(x,f-1,z)]=nb[0] if nb else sid(M['floor'])
    if no==4:                                                        # 1층으로 내려가던 구멍 (130층 바닥)
        for y in(129,): N0[I(3241,y,3217)]=sid('spruce_planks'); N0[I(3241,y,3216)]=N0[I(3241,y,3216)]
    if no==10: N0[I(3305,97,3140)]=sid('spruce_planks')
    if no==5: N0[I(3076,98,3627)]=sid('spruce_planks')
    if no==133:                                                      # 지붕 점검구 사다리만 남기고 구멍까지 이어 줌
        for y in(24,25): N0[I(3186,y,4365)]=io.REG.get('ladder',facing='west',waterlogged='false')
    if no in(23,141):                                                       # 시계 방 바닥
        for x in range(seed[0]-4,seed[0]+5):
            for z in range(seed[1]-4,seed[1]+5): N0[I(x,FL[1]-1,z)]=sid(M['floor'])
    def tab(A):
        T=W.tables(list(io.REG.keys)); K=io.REG.keys; pas=T['nocol'][A]|np.array([n.endswith('_door') or n.endswith('fence_gate') for n in io.REG.names])[A]; sup=T['support'][A]&~pas; fac=np.array([k.split('facing=')[1].split(',')[0].rstrip(']') if '_stairs' in k and 'half=bottom' in k else '' for k in K])[A]
        low=T['slab'][A]; return pas,sup,fac,low
    def reach(A,s):                                                   # 뛰지 않고 걷기: 오를 때는 그 방향을 보는 계단·반블록만
        pas,sup,fac,low=tab(A); H,Zn,Xn=A.shape; st=np.zeros(A.shape,bool); st[1:-1]=pas[1:-1]&pas[2:]&sup[:-2]; Q=deque([s]); S={s}
        if not st[s]: return S,st
        while Q:
            y,z,x=Q.popleft()
            for k,(dz,dx) in D.items():
                a,b=z+dz,x+dx
                if not(0<=a<Zn and 0<=b<Xn): continue
                for dy in(0,1,-1):
                    c=(y+dy,a,b)
                    if not(1<=c[0]<H-1) or c in S or not st[c]: continue
                    up,lo,d=(c,(y,z,x),(dz,dx)) if dy==1 else ((y,z,x),c,(-dz,-dx))
                    if dy and not(fac[up[0]-1,up[1],up[2]]==NM[d] or low[up[0]-1,up[1],up[2]]): continue
                    if dy and not pas[lo[0]+2,lo[1],lo[2]]: continue
                    if dy==0 and low[y-1,z,x] and 0: continue
                    S.add(c); Q.append(c)
        return S,st
    def first(A,y,sd,reach,rr=7):
        bst=(0,I(sd[0],y,sd[1])); seen=set()
        for r in range(0,rr):
            for x in range(sd[0]-r,sd[0]+r+1):
                for z in range(sd[1]-r,sd[1]+r+1):
                    if max(abs(x-sd[0]),abs(z-sd[1]))!=r: continue
                    c=I(x,y,z)
                    if c in seen or not(0<c[1]<A.shape[1] and 0<c[2]<A.shape[2]): continue
                    S,_=reach(A,c)
                    if len(S)>1: seen|=S; bst=max(bst,(len(S),c))
        return bst[1]
    def put(path,newel,rails=True):
        A=N0.copy(); cut=Counter(); bad=0; cells={(x,z) for x,y,z,*_ in path}; own={(x,y,z) for x,y,z,*_ in path}
        def clear(x,y,z,hard):
            nonlocal bad
            i=N0[I(x,y,z)]; n=nm(i)
            if (x,y,z) in own or air(n): return
            fl=any(y in(f-1,) for f in FL[1:]) or no==4 and y==141
            if keep(n): bad+=1000
            elif furn(n) and not fl: bad+=4; cut['가구 '+n]+=1
            elif fl and not n.endswith('_log'): cut['바닥']+=1
            else: bad+=1000
            A[I(x,y,z)]=io.AIR
        for x,y,z,k,f in path:
            i=nm(N0[I(x,y,z)]); 
            if not air(i): clear2=clear(x,y,z,1); own.discard((x,y,z)); clear(x,y,z,1); own.add((x,y,z))
            for q in(1,2,3): clear(x,y+q,z,0)
        for x,y,z,k,f in path: A[I(x,y,z)]=sid(M['st'],facing=f) if k=='계단' else sid(M['fl'])
        if newel:
            for y in range(FL[0],FL[-1]+1):
                n=nm(N0[I(newel[0],y,newel[1])]); 
                if not air(n) and not (y+1 in FL or no==4 and y==141): bad+=1000 if keep(n) or not furn(n) else 4
                A[I(newel[0],y,newel[1])]=sid(M['post'])
        return A,cut,bad,cells
    cand=[]
    if mode=='나선':
        ring=[(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]            # x,z 시계 방향, 짝수=모서리
        for cx in range(seed[0]-4,seed[0]+5):
            for cz in range(seed[1]-4,seed[1]+5):
                for c0 in(0,2,4,6):
                    for w in(1,-1):
                        p=[]; i=c0; ok=True
                        for a,b in zip(FL,FL[1:]):
                            for k in range(b-a):
                                i=(i+w)%8; q=ring[i]; pr=ring[(i-w)%8]; p.append((cx+q[0],a+k,cz+q[1],'계단',NM[(q[1]-pr[1],q[0]-pr[0])])); i=(i+w)%8; q=ring[i]
                                if k<b-a-1: p.append((cx+q[0],a+k,cz+q[1],'참',''))
                        cand.append((p,(cx,cz),(cx+ring[c0][0],cz+ring[c0][1])))
    elif mode=='곧은':
        def flights(a,b):
            for x in range(seed[0]-13,seed[0]+14):
                for z in range(seed[1]-13,seed[1]+14):
                    for f,(dz,dx) in D.items(): yield [(x+dx*k,a+k,z+dz*k,'계단',f) for k in range(b-a)],(x-dx,z-dz),(x+dx*(b-a),z+dz*(b-a))
    else:
        # 문 쪽 변을 맨 나중(가장 높게) 지남: 23은 문이 북, 141은 동(시계 방향 90도)
        rt=(lambda u,w:(u,w)) if no==23 else (lambda u,w:(-w,u)); p=[]; y=FL[0]; u,w=4,-4
        for a,(du,dw) in enumerate(((0,1),(-1,0),(0,-1),(1,0))):
            gx,gz=rt(du,dw)
            for k in range(1,9):
                u+=du; w+=dw; X,Z=rt(u,w)
                if k<8: p.append((seed[0]+X,y,seed[1]+Z,'계단',NM[(gz,gx)])); y+=1
                elif a<3: p.append((seed[0]+X,y-1,seed[1]+Z,'참',''))
        X,Z=rt(4,-4); cand=[(p,None,(seed[0]+X,seed[1]+Z))]
    door=lambda A,x,y,z:nm(A[I(x,y,z)]).endswith('_door'); solid=lambda A,x,y,z:not door(A,x,y,z) and not air(nm(A[I(x,y,z)])) and not furn(nm(A[I(x,y,z)]))
    seedc=I(seed[0],FL[0],seed[1])
    def total(A): return sum(1 for f in FL)
    def rail(A,path,ends):                                              # 뚫린 자리 둘레 난간
        R=[]; cells={}; 
        for x,y,z,k,f in path: cells.setdefault((x,z),[]).append(y)
        for f in FL[1:]:
            open_=[(x,z) for (x,z),ys in cells.items() if any(f-4<=y<=f-1 for y in ys)]
            for x,z in open_:
                for dz,dx in D.values():
                    q=(x+dx,z+dz)
                    if q in cells and any(f-4<=y<=f for y in cells[q]) or q in ends.get(f,()) or q in ends.get('기둥',()): continue
                    if air(nm(A[I(q[0],f,q[1])])) and not air(nm(A[I(q[0],f-1,q[1])])) and air(nm(A[I(q[0],f+1,q[1])])): R.append((q[0],f,q[1]))
        return sorted(set(R))
    best=None; s0=None
    if mode in('나선','벽돌이'):
        sc=[]
        for p,nw,c0 in cand:
            try: A,cut,bad,cells=put(p,nw)
            except IndexError: continue
            if bad>=1000: continue
            if nw and any(solid(N0,c0[0],f,c0[1]) or not solid(N0,c0[0],f-1,c0[1]) for f in FL): continue
            wall=sum(solid(N0,nw[0]+a,FL[1]+1,nw[1]+b) for a in range(-2,3) for b in range(-2,3) if max(abs(a),abs(b))==2) if nw else 0
            sc.append((bad-wall,len(sc),p,nw,c0,A,cut))
        sc.sort(key=lambda t:t[:2]); tries=sc[:60]
        for b,_,p,nw,c0,A,cut in tries:
            ends={'기둥':[nw]} if nw else {}
            i=0
            for a,bb in zip(FL,FL[1:]):                                # 층마다 내리는 참
                i+=bb-a; last=[t for t in p if t[3]=='계단'][i-1]; dz,dx=D[last[4]]; ends[bb]=[(last[0]+dx,last[2]+dz)]
            for r in rail(A,p,ends): A[I(*r)]=sid(M['rail'])
            S,st=reach(A,first(A,FL[0],seed,reach))
            per=[sum(1 for c in S if c[0]==f-Y0 and abs(c[1]+Z0-seed[1])<9 and abs(c[2]+X0-seed[0])<9) for f in FL]
            k=(-min(min(per),12),b-sum(per)/10)
            if best is None or k<best[0]: best=(k,p,nw,A,cut,per)
    else:
        A=N0; P=[]; cut=Counter(); ends={}; used=set()
        base,_=None,None
        for a,b in zip(FL,FL[1:]):
            sc=[]
            for p,s,t in flights(a,b):
                try:
                    if not all(bx[0]<q<bx[1]-1 for q in(s[0],t[0])) or not all(bx[2]<q<bx[3]-1 for q in(s[1],t[1])): continue
                    if (s[0],s[1]) in used: continue
                    fr=lambda n:air(n) or furn(n) and not keep(n); ok=all(fr(nm(A[I(s[0],a+q,s[1])])) for q in(0,1,2)) and solid(A,s[0],a-1,s[1]) and all(fr(nm(A[I(t[0],b+q,t[1])])) for q in(0,1)) and solid(A,t[0],b-1,t[1]) and all(solid(A,x,a-1,z) or (x,z) in used for x,_,z,*_ in p)
                except IndexError: continue
                if not ok: continue
                bad=0; fl=0
                for x,y,z,*_ in p:
                    for q in range(4):
                        n=nm(A[I(x,y+q,z)])
                        if air(n): continue
                        if y+q==b-1 and not n.endswith('_log'): fl+=1
                        elif furn(n): bad+=6
                        else: bad+=1000
                if bad>=1000: continue
                dz,dx=D[p[0][4]]; side=[sum(solid(N0,x+dz*w,y+1,z+dx*w) and not air(nm(N0[I(x+dz*w,a+1,z+dx*w)])) and not air(nm(N0[I(x+dz*w,a+2,z+dx*w)])) for x,y,z,*_ in p) for w in(1,-1)]; nx=len(p)
                if max(side)<nx or any(door(N0,x+u,a+q,z+w) for x,_,z,*_ in p for u in range(-2,3) for w in range(-2,3) for q in(0,1)): continue
                same=8 if P and (p[0][0],p[0][2],p[0][4])==prev else 0
                dist=sum(abs(p[0][0]-l[0])+abs(p[0][2]-l[1]) for l in LAD)/8; win=sum('glass' in nm(N0[I(x+dz*w,y+q,z+dx*w)]) for x,y,z,*_ in p for q in(1,2) for w in(1,-1))
                sc.append((bad-same-max(side)/2+dist+win*.5,p,s,t))
            sc.sort(key=lambda t:t[0]); done=False
            for c,p,s,t in sc[:60]:
                B=A.copy()
                for (q0,q1),h in((s,a),(t,b)):
                    for q in(0,1): B[I(q0,h+q,q1)]=io.AIR
                for x,y,z,k,f in p:
                    for q in range(1,4):
                        n=nm(B[I(x,y+q,z)]); 
                        if not air(n): cut['바닥' if y+q==b-1 else '가구 '+n]+=0
                        B[I(x,y+q,z)]=io.AIR
                    B[I(x,y,z)]=sid(M['st'],facing=f)
                if no in(49,54,55,133):
                    for x,y,z,k,f in p[1:]:
                        for yy in range(a,y): 
                            if air(nm(B[I(x,yy,z)])): B[I(x,yy,z)]=sid(M['fl'])
                e2={b:[t]}
                for r in rail(B,p,{**e2}):
                    if r[1]==b: B[I(*r)]=sid(M['rail'])
                root=I(s[0],a,s[1]) if not P else root; S,_=reach(B,root); lo=sum(1 for q in S if q[0]==a-Y0); up=sum(1 for q in S if q[0]==b-Y0)
                lo0=max(sum(1 for q in reach(A,first(A,h,(c0[0],c0[1]),reach,2))[0] if q[0]==h-Y0) for h,c0 in ((a,s),)); up0=sum(1 for q in reach(A,first(A,b,t,reach,2))[0] if q[0]==b-Y0)
                if I(t[0],b,t[1]) in S and lo>=.93*lo0-6 and up>=.93*up0-6: A=B; P+=p; prev=(p[0][0],p[0][2],p[0][4]); used|={(x,z) for x,_,z,*_ in p}; done=True; break
            if not done: print(no,'자리 못 찾음',a,b,len(sc)); break
        S,_=reach(A,root) if P else (set(),0); per=[sum(1 for c in S if c[0]==f-Y0) for f in FL]; best=((0,0),P,None,A,cut,per)
    if best is None: print(no,'자리 없음'); return
    _,p,nw,A,cut,per=best
    # 떼어진 매단 등: 같은 높이에서 가장 가까운 천장 밑(계단·난간 위는 피함)에 다시 달기
    pc={(q[0],q[2]) for q in p}|({nw} if nw else set()); lost=[tuple(c) for c in np.argwhere(np.isin(N0,[i for i,k in enumerate(io.REG.keys) if '_lantern' in k or ':lantern[' in k])&(A!=N0))]; moved=[]
    for ly,lz,lx in lost:
        o=None
        for x in range(lx-5,lx+6):
            for z in range(lz-5,lz+6):
                w=(x+X0,z+Z0)
                if w in pc or not(0<=z<A.shape[1] and 0<=x<A.shape[2]) or not all(nm(A[ly-q,z,x])=='air' for q in(0,1,2)) or not solid(A,w[0],ly+1+Y0,w[1]) or not solid(A,w[0],ly-3+Y0,w[1]): continue
                g=(x-lx)**2+(z-lz)**2
                if any(solid(A,x+X0+(lx-x)*t//4,ly+Y0,z+Z0+(lz-z)*t//4) for t in(1,2,3)): continue
                if o is None or g<o[0]: o=(g,z,x)
        if o: A[ly,o[1],o[2]]=N0[ly,lz,lx]; moved.append((int(o[2]+X0),int(ly+Y0),int(o[1]+Z0)))
        else: moved.append('자리 없음')
    if no==8: A[I(3162,128,3030)]=N0[I(3160,128,3028)]; A[I(3160,128,3028)]=io.AIR   # 바닥이 뚫리는 자리의 등을 구석으로
    # 난간 이음
    rid={sid(M['rail'])}; rn=M['rail']
    for y,z,x in np.argwhere(A!=N0):
        if nm(A[y,z,x])!=rn: continue
        pr={}
        for k,(dz,dx) in D.items():
            n=nm(A[y,z+dz,x+dx]); pr[k]=str((n==rn or n.endswith('fence')) or (not air(n) and not furn(n) and 'glass' not in n and 'door' not in n)).lower()
        A[y,z,x]=sid(rn,**pr)
    ch=np.argwhere(A!=V); out=[dict(x=int(c[2]+X0),y=int(c[0]+Y0),z=int(c[1]+Z0),전=io.REG.keys[V[tuple(c)]],후=io.REG.keys[A[tuple(c)]]) for c in ch]
    O=WS/'QA/22-8/계단'; O.mkdir(parents=True,exist_ok=True); json.dump(out,open(O/f'{no}.json','w',encoding='utf8'),ensure_ascii=False)
    np.savez_compressed(O/f'{no}.npz',v=V,a=A,keys=np.array(io.REG.keys),o=np.array([X0,Y0,Z0]),p=np.array([q[:3] for q in p]))
    org=[]
    for f in FL: S,_=reach(V,first(V,f,seed,reach)); org.append(sum(1 for c in S if c[0]==f-Y0 and (mode=='곧은' or abs(c[1]+Z0-seed[1])<9 and abs(c[2]+X0-seed[0])<9)))
    gone=Counter(d['전'].split('[')[0][10:] for d in out if not air(d['전'].split('[')[0][10:]))
    return f"{no} {mode} 바뀔 칸 {len(out)} 층별 걸어 닿는 칸 {dict(zip(FL,per))} (원래 {org}) | 자리 {'기둥 '+str(nw) if nw else [q[:3]+(q[4],) for q in p if q[1] in FL]} | 없어지는 것 {dict(gone)} | 등 {len(lost)}→{moved}"
if __name__=='__main__':
    sel=[int(a) for a in sys.argv[1:]] or list(SPEC)
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(run,sel): print(r)
