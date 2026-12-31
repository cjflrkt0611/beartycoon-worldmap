"""카드2의 '모습' 글을 읽어 64x64 스킨을 그림. python 스킨2.py"""
import zlib; from 스킨그리기 import *; from 카드2 import M2; import 종족 as J; HR={}
K=dict(빨='a8443a',노='d9ab45',파='3f6a92',초='55794a',남='34415f',보='76568a',분='d78fa4',하늘='86b4c8',갈='7a5233',검='35322f',흰='ece8dd',회='8b8d8c',크림='e9ddc2',베이지='cdb48c',이끼='6f7d45')
H=dict(갈='6e4526',검='2d2623',노='c99a4a',빨='a04a28',회='8f8c88',흰='e6e2da',초='5d7348',남='3c4a72')
SK=['efc29c','e5b48e','d9a27a','c68a60','a8704a']; TONE={'텁터비사막':(2,5),'매마린마을':(2,5),'휘파람마을':(2,4),'소곤잎새마을':(0,2)}
dk=lambda c,k=.8: hx(c)*k
def draw(k,m,vil):
    seed=zlib.crc32(k.encode()); s=S(m['slim'],seed); r=np.random.default_rng(seed); w=m['모습'].split(); o={a.split('=')[0]:a.split('=')[1] for a in w if '=' in a}; has=lambda a:a in w
    r.integers(0,4); sk=J.tone(k,vil); hr=J.FUR[0] if J.sp(k)=='눈털보' else {'갈':'4d423d','검':'35302e','빨':'7a4434','회':'8f8c88','흰':'d9d4cc'}.get(o['머리'],'4d423d') if J.sp(k)=='바위살' else H[o['머리']]; HR[k]=hr
    if J.sp(k)=='바위살' and '여' not in w and '대머리' not in w: w.append('대머리')
    if J.sp(k)=='잎귀' and '귀' in w: w.remove('귀')
    if J.sp(k) in('땅딸보','바위살','깃머리') and '수염' in w: w.remove('수염')
    old=o['머리'] in('흰','회'); fem=has('여'); kid=m['키']<.8
    base(s,sk,sk if has('대머리') else hr); rows=['hhhhhhhh','hhhhhhhh','hhhhhhh.','hhhhh.h.','hhhh....','hhh.....'] if not fem else ['hhhhhhhh','hhhhhhhh','hhhhhhhh','hhhhhhh.','hhhhhh..','hhhhh...','hhhh....']
    if has('대머리'): rows=['........','........','hhhh....','hhhhh...','hhh.....']; s.fill('head',sk,0,2,sides=('back',))
    hair_side(s,hr,rows); eye=['4a3524','3f5c3a','39606b','5b4034','2f4658'][r.integers(5)]; line='hhhhhhhh' if not has('대머리') else 'ssssssss'; fringe=['hhsssshh','hhhhsshh','hsshhssh','hhshhshh','hsssssss'][r.integers(5)] if not has('대머리') else 'ssssssss'
    face=[line,line if not has('대머리') else 'ssssssss',fringe,'sbbssbbs' if not fem else 'ssssssss','swessews','spsnnsps' if fem or kid else 'sssnnsss','ssssssss','sssmmsss']
    if old and m['키']<.96: face[4]='seesseEs'.lower()
    s.art('head','front',face,{'h':hr,'s':sk,'b':dk(hr,.85) if 0 else hr,'w':'f6f3ea','e':eye,'p':'dd917c' if J.sp(k)=='사람' else J.mix(sk,1.1),'n':J.mix(sk,.88),'m':'a5574a'})
    if has('안경'): s.art('head','front',['.gg..gg.','g..gg..g','.gg..gg.'],{'g':'b89a55'},x=0,y=3)
    if has('수염'):
        s.fill('head',hr,6,8,1,sides=('front',),x0=1,x1=7); s.fill('head',hr,5,6,1,sides=('front',),x0=2,x1=6)
        if old: s.fill('body',hr,0,3,1,sides=('front',),x0=2,x1=6)
        s.px('head','front',3,7,'a5574a',1); s.px('head','front',4,7,'a5574a',1)
    if has('긴'): s.fill('head',hr,2,8,1,sides=('back',)); [s.fill('head',hr,2,8,1,sides=(d,),x0=x,x1=x+4) for d,x in (('right',0),('left',4))]; s.fill('body',hr,0,5,1,sides=('back',),x0=1,x1=7)
    if has('묶음'): s.fill('head',hr,2,6,1,sides=('back',),x0=2,x1=6); s.px('head','back',3,2,'c2566a',1); s.px('head','back',4,2,'c2566a',1)
    if has('땋음'): s.fill('head',hr,3,8,1,sides=('back',),x0=3,x1=5); [s.fill('body',hr,0,6,1,sides=('front',),x0=x,x1=x+1) for x in (0,7)]; [s.px('body','front',x,6,'c2566a',1) for x in (0,7)]
    if has('귀'): [(s.px('head',d,x,4,sk,1,.97),s.px('head',d,x-(1 if d=='right' else -1),3,sk,1,.97)) for d,x in (('right',5),('left',2))]
    # 옷
    top=K[o['옷']]; pt=K[o['바지']]; slv=int(r.integers(6,10)) if '망토' not in o else 10; s.all('body',top,fold=True); [(s.all(a,top,y1=slv,fold=True),s.fill(a,dk(top,.8),slv-1,slv),s.fill(a,sk,slv,12)) for a in ARM]
    s.fill('body',dk(top,.75),0,1,sides=('front','back'),x0=2,x1=6); s.px('body','front',3,1,sk); s.px('body','front',4,1,sk)
    belt=K[o['띠']] if '띠' in o else '4f3622'; s.fill('body',belt,9,11 if '띠' in o else 10); s.px('body','front',3,9,'d9b24c'); s.px('body','front',4,9,'d9b24c')
    if has('무늬'):   # 고원 사람: 목둘레와 옷단에 톱니 무늬
        [s.px('body',d,x,y,'ece8dd' if (x+y)%2 else 'd9ab45') for d in SIDE for x in range(8 if d in('front','back') else 4) for y in (6,7)]; [s.px(a,d,x,slv-2,'ece8dd' if x%2 else 'a8443a') for a in ARM for d in SIDE for x in range(3 if s.slim and d in('front','back') else 4)]
    if '조끼' in o: c=K[o['조끼']]; s.fill('body',c,0,9,1,sides=('right','left','back')); [s.fill('body',c,0,9,1,sides=('front',),x0=x,x1=x+1) for x in (0,1,6,7)]; s.fill('body',dk(c,.75),0,9,1,sides=('front',),x0=2,x1=3); s.px('body','front',1,3,'d9b24c',1); s.px('body','front',6,6,'d9b24c',1)
    if '멜빵' in o: c=K[o['멜빵']]; [s.fill('body',c,0,9,1,sides=('front','back'),x0=x,x1=x+1) for x in (1,6)]; s.px('body','front',1,7,'d9b24c',1); s.px('body','front',6,7,'d9b24c',1)
    if '앞치마' in o: c=K[o['앞치마']]; s.fill('body',c,2,12,1,sides=('front',),x0=1,x1=7); [s.fill('body',c,0,2,1,sides=('front',),x0=x,x1=x+1) for x in (1,6)]; s.fill('body',dk(c,.8),7,10,1,sides=('front',),x0=2,x1=6); s.fill('body',dk(c,.85),8,9,1,sides=('right','left','back')); [s.fill(l,c,0,4,1,sides=('front',)) for l in LEG]
    if '망토' in o:
        c=K[o['망토']]; s.fill('body',c,0,11,1,sides=('back',),fold=True); s.fill('body',c,0,4,1,sides=('front','right','left')); s.fill('body',c,4,6,1,sides=('front',),x0=0,x1=2); s.fill('body',c,4,6,1,sides=('front',),x0=6,x1=8)
        [(s.fill(a,c,0,4,1),s.cap(a,c,layer=1,sides=('top',))) for a in ARM]; s.px('body','front',3,1,'d9b24c',1); s.px('body','front',4,1,'d9b24c',1); q='d9ab45' if has('무늬') else dk(c,.72); [s.px('body',d,x,3,q if x%2 else dk(c,.85),1) if isinstance(q,str) and 0 else s.fill('body',q,3,4,1,sides=(d,),x0=x,x1=x+1) for d in SIDE for x in range(0,8 if d in('front','back') else 4,2)]; s.fill('body',q,10,11,1,sides=('back',))
    boot='4a3322' if not has('장화') else '3c4a3a'; bh=7 if has('장화') else int(r.integers(8,10))
    for l in LEG: s.all(l,pt,fold=True); s.fill(l,boot,bh,12); s.fill(l,dk(boot,1.35),bh,bh+1); s.cap(l,dk(boot,.7),sides=('bot',))
    if fem and '앞치마' not in o and r.random()<.6: [s.fill(l,top,0,6,1,fold=True) for l in LEG]
    # 머리에 쓴 것
    if '띠머리' in o: c=K[o['띠머리']]; s.fill('head',c,1,2,1); [s.px('head',d,x,1,'ece8dd',1) for d in SIDE for x in range(1,8,3)]
    if '모자' in o:
        v=o['모자']; hc=next((K[a] for a in K if v.endswith(a) and v!=a and v not in('밀짚','납작','삿갓')),None)
        if v.startswith('수건'): s.fill('head',hc,0,2,1); s.cap('head',hc,layer=1,sides=('top',)); s.fill('head',hc,2,5,1,sides=('back',),x0=1,x1=7); s.fill('head',dk(hc,.82),1,2,1)
        if v.startswith('터번'): s.fill('head',hc,0,3,1); s.fill('head',dk(hc,.85),1,2,1); s.cap('head',hc,layer=1,sides=('top',)); s.px('head','front',3,1,'c2566a',1); s.px('head','front',4,1,'d9b24c',1); s.fill('head',hc,3,7,1,sides=('back',),x0=3,x1=5)
        if v.startswith(('베일','두건')): s.fill('head',hc,0,8,1,sides=('back','right','left')); s.fill('head',hc,0,2,1,sides=('front',)); s.cap('head',hc,layer=1,sides=('top',)); [s.fill('head',hc,2,8,1,sides=('front',),x0=x,x1=x+1) for x in (0,7)]; s.fill('head',dk(hc,.82),1,2,1,sides=('front',)); s.fill('body',hc,0,4,1,sides=('back',))
        if v.startswith('털'): s.fill('head',hc,0,3,1); s.cap('head',hc,layer=1,sides=('top',)); s.fill('head','ece8dd',2,3,1); [s.fill('head',hc,3,6,1,sides=(d,),x0=2,x1=6) for d in('right','left')]; [s.px('head','top',x,y,'ece8dd',1) for x in (3,4) for y in (3,4)]
        if v.startswith('버섯'): s.fill('head',hc,0,3,1); s.cap('head',hc,layer=1,sides=('top',)); [s.px('head',d,x,y,'f1ece0',1) for d in SIDE for x,y in ((1,1),(5,0),(6,2),(3,2))]; [s.px('head','top',x,y,'f1ece0',1) for x,y in ((1,1),(5,2),(3,5),(6,6))]
        if v in('밀짚','삿갓'): c='d9b65c' if v=='밀짚' else 'b7a06a'; s.fill('head',c,0,2,1); s.cap('head',c,layer=1,sides=('top',)); s.fill('head','a8443a' if v=='밀짚' else dk(c,.8),1,2,1); s.fill('head',dk(c,.9),2,3,1); [s.px('head','top',x,y,dk(c,.86) if 0 else 'c49c44',1) for x in range(0,8,2) for y in range(x%4//2,8,2)]
        if v=='납작': c=['5a5148','4c5a66','6b4a3a'][r.integers(3)]; s.fill('head',c,0,2,1); s.cap('head',c,layer=1,sides=('top',)); s.fill('head',dk(c,.7),2,3,1,sides=('front',)); s.px('head','top',3,3,dk(c,.7),1) if 0 else None
    if has('그을음'):
        for part,sd,n in (('head','front',2),('body','front',5),('ra','front',3),('la','front',3),('rl','front',3)):
            u,v,ww,hh=rect(s.P[part],0,sd)
            for _ in range(n): x,y=int(r.integers(ww)),int(r.integers(5 if part=='head' else 0,hh)); s.A[v+y,u+x,:3]*=.72
    J.skinfix(s,k,sk,hr); s.save(k)
HAND=dict(bittul=('e8b48c','7a4a2a'),teobeok=('c98f66','4a2f1f'),hanadul=('f0c39c','2f2723'),ssaegeun=('e3b293','e9e4dc'),ppodeuk=('d9a27a','b5682e'),cheombeong=('c4895e','3a3a3e'),pongdang=('eab58e','a8472c'))
if __name__=='__main__':
    import pathlib; from 카드2 import G2; from 카드 import M; import 스킨그리기 as Q
    [f() for f in (Q.bittul,Q.teobeok,Q.hanadul,Q.ssaegeun,Q.ppodeuk,Q.cheombeong,Q.pongdang)]; T={}
    for g in G2:
        for k in g['사람']: draw(k,dict(M2[k],키=M[k]['키']),g['마을']); T[k]=(J.tone(k,g['마을']),HR[k])
    T.update(HAND); O=pathlib.Path('모형'); O.mkdir(exist_ok=True); X={}
    for k,(sk,hr) in T.items():
        B=J.boxes(k,M[k],sk,hr); X[k]=dict(모형=B,껍질=J.bulk(k),날개=J.sp(k)=='깃머리' and M[k]['키']>.9)
        if B: Image.fromarray(J.texture(k,B),'RGBA').save(O/f'{k}_머리.png'); (O/f'{k}.json').write_text(__import__('json').dumps(J.model(k,B)),encoding='utf8')
        if X[k]['껍질']: Image.fromarray(np.clip(J.armor(k,M[k]['slim']),0,255).astype(np.uint8),'RGBA').save(O/f'{k}_몸.png')
        if X[k]['날개']: q,w=J.wing(k); [Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(O/f'{k}_{n}.png') for a,n in((w,'날개'),(q,'날개그림'))]
    (O/'모형.json').write_text(__import__('json').dumps(X,ensure_ascii=False),encoding='utf8'); print(len(T),'모형',sum(bool(v['모형']) for v in X.values()),'껍질',sum(v['껍질'] for v in X.values()),'날개',sum(v['날개'] for v in X.values()))
