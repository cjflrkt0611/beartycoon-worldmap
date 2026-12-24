"""21~35호 답 그림: 위에서 본 모습. 입구가 아래, 왼쪽이 실제로 걸어 들어갈 때의 왼쪽(+x). → review/claude/24-1_푸는법/<번호>.png"""
from PIL import Image,ImageDraw,ImageFont; import json,sys,math; from pathlib import Path; H=Path(__file__).resolve().parent; O=H.parents[2]/'review/claude/24-1_푸는법'; O.mkdir(exist_ok=True); J=lambda k: json.load(open(H/f'판/{k}.json',encoding='utf8')); F=lambda n: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n); D4=[(0,1),(1,0),(0,-1),(-1,0)]
S=56
class G:
    def __init__(s,W,Hh,t): s.W,s.H=W,Hh; s.I=Image.new('RGB',(max(W*S+40,330),Hh*S+110),'#f4f1ea'); s.d=ImageDraw.Draw(s.I); s.d.text((20,12),t,fill='#222',font=F(20)); s.d.text((20,Hh*S+72),'입구 쪽(아래)',fill='#777',font=F(15))
    def c(s,i,r): return 20+(s.W-1-i+.5)*S,50+(s.H-1-r+.5)*S          # +x 가 왼쪽
    def box(s,i,r,f,k=.46,o='#999'): x,y=s.c(i,r); s.d.rectangle((x-S*k,y-S*k,x+S*k,y+S*k),fill=f,outline=o)
    def t(s,i,r,t,f='#111',n=22): x,y=s.c(i,r); s.d.text((x,y),str(t),fill=f,font=F(n),anchor='mm')
    def ln(s,p,q,f='#d33',w=4,h=True):
        a,b=s.c(*p),s.c(*q); s.d.line((*a,*b),fill=f,width=w); L=math.dist(a,b)
        if h and L>5: ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; s.d.polygon([b,(b[0]-ux*12-uy*7,b[1]-uy*12+ux*7),(b[0]-ux*12+uy*7,b[1]-uy*12-ux*7)],fill=f)
def join(k,L):
    I=Image.new('RGB',(sum(g.I.width for g in L),max(g.I.height for g in L)),'#f4f1ea'); x=0
    for g in L: I.paste(g.I,(x,0)); x+=g.I.width
    I.save(O/f'{k}.png')

Ar=lambda g,c,v,col='#b04fb0',w=5: g.ln((c[0]-D4[v][0]*.3,c[1]-D4[v][1]*.3),(c[0]+D4[v][0]*.3,c[1]+D4[v][1]*.3),col,w)
def path(g,P,f=['#d33','#26a','#2a2'],num=True,n0=1,every=1):          # 차례대로 선과 숫자(겹치는 칸은 · 로)
    seen={}
    for k,(a,b) in enumerate(zip(P,P[1:])): o=((k%3)-1)*.09; g.ln((a[0]+o,a[1]+o),(b[0]+o,b[1]+o),f[k%len(f)],3)
    for k,c in enumerate(P): seen.setdefault(tuple(c),[]).append(k+n0)
    def runs(v):
        o=[[v[0],v[0]]]
        for x in v[1:]:
            if x==o[-1][1]+1: o[-1][1]=x
            else: o.append([x,x])
        return '·'.join(str(a) if a==b else f'{a}~{b}' for a,b in o)
    if num: [g.t(c[0]+.24,c[1]+.28,runs(v),n=13) for c,v in seen.items()]
def shr(L,k=.62):
    for g in L: g.I=g.I.resize((int(g.I.width*k),int(g.I.height*k)))
    return L
def cells(d,q): 
    P=[tuple(d['들'])]
    for v in q: P.append((P[-1][0]+D4[v][0],P[-1][1]+D4[v][1]) if v<4 else P[-1])
    return P
L=[]; D=J(21); d=D[0]; g=G(d['W'],d['H'],'1번 방 (빨강=건널 길)'); [g.ln(a,b,'#bbb',8,False) for a,b in d['이음']]; path(g,[tuple(c) for c in d['답']],['#d33'],False); L.append(g)
for n in(1,2): d=D[n]; g=G(6,d['H'],f'{n+1}번 방 (디딜 자리)'); [g.box(i,r,'#fff') for i in range(6) for r in range(d['H'])]; path(g,[tuple(c) for c in d['길']]); L.append(g)
join(21,shr(L,.75)); L=[]
WC=['하양','주황','자홍','하늘','연두','분홍','청록','보라','파랑','갈색','초록','검정','회색','연회']
for n,d in enumerate([J(23)[0],J(23)[2]],1):
    S=110; g=G(3,3,f'{n}번 방 (숫자=밟는 차례와 색)'); [g.box(b%3,b//3,'#ffe08a' if b==d['날'] else '#c8e6b0' if b==d['들'] else '#fff') for b in range(9)]; O4=[(-.2,-.27),(.2,-.27),(-.2,.27),(.2,.27)]
    for k,p in enumerate(d['답'],1):
        i=next(i for i,(u,v) in enumerate(d['짝']) if p==u or (not d['한쪽'] and p==v)); c=(p[0]%3+O4[p[1]][0],p[0]//3+O4[p[1]][1]); g.t(*c,f'{k} {WC[i]}','#c22',17)
    g.t(d['들']%3,d['들']//3,'시작',n=15); g.t(d['날']%3,d['날']//3,'금빛 판',n=15); L.append(g); S=56
join(23,L); L=[]
for n,d in enumerate(J(24),1):
    N=d['n']; g=G(N,N,f'{n}번 방 (숫자 차례로 걸음)'); p=(d['들'],0); rt=0; A=d['판']
    for i in range(N):
        for r in range(N): v=A[i][r]; g.box(i,r,{0:'#fff',1:'#667',2:'#ffd84a',3:'#5b7be0'}.get(v,'#f6d9f6')); v>=4 and Ar(g,(i,r),v-4,'#d9a0d9')
    for k,v in enumerate(d['답'],1):
        q=(p[0]+D4[v][0],p[1]+D4[v][1]); o=((k%3)-1)*.1; g.ln((p[0]+o,p[1]+o),(q[0]+o,q[1]+o),['#d33','#26a','#2a2'][k%3],4); g.t((p[0]+q[0])/2+.22,(p[1]+q[1])/2+.22,k,n=14); u=None; i,r=q
        while 0<=r<N and A[i][r]>=4 or u is not None and 0<=r<N and A[i][r]==0:
            if A[i][r]>=4: u=(A[i][r]-4+rt)%4
            a,b=i+D4[u][0],r+D4[u][1]
            if (a,b)==(d['날'],N): g.ln((i,r),(a,b-.4),'#e08a00',3); i,r=a,b; break
            if not(0<=a<N and 0<=b<N) or A[a][b]==1: break
            g.ln((i,r),(a,b),'#e08a00',3); i,r=a,b
        if r<N and A[i][r]==3 and (i,r)!=p: rt+=1
        p=(i,r)
    assert p==(d['날'],N),(n,p); L.append(g)
join(24,shr(L,.7)); L=[]; HC=['#4a5fb0','#7fc7d9','#f3f3f3']; HN=['낮','중','높']
for n,d in enumerate(J(25),1):
    R=d['R']; g=G(3,R+1,f'{n}번 방 (색=섬 높이)'); [(g.box(i,r,HC[d['높이'][i][r]]),g.t(i-.25,r-.3,HN[d['높이'][i][r]],n=14)) for i in range(3) for r in range(R)]; g.d.text((20,42),'처음 물: '+HN[d['처음']],fill='#333',font=F(15)); P=[(1,-.75)]
    for m in d['답']:
        if m[0]!='누름': t=m[-1]; P.append(tuple(t) if 0<=t[1]<R else (1,R-.4))
    path(g,P,n0=0); L.append(g)
join(25,L); L=[]
for n,d in enumerate(J(26),1):
    N=d['n']; g=G(N,N,f'{n}번 방 내 칸(왼쪽) — 숫자 차례'); [g.box(i,r,'#e3c98f' if [i,r] in d['벽'] else '#ffd84a' if [i,r]==d['날'] else '#dff1fb') for i in range(N) for r in range(N)]; path(g,cells(d,d['답'])); L.append(g)
join(26,shr(L,.8)); L=[]
for n,d in enumerate(J(30),1):
    R=d['R']; g=G(4,R+1,f'{n}번 방 (화살=처음 방향)'); C={(i,r):(q,red,sw) for i,r,q,red,sw in d['쪽']}; [(g.box(i,r,'#e29a86' if red else '#fff'),Ar(g,(i,r),q)) for (i,r),(q,red,sw) in C.items()]; [g.box(i-.33,r+.33,'#3a5bd0',.12) for (i,r),v in C.items() if v[2]]; cur=min((c for c in C if c[0]==d['들']),key=lambda c:c[1]); P=[(d['들'],-.7),cur]; rt=0; tx=[]
    for m in d['답']:
        if m=='돌림': rt+=1; tx.append(cur)
        else:
            q,red,sw=C[cur]; q=(q+rt*red)%4; u=cur
            while 1:
                u=(u[0]+D4[q][0],u[1]+D4[q][1])
                if u in C or not(0<=u[0]<4 and 0<=u[1]<R): break
            cur=u if u in C else (u[0],R-.4); P.append(cur)
    path(g,P,n0=0); [g.t(c[0]-.25,c[1]-.3-.0,f'푸른칸 {tx.count(c)}번',n=11) for c in set(tx)]; L.append(g)
join(30,L); L=[]
for n,d in enumerate(J(31),1):
    g=G(d['W'],d['H'],f'{n}번 방 (화살=미는 방향)'); W_={tuple(c) for c in d['벽']}; [g.box(i,r,'#777' if (i,r) in W_ else '#e8682a' if r in d['용암'] else '#fff') for i in range(d['W']) for r in range(d['H'])]; [g.box(*c,'#9bb58a',.38) for c in d['바위']]
    for k,(c,v) in enumerate(d['답'],1): o=((k%3)-1)*.12; a=(c[0]+o,c[1]+o); b=(a[0]+D4[v][0]*.8,a[1]+D4[v][1]*.8); g.ln(a,b,['#d33','#26a','#2a2'][k%3],4); g.t((a[0]+b[0])/2+.17,(a[1]+b[1])/2+.17,k,n=15)
    L.append(g)
join(31,shr(L,.8)); L=[]
for n,d in enumerate(J(32),1):
    g=G(d['W'],d['H'],f'{n}번 방 (0.6초에 숫자 하나씩)'); pl={tuple(c) for c in d['기둥']}; gd={(i,r) for i,r,k in d['파수꾼']}; [g.box(i,r,'#d9c69a' if (i,r) in pl else '#f29a2e' if (i,r) in gd else '#fff') for i in range(d['W']) for r in range(d['H'])]; path(g,cells(d,d['답'])); L.append(g)
join(32,shr(L,.8)); L=[]
for n,d in enumerate(J(35),1):
    N=d['n']; g=G(N,N,f'{n}번 방 실제 벽과 길'); op={frozenset((tuple(a),tuple(b))) for a,b in d['뚫림']}
    for i in range(N):
        for r in range(N):
            x,y=g.c(i,r)
            for v,q in((0,(x-S/2,y-S/2,x+S/2,y-S/2)),(1,(x-S/2,y-S/2,x-S/2,y+S/2)),(2,(x-S/2,y+S/2,x+S/2,y+S/2)),(3,(x+S/2,y-S/2,x+S/2,y+S/2))):
                b=(i+D4[v][0],r+D4[v][1])
                if frozenset(((i,r),b)) not in op and not((v==2 and r==0 and i==d['들']) or (v==0 and r==N-1 and i==d['날'])): g.d.line(q,fill='#444',width=5)
    P=[tuple(c) for c in d['답']]; path(g,[(P[0][0],-.6)]+P+[(P[-1][0],N-.4)],['#d33'],False); L.append(g)
join(35,L); print(sorted(p.name for p in O.iterdir()))
