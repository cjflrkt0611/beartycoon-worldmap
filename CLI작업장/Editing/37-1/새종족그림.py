"""새 종족 견본 그림. python 새종족그림.py <줄 이름…|모두>"""
from 사람그림 import *; from 새종족2 import *; from multiprocessing import Pool
# 종족: (이름, 땅, [(누구, 만드는 법, 인자, 키)])
R={
'용암등':('화산',[('대장장이 그론',lava,dict(seed=1,tool='망치',cloth='5b3a2a'),1.05),('빵집 주인 보르타',lava,dict(seed=2,skin='8a6250',rock='5a4b46',fem=1,cloth='b08a5a',tool='빵'),.95),('그라누 할아버지',lava,dict(seed=3,skin='7a6a62',rock='6b6562',glow='c9683a',old=1,cloth='6a4a5a'),.9),('본코',lava,dict(seed=4,skin='9a6a54',rock='4a4244',kid=1,cloth='c07a3a'),.58)]),
'돌탑 수행자':('바람 고원 1안',[('제관 유톡',cairn,dict(seed=11,n=5,hold='지팡이',band='b5502f'),.98),('방울장이 간조르',cairn,dict(seed=12,n=4,col='7f8084',c2='9a948a',band='3f6f8c',hold='종'),1.),('돌마 할머니',cairn,dict(seed=13,n=3,col='9a8a68',c2='b09c78',band='7c5a8c',moss=1,tilt=1.5,hold='실'),.9),('니마',cairn,dict(seed=14,n=2,band='d29a32',open_=1),.8)]),
'눈가림 수행자':('바람 고원 2안',[('제관 유톡',monk,dict(seed=21,old=1,robe='9a3f2c'),1.12),('길잡이 카르마',monk,dict(seed=22,hat=1,robe='c08a34',skin='a8704a'),1.05),('악사 텐바',monk,dict(seed=23,flute=1,robe='4f6a78',skin='d9a27a'),1.05),('니마',monk,dict(seed=24,robe='b9702c',w8=0,beads=0,skin='d9a27a'),.72)]),
'숲 엘프':('어머니나무 숲',[('장로 에르네',elf,dict(seed=31,hair='dcdcd4',eye='5b8f9a',top='e3e2d0',robe=1,circ='d8b04e',hold='지팡이',cloak='5b7a5a',skin='ecd3ba'),1.06),('파수꾼 로웰',elf,dict(seed=32,hair='6b4a2c',eye='7a8f3a',top='5a5f3a',hood=1,cloak='3f5236',hold='활',mark='4f7a4a',skin='d9ae86'),1.02),('야경꾼 녹스',elf,dict(seed=33,skin='8a8298',hair='e8e6ee',eye='e0b84a',top='3a3a4c',cloak='2c3044',style='묶음',hold='등',pant='2e2c38',boot='26242c',mark='c9c4dc'),1.02),('목수 알더',elf,dict(seed=34,skin='b9825a',hair='8a3f22',eye='5a7a3a',top='a8834e',style='땋음',wide=2.2,sleeve=0,apron='6b4a30',hold='도끼',pant='54452f'),1.),('정원사 포피',elf,dict(seed=35,skin='f3d2bc',hair='d98a5a',eye='4f8f7a',top='e6d9b4',style='곱슬',soft=1,apron='7fa07a',hold='가위',robe=0,pant='8a6a4a'),.86),('릴라',elf,dict(seed=36,skin='e8c49e',hair='3b2c28',eye='6a9a4a',top='7f9a5a',style='단발',kid=1,cloak='a8793a',hold='묘목'),.8)]),
'두더지':('공방 섬',[('시계공 클라우스',mole,dict(seed=41,fur='6b6464',cloth='7a4a3a',hat='납작',old=1,hold='시계'),.8),('보일러공 루트비히',mole,dict(seed=42,hold='망치'),.84),('식당 주인 베르타',mole,dict(seed=43,fur='8a6248',cloth='efe6d2',hat='수건',gear='냄비',fem=1,hold='팬'),.84),('밧줄꾼 브람',mole,dict(seed=44,fur='7a4a34',cloth='4f5f6a',gear='밧줄',hat='가죽',lens='ffd98a'),.84),('피니',mole,dict(seed=45,fur='a08468',cloth='c2703a',hat='삐죽',gear='',kid=1),.56)]),
'소라게':('바닷가',[('생선 장수 마레',crab,dict(seed=51,claw=0,lid=0),.86),('어부 델마르',crab,dict(seed=52,col='4f86a0',house='오두막',claw=1,lid=2,eh=-1.6),.9),('잠수부 네레오',crab,dict(seed=53,col='7a5a8c',house='잠수모',claw=2,lid=1,eh=-3),.88),('마니',crab,dict(seed=54,col='e8a04a',house='양동이',lid=3,eh=.6),.56)]),
'개구리':('늪',[('뱃사공 구르',frog,dict(seed=61,hat='삿갓',cloak='6a5a42',hold='노',old=1,col='8a8f4a',spot='5f6432'),.9),('약사 페넬',frog,dict(seed=62,hold='등',cloak='3f3a5a'),.88),('약초꾼 토디',frog,dict(seed=63,col='b98a4a',belly='f0dcae',spot='7a5530',hat='연잎'),.84),('폴리',frog,dict(seed=64,col='4f8fa8',belly='e8e6c8',spot='2c3f6a',hc='2f4a6a',hold='책'),.58)]),
'털매머드':('설원',[('산장지기 보리스',mammoth,dict(seed=71,lamp=1),.95),('짐꾼 브록',mammoth,dict(seed=72,fur='54443c',blanket='8a6a34',trim='3f4a52',pack='통',broken=1,fringe=1),.92),('가렛',mammoth,dict(seed=73,fur='8a6a4c',blanket='4a5a72',pack='방패',fringe=2),.92),('욘',mammoth,dict(seed=74,fur='9a7450',kid=1,blanket='4f8a8c'),.5)]),
'모래여우':('사막',[('무덤지기 나디르',fennec,dict(seed=81,fur='3f3a3c',belly='6b625e',cloth='2f5f78',tip='241f20',hold='창',collar='보석'),1.),('상인 오마르',fennec,dict(seed=82,head='터번',cloth='b5502f',hold='항아리',collar='끈'),.9),('레일라',fennec,dict(seed=83,fur='e6c894',head='베일',cloth='7a4a78',collar='구슬'),.88),('누르',fennec,dict(seed=84,fur='e2b068',head='없음',kid=1,cloth='4f8f9a'),.58)]),
}
W,H=330,400
def one(a):
    f,kw,s,yaw,sz,ey,ly,fv=a; b=f(**kw); return draw(None,None,b.world(0,0,0,yaw,s),(0,ey,6.4),(0,ly,0),fv,sz,ss=2)
def job(f,kw,s,yaw=28,sz=(W,H)): return (f,kw,s,yaw,sz,1.75,1.14,30)
if __name__=='__main__':
    ks=[k for k in R if sys.argv[1] in('모두',k)]; fn=ImageFont.truetype('malgunbd.ttf',30); fs=ImageFont.truetype('malgun.ttf',21)
    J=[(k,i,y) for k in ks for i in range(len(R[k][1])) for y in((28,) if sys.argv[1]=='모두' else (28,205))]
    with Pool(7) as p: L=p.map(one,[job(*R[k][1][i][1:],yaw=y) for k,i,y in J],chunksize=1)
    if sys.argv[1]!='모두':
        k=ks[0]; n=len(R[k][1]); I=Image.new('RGB',(W*n,H*2),(240,242,236))
        for (k,i,y),a in zip(J,L): I.paste(a,(i*W,0 if y==28 else H))
        I.save(PV/f'새_{k}.png'); print(I.size)
