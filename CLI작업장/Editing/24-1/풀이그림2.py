"""3~20호 답 그림: 위에서 본 모습. 입구가 아래, 왼쪽이 실제로 걸어 들어갈 때의 왼쪽(+x). → review/claude/24-1_푸는법/<번호>.png"""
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
rot=lambda m:((m<<1)|(m>>3))&15
L=[]
for n,d in enumerate(J(4),1):
    R=len(d['무리']); g=G(4,R,f'{n}번 방 (숫자=디디는 차례)'); [g.box(i,r,['#e8b9a0','#b9d3ea','#c6e3b5','#e6d28c'][d['무리'][r][i]]) for r in range(R) for i in range(4)]; p=[]; [p.append(tuple(q[:2])) for q in d['길'] if not p or p[-1]!=tuple(q[:2])]; seen={}
    for a,b in zip(p,p[1:]): g.ln(a,b)
    for q,c in enumerate(p,1): seen.setdefault(c,[]).append(q)
    [g.t(*c,'·'.join(map(str,v)),n=18) for c,v in seen.items()]; L.append(g)
join(4,L); L=[]
for n,d in enumerate(J(5),1):
    g=G(d['W'],d['H'],f'{n}번 방 (노랑=누를 거울)'); [g.box(i,r,'#fff') for i in range(d['W']) for r in range(d['H'])]; [g.box(*c,'#444') for c in d['벽']]; [(g.box(*c,'#b58be0'),g.t(*c,'보석',n=15)) for c in d['보석']]; A=d['답'][0]
    c=[d['W']//2,-.5]; v=0; M={tuple(q):o for q,o in zip(d['거울'],A)}; p=tuple(c); i,r=d['W']//2,-1
    for q,o,z in zip(d['거울'],A,d['처음']):
        g.box(*q,'#ffd84a' if o!=z else '#dfe9ec'); x,y=g.c(*q); s=1 if o==0 else -1; g.d.line((x+s*18,y+18,x-s*18,y-18) if 0 else (x-s*18,y-18,x+s*18,y+18),fill='#1565a0',width=6)
    while True:
        i+=D4[v][0]; r+=D4[v][1]
        if not(0<=i<d['W'] and 0<=r<d['H']) or [i,r] in d['벽']: break
        g.ln(p,(i,r),'#e0a400',4,False); p=(i,r)
        if (i,r) in M: v=([1,0,3,2] if M[(i,r)]==0 else [3,2,1,0])[v]
    L.append(g)
join(5,L); L=[]
for n,d in enumerate(J(6),1):
    g=G(20,11,f'{n}번 방 (숫자=밟는 차례)'); CO=['#f08a24','#6cc52c','#45b6e6','#c04cc0','#eeeeee']
    P=[(x+10,z) for x,z in d['발판']]; [g.box(*c,CO[i],.9) for i,c in enumerate(P)]; q=[P[i] for i in d['차례']]; [g.ln(a,b) for a,b in zip(q,q[1:]+[(9.5,10.4)])]; [g.t(*c,k,n=26) for k,c in enumerate(q,1)]; g.I=g.I.resize((g.I.width*5//9,g.I.height*5//9)); L.append(g)
join(6,L); L=[]
for n,d in enumerate(J(8),1):
    g=G(4,4,f'{n}번 방 (파랑=바람)'); [g.box(i,r,'#5bb5e8' if d['길'][r]==i else '#fff') for i in range(4) for r in range(4)]; [g.t(i,r,r+1) for r,i in enumerate(d['길'])]; L.append(g)
join(8,L); L=[]
for n,d in enumerate(J(9),1):
    N=d['n']; g=G(N,N,f'{n}번 방 (숫자=누를 횟수)')
    for i in range(N):
        for r in range(N):
            v,c,a=d['처음'][i][r],0,d['답'][i][r]
            while v!=a: v=rot(v); c+=1
            g.box(i,r,'#ffe9a8' if [i,r]==d['샘'] else '#fff')
            for b in range(4):
                if a>>b&1: g.ln((i,r),(i+D4[b][0]*.46,r+D4[b][1]*.46),'#d98a3a',8,False)
            x,y=g.c(i,r); g.d.ellipse((x-13,y-13,x+13,y+13),fill='#fff' if c==0 else '#ffd84a',outline='#a55'); g.t(i,r,c,n=17)
    L.append(g)
join(9,L); L=[]
for n,d in enumerate(J(11),1):
    N=d['n']; B={tuple(q) for q in d['벽']}; g=G(N,N,f'{n}번 방 ({len(d["답"])+1}번 미끄러짐)'); [g.box(i,r,'#8a8f98' if (i,r) in B else '#d8f3fb') for i in range(N) for r in range(N)]; c=(d['들'],-.6)
    for k,v in enumerate([0]+d['답'],1):
        i,r=(d['들'],-1) if k==1 else c
        while True:
            a,b=i+D4[v][0],r+D4[v][1]
            if (a,b)==(d['날'],N): i,r=a,b-.4; break
            if not(0<=a<N and 0<=b<N) or (a,b) in B: break
            i,r=a,b
        h=((k%3)-1)*.13; g.ln((c[0]+h*(v%2==0),c[1]+h*(v%2)),(i+h*(v%2==0),r+h*(v%2)),['#d33','#26a','#2a2'][k%3],3); m=((c[0]+i)/2,(c[1]+r)/2); g.t(m[0]+(.28 if v%2==0 else 0),m[1]+(.28 if v%2 else 0),k,n=15); c=(i,r)
    L.append(g)
join(11,L); L=[]
for n,d in enumerate(J(12),1):
    N=d['n']; g=G(N,N,f'{n}번 방 (화살=미는 방향과 차례)'); [g.box(i,r,'#777' if [i,r] in d['벽'] else '#f3b070' if [i,r] in d['목표'] else '#fff') for i in range(N) for r in range(N)]; [g.box(*c,'#9fd0ff',.36) for c in d['덩이']]; B={tuple(q) for q in d['덩이']}; W_={tuple(q) for q in d['벽']}
    for k,(c,v) in enumerate(d['답'],1):
        c=tuple(c); e=c; B.discard(c)
        while 0<=e[0]+D4[v][0]<N and 0<=e[1]+D4[v][1]<N and (e[0]+D4[v][0],e[1]+D4[v][1]) not in B|W_: e=(e[0]+D4[v][0],e[1]+D4[v][1])
        B.add(e); o=(k%3-1)*.12; g.ln((c[0]+o,c[1]+o),(e[0]+o,e[1]+o),['#d33','#26a','#2a2'][k%3],4); g.t(c[0]+D4[v][0]*.4+o,c[1]+D4[v][1]*.4+o+.12,k,n=18)
    L.append(g)
join(12,L); L=[]
for n,d in enumerate(J(14),1):
    CO=['#e07a5f','#6d8fc9','#e6c14c','#9ccc65','#a678c0','#f3ebe2']; g=G(d['W'],d['H'],f'{n}번 방 (숫자=그 색을 누를 횟수)')
    for i in range(d['W']):
        for r in range(d['H']):
            q=d['무리'][i][r]; v=d['처음'][i][r]
            for _ in range(d['답'][q]): v=rot(v)
            g.box(i,r,CO[q]); [g.ln((i,r),(i+D4[b][0]*.46,r+D4[b][1]*.46),'#fff' if q!=5 else '#999',7,False) for b in range(4) if v>>b&1]; g.t(i,r,d['답'][q],n=17)
    L.append(g)
join(14,L)
d=J(15)[0]; A=d['답']; L=[]; i=0; part=[]; cur=[A[0][0]]; st=A[0][1]
for c,b in A[1:]:
    if b!=st: part.append((cur,st)); cur=[c]; st=b
    else: cur.append(c)
part.append((cur,st)); CO=['#d06ab0','#4aa8dd','#8bc34a']
for k,(p,b) in enumerate(part,1):
    g=G(6,6,f'{k}. '+('색 발판까지' if k<len(part) else '출구로')); [g.box(q,r,'#fff',.5,'#ddd') for q in range(6) for r in range(6)]; [g.box(u,v,CO[c],.2) for u,v,c in d['발판']]
    def wall(s,f,w):
        t,u,v=s; x,y=g.c(u,v); q=(x-S/2,y+S/2,x+S/2,y+S/2) if t=='H' else (x+S/2,y-S/2,x+S/2,y+S/2); g.d.line(q,fill=f,width=w)
    [wall(s,'#444',6) for s in d['벽']]
    for u,v,c,o in d['돌문']: [wall(s,CO[c],8) for s in ((('H',u-1,v),('H',u,v)) if (b>>c&1)^o else (('V',u,v-1),('V',u,v)))]
    [g.ln(a,z) for a,z in zip(p,p[1:])]; x,y=g.c(*p[0]); g.d.ellipse((x-7,y-7,x+7,y+7),fill='#d33'); g.I=g.I.resize((g.I.width*3//5,g.I.height*3//5)); L.append(g)
row=5; Wd=max(g.I.width for g in L); Hd=L[0].I.height; I=Image.new('RGB',(Wd*row,Hd*-(-len(L)//row)),'#f4f1ea'); [I.paste(g.I,(Wd*(q%row),Hd*(q//row))) for q,g in enumerate(L)]; I.save(O/'15.png'); L=[]
for n,d in enumerate(J(17),1):
    N=d['n']; g=G(N,N,f'{n}번 방 (빨강=누를 등)'); [g.box(i,r,'#8d6a50' if [i,r] in d['꺼짐'] else '#ffe08a') for i in range(N) for r in range(N)]; [(g.d.ellipse((g.c(*c)[0]-14,g.c(*c)[1]-14,g.c(*c)[0]+14,g.c(*c)[1]+14),fill='#d33')) for c in d['답']]; L.append(g)
join(17,L); L=[]
for n,d in enumerate(J(20),1):
    g=G(d['n'],d['m'],f'{n}번 방'); [g.box(*c,'#9ccc65' if c==d['들'] else '#ffd84a' if c==d['날'] else '#e6d3bd') for c in d['답']]; [g.ln(a,b) for a,b in zip(d['답'],d['답'][1:])]; [g.t(c[0]+.25,c[1]+.25,k,n=15) for k,c in enumerate(d['답'],1)]; L.append(g)
join(20,L); L=[]
for n,d in enumerate(J(10),1):
    g=G(22,15,f'{n}번 방 천장'); [g.box(i,r,'#223') for i in range(22) for r in range(15)]; [g.box(*c,'#fff',.4) for c in d['별']]; g.I=g.I.resize((g.I.width//2,g.I.height//2)); L.append(g)
join(10,L); print(sorted(p.name for p in O.iterdir()),len(part))
