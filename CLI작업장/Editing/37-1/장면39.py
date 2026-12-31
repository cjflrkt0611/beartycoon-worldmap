"""정본 지형 위에 새 몸을 세운 눈높이 그림. python 장면39.py <저장> <열> 번호…"""
import sys; from 사람그림 import *; from multiprocessing import Pool
from 카드 import G,M
W0,H0=620,420
def one(n):
    from 자리39 import body; g=next(q for q in G if q['번호']==n); K=json.load(open('걷기39.json',encoding='utf8')); v=K['보기'].get(str(n)) or g['보기']; PP=dict(g['사람']); ex={144:'짐매머드',145:'아기매머드'}.get(n); RQ=json.load(open('방랑자자리.json',encoding='utf8'))
    if ex: PP[ex]=(*K['짐승'][ex],0,False)
    if g.get('무리'):
        for h in G:
            if h.get('무리')==g['무리']: PP.update(h['사람'])
        PP.update({e:(*RQ['탈것'][e],0,False) for e in g.get('짐승',[])})
    Bs=[]; ft=[]; top=0
    for k,q in PP.items():
        b,sc,_=body(k); y=q[1]-(b.meta.get('seat',0)*.9375/16*sc if q[5] else 0); Bs+=b.world(q[0],y,q[2],q[3],sc); ft.append((q[0],y,q[2],.5*sc)); top=max(top,b.height()*.9375/16*sc*(.6 if k==ex else 1))
    for p in g['소품']: Bs+=prop(p)
    if g.get('무리'): q=list(g['사람'].values())[0]; r=np.radians(q[3]); v=(q[0]-np.sin(r)*9.5+np.cos(r)*1.,q[1]+1.6,q[2]+np.cos(r)*9.5+np.sin(r)*1.)
    c=np.mean([q[:3] for k,q in PP.items() if k!=ex or n in(144,145)],0); x,y,z=map(int,c); b=(x-44,x+44,z-44,z+44,max(-64,y-14),y+34); V=rdw(*b); return draw(V,(b[0],b[4],b[2]),Bs,(v[0],v[1]+1.62,v[2]),(c[0],c[1]+top*.5,c[2]),68,(W0,H0),title=f"{n} {g['마을']} · {g['자리']}",feet=ft,ss=1)
if __name__=='__main__':
    ks=list(map(int,sys.argv[3:])); n=int(sys.argv[2])
    with Pool(6) as p: R=p.map(one,ks,chunksize=1)
    I=Image.new('RGB',(W0*n,H0*-(-len(ks)//n))); [I.paste(m,(W0*(i%n),H0*(i//n))) for i,m in enumerate(R)]; I.save(sys.argv[1])
