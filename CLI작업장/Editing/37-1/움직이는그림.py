"""고른 사람의 동작을 게임과 같은 이음(곧은 이음)으로 그린 GIF. python 움직이는그림.py <저장> <열> id…  (id 앞 말: 이면 말 동작, 걷: 이면 걷기)"""
import sys; from 사람그림 import *; from multiprocessing import Pool; from scipy.spatial.transform import Rotation as RR,Slerp
from 움직임 import *; import zlib
N,FPS=44,10; w,h=230,270
def job(a):
    s,i0=a; md,k=s.split(':') if ':' in s else ('일',s); from 전원 import E; from 카드 import M; import 팩만들기 as P; u,nm,f,kw,sc=E[k]; walk=md=='걷'
    if walk: _,B=P.make((k,0)); b=B['b']; A_=34 if B['meta'].get('자세')=='뛰기' else 25; seq=[(10,{'lR':(A_*q,0,0),'lL':(-A_*q,0,0),'몸':(2,4*q,0,.5*(q>0)),'머리':(-1,-3*q,0),**({'aL':(20*q,0,0)} if not B['meta'].get('L') else {}),**({'aR':(-20*q,0,0)} if not B['meta'].get('R') else {})}) for q in(1,-1)]
    else: b=merge(f(**kw),False); C=clips(b,zlib.crc32(k.encode())%9973); seq=C['일' if md=='일' else '말']
    S=[solve(b,fr) for _,fr in seq]; T=[t for t,_ in seq]; H=b.height()*.9375/16*sc; e=max(0,H-2.05); o=[]; tot=sum(T)
    for i in range(i0,N,4):
        t=(i*20/FPS)%tot; j=0
        while t>=T[j]: t-=T[j]; j+=1
        a0,a1=S[j-1],S[j]; g=t/T[j]; X=type(b)(0); X.L=[]
        for q in b.L:
            q=dict(q); p=q['p']
            if p in a1: R=Slerp([0,1],RR.from_matrix([a0[p][1],a1[p][1]]))(g).as_matrix(); c=a0[p][0]*(1-g)+a1[p][0]*g; q['t']=c+R@(q['t']-b.J[p]['p']); q['R']=R@q['R']
            X.L.append(q)
        o.append((i,draw(None,None,X.world(0,0,0,24 if not walk else 55,sc),(0,1.85+e*.5,7.4+e*2.6),(0,1.0+e*.5,0),25,(w,h),ss=1,title=None)))
    return s,M[k]['이름'],o
if __name__=='__main__':
    ks=sys.argv[3:]; n=int(sys.argv[2]); FR=[Image.new('RGB',(w*n,(h+24)*-(-len(ks)//n)),(250,249,244)) for _ in range(N)]; F=ImageFont.truetype('malgunbd.ttf',16)
    with Pool(8) as p:
        for s,nm,o in p.imap_unordered(job,[(k,i) for k in ks for i in range(4)]):
            q=ks.index(s); X,Y=q%n*w,q//n*(h+24)
            for i,m in o: FR[i].paste(m,(X,Y)); ImageDraw.Draw(FR[i]).text((X+w//2,Y+h+1),nm,font=F,fill=(50,48,44),anchor='ma')
    P=FR[0].quantize(200); FR=[f.quantize(palette=P,dither=0) for f in FR]; FR[0].save(sys.argv[1],save_all=True,append_images=FR[1:],duration=1000//FPS,loop=0,optimize=True); print('ok',FR[0].size)
