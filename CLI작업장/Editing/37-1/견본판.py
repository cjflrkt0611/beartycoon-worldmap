"""새 종족 견본 한 장: 왼쪽 끝이 지금 모습, 오른쪽이 새 모습. python 견본판.py"""
from 새종족그림 import *
from multiprocessing import Pool
P=[('용암등','용암등','화산 · 지금 바위살','주먹으로 짚고 걷는다. 등에 식은 용암 기둥','geuron'),('돌탑 수행자','돌탑 수행자','바람 고원 1안 · 지금 깃머리','시험을 넘을 때마다 머리 위에 돌이 하나 는다',''),('눈가림 수행자','눈가림 수행자','바람 고원 2안 · 지금 깃머리','눈을 가리고 바람에 떠서, 돌추로 몸을 붙든다',''),('숲 엘프','숲 엘프','숲 · 지금 잎귀 + 꽃송이','새싹·꽃 없음. 피부·머리·옷·몸집이 저마다 다르다',''),('두더지','두더지','공방 섬 · 지금 땅딸보','도수 안경, 큰 손, 등에 진 작은 기관',''),('소라게','소라게','바닷가 · 지금 지느러미','저마다 다른 집을 지고 다닌다',''),('개구리','개구리','늪 · 지금 개구리','사람 몸에 머리만 얹지 않고 웅크린 진짜 개구리',''),('털매머드','털매머드','설원 · 지금 눈털보','짐을 지고 눈길을 낸다. 엄니에 등불',''),('모래여우','모래여우','사막 · 지금은 사람','큰 귀로 더위를 식히고 석상처럼 앉아 지킨다','')]
OLD={'돌탑 수행자':'제관 유톡','눈가림 수행자':'제관 유톡','용암등':'대장장이 그론','숲 엘프':'정원사 포피','두더지':'시계공 클라우스','소라게':'생선 장수 마레','개구리':'뱃사공 구르','털매머드':'산장지기 보리스','모래여우':'무덤지기 나디르'}
PW,PH=1000,470
def job1(p):
    k,ti,land,desc,_=p; L=R[k][1]; Bs=[]; ft=[]; key=next(i for i,m in M.items() if m['이름']==OLD[k]); yaw=22; X=0; pos=[]
    o=person(key,0,0,0,yaw,4,False); Bs+=o; pos.append((0,'지금')); X=.75
    for nm,f,kw,s in L:
        b=f(**kw); W=b.world(0,0,0,yaw,s); xs=[(q['t']+q['R']@(np.array([a,c,d])*q['hi']))[0] for q in W for a in(-1,1) for c in(-1,1) for d in(-1,1)]; lo,hi=min(xs),max(xs); dx=X+.22-lo; Bs+=b.world(dx,0,0,yaw,s); pos.append((dx+(lo+hi)/2,nm)); X=dx+hi
    x0,x1=-.7,X+.15; cx=(x0+x1)/2; span=max(x1-x0,4.6); D=12.; w=2*np.degrees(np.arctan(span/2/(D-1.2)*PH/PW*0+span/2/(D-1.2))); g=np.dstack([np.full((8,8,3),(190,200,176)),np.full((8,8),255.)])
    Bs.append(box(np.eye(3),(cx,-.03,0),(-30,-.02,-30),(30,.02,30),{'top':np.dstack([np.full((60,60,3),(196,205,184))+np.random.default_rng(1).choice([-3,0,3],(60,60,1)),np.full((60,60),255.)])}))
    e=(cx,2.6,D); vf=2*np.tan(np.radians(w/2)); mid=1.02 if span<7 else 1.12; I=draw(None,None,Bs,e,(cx,mid,0),w,(PW,PH-84),ss=2); C=Image.new('RGB',(PW,PH),(250,249,244)); C.paste(I,(0,84)); d=ImageDraw.Draw(C); F=lambda s,b=1: ImageFont.truetype('malgunbd.ttf' if b else 'malgun.ttf',s)
    d.text((22,10),ti,font=F(34),fill=(40,38,34)); d.text((22+d.textlength(ti,font=F(34))+16,22),land,font=F(22,0),fill=(120,96,52)); d.text((22,52),desc,font=F(21,0),fill=(80,78,72))
    fv=np.array((cx,mid,0))-np.array(e); fv/=np.linalg.norm(fv); r=np.array([1.,0,0]); u=np.cross(r,fv); t=np.tan(np.radians(w/2))
    for x,n in pos:
        v=np.array((x,-.0,1.0))-np.array(e); z=v@fv; sx=(v@r/z/t+1)/2*PW; sy=84+(1-(v@u)/z/t*PW/(PH-84))/2*(PH-84); d.text((sx,min(sy+6,PH-30)),n,font=F(18),fill=(150,60,40) if n=='지금' else (50,48,44),anchor='ma')
    return C
if __name__=='__main__':
    with Pool(5) as p: L=p.map(job1,P,chunksize=1)
    n=(len(L)+1)//2; I=Image.new('RGB',(PW*2+12,n*(PH+12)),(222,219,208))
    order=[1,2,3,5,7,0,4,6,8]
    for j,i in enumerate(order): I.paste(L[i],((j%2)*(PW+12),(j//2)*(PH+12)))
    I.save(PV/'종족_새견본.png'); [L[i].save(PV/f'견본_{P[i][0]}.png') for i in range(len(L))]; print(I.size)
