"""37-9 정본에 넣는 NPC 전원을 마을별로 나눈 그림 한 장. python 마을모음.py <저장>"""
import sys; from 사람그림 import *; from multiprocessing import Pool
from 카드 import G,M
w,h,lab,head,cols=210,250,26,46,14
def one(a):
    k,beast=a
    if beast: from 새인물2 import 짐승; f,kw,sc=짐승[k]
    else: from 전원 import E; _,_,f,kw,sc=E[k]
    b=f(**kw); H=b.height()*.9375/16*sc; L=b.world(0,0,0,24,sc); X=max(abs(q['t'][0])+abs(q['R'][0])@(q['hi']-q['lo'])/2 for q in L) if 'hi' in L[0] else 0; e=max(0,H-2.05); z=max(7.4+e*2.6,X/.176+.9); return draw(None,None,L,(0,1.85+e*.5,z),(0,1.0+e*.5,0),25,(w,h),ss=2)
ORDER='새벽녘마을 모락모락마을 매마린마을 소곤잎새마을 그믐달마을 휘파람마을 삐거덕마을 뭉게굴뚝단지'.split()
if __name__=='__main__':
    V={}
    for g in G:
        for k in g['사람']: V.setdefault(g['마을'],[]).append((k,0))
    n=sum(map(len,V.values())); V['겨울잠설원']+=[('짐매머드',1),('아기매머드',1)]; L=[(u,V[u]) for u in ORDER]+sorted([(u,v) for u,v in V.items() if u not in ORDER],key=lambda q:-len(q[1])); assert {u for u,_ in L}==set(V)
    J=[c for _,v in L for c in v]
    with Pool(7) as p: R=dict(zip(J,p.map(one,J,chunksize=3)))
    F=lambda s:ImageFont.truetype('malgunbd.ttf',s); pos=[]; y=84; todo=L[:]
    while todo:
        u,v=todo.pop(0); r=-(-len(v)//cols)
        if len(v)>=cols: pos.append((u,v,0,y,cols)); x=len(v)%cols if 0 else cols; y+=head+r*(h+lab)+12; continue
        x=0; g=(u,v)
        while g: pos.append((*g,x,y,len(g[1]))); x+=len(g[1]); g=next((q for q in todo if len(q[1])<=cols-x),None); g and todo.remove(g)
        y+=head+h+lab+12
    I=Image.new('RGB',(cols*w,y),(250,249,244)); d=ImageDraw.Draw(I); d.text((14,14),f'우르시온 NPC {n}명 · 마을과 지역 {len(V)}곳',font=F(40),fill=(40,38,34))
    for u,v,x0,y0,c in pos:
        m=sum(1 for q in v if not q[1]); d.rectangle((x0*w+5,y0+2,(x0+min(c,len(v)))*w-7,y0+head-5),fill=(222,217,200)); t=f'{u}  {m}명'; s=28
        while d.textlength(t,font=F(s))>min(c,len(v))*w-24: s-=1
        d.text((x0*w+16,y0+head//2-2),t,font=F(s),fill=(40,38,34),anchor='lm')
        for q,(k,b) in enumerate(v):
            X,Y=(x0+q%c)*w,y0+head+q//c*(h+lab); I.paste(R[k,b],(X,Y)); nm={'짐매머드':'짐매머드(짐승)','아기매머드':'아기매머드(짐승)'}.get(k) or M[k]['이름']; s=17
            while d.textlength(nm,font=F(s))>w-6: s-=1
            d.text((X+w//2,Y+h+2),nm,font=F(s),fill=(50,48,44),anchor='ma')
    I.save(sys.argv[1]); print(I.size,n,[(u,len(v)) for u,v in L])
