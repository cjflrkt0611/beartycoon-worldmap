"""우물 동굴: 몸 크기(1×1×2)로 하늘에서 들어와 동굴을 다니는지, 세 입구 단면과 그림"""
from 공 import *
t0=time.time(); b=(3180,3570,3050,3300,40,140); V=rdw(*b); O=(b[0],b[4],b[2]); T=TT; nm=names(V)
from functools import reduce
K=np.array(io.REG.keys+['?']).astype(str); BL=['trapdoor','door','fence','wall','bars','pane','_bed','chest','slab','stairs','anvil','cauldron','chain','lantern','candle','carpet']
solid=~(T['air']|T['plant']|T['fluid'])[V]; op=~solid; two=op.copy(); two[:-1]&=op[1:]; two[-1]=False
l,n=ND.label(two); sky=np.zeros_like(two); g=hmap(V,O)-O[1]; Y=np.arange(V.shape[0])[:,None,None]
top=l[-3]; print('하늘 덩이',np.unique(top)[:5])
S=l==np.bincount(top[top>0]).argmax()
for nme,p in {'20번 물기둥 위':(3228,123,3231),'20번 물기둥 중간':(3228,112,3231),'20번 방':(3228,92,3231),'18번 위':(3533,89,3086),'18번 중간':(3533,86,3086),'18번 방':(3533,75,3086),'연못 구멍':(3338,79,3181),'이끼 홀':(3398,71,3150)}.items():
    x,y,z=p; k=(y-O[1],z-O[2],x-O[0]); print(nme,p,nx(V[k]),'하늘에서 두 칸 높이로 이어짐',bool(S[k]))
for t,xs,z,ys in(('연못 구멍 z3181',(3328,3350),3181,(66,96)),('연못 구멍 x3338',None,None,(66,96))):
    print('==',t)
    for y in range(ys[1],ys[0],-1):
        r=nm[y-O[1],z-O[2],xs[0]-O[0]:xs[1]-O[0]] if xs else nm[y-O[1],3172-O[2]:3192-O[2],3338-O[0]]
        print(y,''.join('.' if q in('air','cave_air') else '~' if q=='water' else 'g' if 'grass' in q else 'm' if 'moss' in q else '#' if q in('stone','andesite','tuff','dirt','deepslate') else 'o' for q in r))
eyes(V,O,[('20번 우물, 길드 안뜰',(3222,128.5,3224),(3228,124,3231),75),('20번 우물 밑 방',(3238,96,3240),(3228,96,3231),80),('연못 구멍 위',(3328,96,3172),(3338,82,3181),75),('18번 우물',(3526,94.5,3078),(3533,90,3086),75)],'_우물.png',cloud=False) if 0 else eyes(V,O,[('20번 우물, 길드 안뜰',(3222,128.5,3224),(3228,124,3231),75),('20번 우물 밑 방',(3238,96,3240),(3228,96,3231),80),('연못 구멍 위',(3328,96,3172),(3338,82,3181),75),('18번 우물',(3526,94.5,3078),(3533,90,3086),75)],'_우물.png'); print(round(time.time()-t0))
