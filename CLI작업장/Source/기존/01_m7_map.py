import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def F(s,bold=False): return ImageFont.truetype(FONT.replace('Regular','Bold') if bold else FONT,s,index=1)  # index1 = KR
S=3; PAD=110
g=np.load('rb_ground.npy')[1::S,1::S].astype(float);t=np.load('rb_topid.npy')[1::S,1::S];wet=np.load('m/wet.npy')[1::S,1::S]
lava=np.load('m/lava.npy')[1::S,1::S];road=np.load('m/road.npy');road=nd.maximum_filter(road.astype('u1'),3)[1::S,1::S]>0
own=np.load('m/owner05.npy')[1::S,1::S];wz=np.load('m/wzones.npy')[1::S,1::S]
bio=np.load('rb_biome.npy')[1::S,1::S]
dz,dx=np.gradient(g);shade=np.clip(0.72+0.28*(-dx-dz)/2,0.45,1.25)
v=np.clip((g-60)/200,0,1)
rgb=np.stack([118+110*v,150+70*v,96+110*v],-1)
snow=isin_names(t,['snow','snow_block','powder_snow','ice','packed_ice']);rgb[snow]=[235,240,245]
sand=isin_names(t,['sand','sandstone','red_sand','terracotta','orange_terracotta','red_terracotta','brown_terracotta','yellow_terracotta','white_terracotta','light_gray_terracotta']);rgb[sand]=[214,190,140]
rgb*=shade[...,None]
sea=wet&(g<=62); rgb[wet]=[70,120,175]; rgb[sea]=[52,92,140]; rgb[lava]=[235,95,25]; rgb[road]=[238,205,140]
# W zone tint
cols={1:(214,120,120),2:(150,120,210),3:(110,190,220),4:(120,200,110),5:(70,190,200),6:(225,165,90),7:(140,160,100),8:(200,130,90),9:(80,160,210),10:(90,130,170),11:(200,200,200)}
for j,c in cols.items():
    m=wz==j; a=0.33 if j!=11 else 0.12; rgb[m]=rgb[m]*(1-a)+np.array(c)*a
edge=(own!=np.roll(own,1,0))|(own!=np.roll(own,1,1)); rgb[edge]=[255,255,255]
wedge=((wz!=np.roll(wz,1,0))|(wz!=np.roll(wz,1,1)))&(own==0)&(np.roll(own,1,0)==0)&(np.roll(own,1,1)==0); rgb[wedge]=rgb[wedge]*0.55
H,Wd=g.shape
im=Image.new('RGB',(Wd+PAD+40,H+PAD+170),(246,244,238)); im.paste(Image.fromarray(np.clip(rgb,0,255).astype('u1')),(PAD,PAD))
d=ImageDraw.Draw(im)
def P(x,z): return (PAD+x/S,PAD+z/S)
# 9x9 grid
B=[round(i*6000/9) for i in range(10)]
for i,b in enumerate(B):
    d.line([P(b,0),P(b,6000)],fill=(40,40,40),width=1); d.line([P(0,b),P(6000,b)],fill=(40,40,40),width=1)
    d.text((PAD+b/S,PAD-18),str(b),fill=(40,40,40),font=F(15),anchor='mb'); d.text((PAD-8,PAD+b/S),str(b),fill=(40,40,40),font=F(15),anchor='rm')
for i in range(9):
    c=(B[i]+B[i+1])/2
    d.text((PAD+c/S,PAD-42),'ABCDEFGHI'[i],fill=(20,20,20),font=F(22,True),anchor='mb'); d.text((PAD-52,PAD+c/S),str(i+1),fill=(20,20,20),font=F(22,True),anchor='rm')
def stamp(x,z,txt,size=17,fill=(20,20,20),bg=(255,255,255),anchor='mm'):
    px,pz=P(x,z); f=F(size,True); bb=d.textbbox((px,pz),txt,font=f,anchor=anchor); d.rectangle([bb[0]-3,bb[1]-2,bb[2]+3,bb[3]+2],fill=bg); d.text((px,pz),txt,font=f,fill=fill,anchor=anchor)
def dot(x,z,r=6,fill=(220,30,30),outline=(255,255,255)):
    px,pz=P(x,z); d.ellipse([px-r,pz-r,px+r,pz+r],fill=fill,outline=outline,width=2)
def box(x0,z0,x1,z1,col,w=3): d.rectangle([P(x0,z0),P(x1,z1)],outline=col,width=w)
R=json.load(open('m/regions.json'))
labelpos={1:(1053,1350),2:(1000,2900),3:(2780,1150),4:(4190,560),5:(5050,2420),6:(3000,3150),7:(4950,3700),12:(1800,4650)}
for r in R:
    if r['id'] in labelpos: stamp(*labelpos[r['id']],r['name'],20)
Z=json.load(open('m/zones.json'))['zones']
for zn in Z:
    if zn['id']<=10:
        m=wz==zn['id'];zz,xx=np.nonzero(m)
        if len(xx): 
            dist=nd.distance_transform_edt(m);j=np.unravel_index(np.argmax(dist),dist.shape);stamp(j[1]*S,j[0]*S,'W%d'%zn['id'],18,fill=(255,255,255),bg=(60,60,60))
# wind plateaus
Wn=json.load(open('m/wind.json'))
KR={'CENTRAL':'중앙','NW':'NW','NE':'NE','W':'W','SE':'SE','S':'S'}
for p in Wn['plateaus']:
    c=p['centroid_xz']; stamp(c[0],c[1],f"{KR[p['name']]} Y{p['top_max']}",15,bg=(255,240,200))
stamp(4931,2290,'기존 S진입',13,bg=(255,220,220)); stamp(5334,2275,'기존 SE진입',13,bg=(255,220,220))
# islands
I=json.load(open('m/islands.json'))
for it in I['islands']:
    c=it['centroid_xz']; stamp(c[0],c[1]+40,it['name'],15)
    dot(*it['landing_W05'],5,fill=(255,200,0))
for p in I['pairs']:
    a,b=p['facing_shore_points']; d.line([P(*a),P(*b)],fill=(255,230,0),width=3)
# academy candidates
A=json.load(open('m/academy_candidates.json'))
acad=[A[1],A[3],A[5]]
for i,c in enumerate(acad,1):
    x0,z0=c['corner_min_xz'];x1,z1=c['corner_max_xz']; box(x0,z0,x1,z1,(255,60,200),3); stamp(x1+15,z0,f'학원{i}',14,bg=(255,210,240),anchor='lm')
# boss
boss=[(1801,3669,'보스1'),(1761,4051,'보스2'),(1785,3800,'보스3')]
for x,z,n_ in boss: box(x-7,z-7,x+7,z+7,(230,0,0),3); stamp(x+20,z,n_,13,bg=(255,220,220),anchor='lm')
# branch points
for x,z,n_ in [(1844,3865,'동봉 분기'),(1707,3718,'서봉 분기')]: dot(x,z,5,fill=(160,0,200)); stamp(x+(-15 if '서' in n_ else 15),z+25,n_,12,bg=(240,220,255),anchor='rm' if '서' in n_ else 'lm')
for x,z,n_ in [(1749,3775,'서봉 Y246'),(1838,3787,'동봉 Y235')]: dot(x,z,5,fill=(0,0,0))
stamp(1690,3760,'서봉',12,anchor='rm'); stamp(1900,3770,'동봉',12,anchor='lm')
# castle
box(4333,546,4516,652,(0,90,200),3); stamp(4425,520,'성채(축간 184×107)',13,bg=(210,230,255))
# lobby/desert entries
for x,y,z,n_ in [(2316,85,3423,'로비 서쪽 진입로'),(3795,85,2617,'로비 북동 진입로'),(4221,65,2775,'사막 북서 진입로'),(4480,69,3028,'사막 고개')]:
    dot(x,z,6,fill=(0,140,60)); stamp(x,z-35,n_,13,bg=(215,245,220))
# volcano
V=json.load(open('m/volcano.json'))
for c in V['cones']:
    if c['springs']: dot(*c['peak_xz'],6,fill=(240,90,0)); stamp(c['peak_xz'][0],c['peak_xz'][1]-35,'미니화산',12,bg=(255,225,200))
# river
stamp(3760,1690,'본류 북단(공급원 없음)',12,bg=(210,230,255))
# legend
ly=PAD+H+30
d.text((PAD,ly),'베어타이쿤 W05 실측 기준도 (1단계) · 저장 블록 재판독 기반 · 북쪽 −Z, 동쪽 +X · 3블록 표본',font=F(26,True),fill=(20,20,20))
d.text((PAD,ly+44),'흰 선: 지역 핵심 외곽(owner)  ·  색 띠: W1–W10 접경(W05 재계산), 옅은 회색: W11  ·  격자: 9×9 검수 격자(A–I 서→동, 1–9 북→남)',font=F(18),fill=(40,40,40))
d.text((PAD,ly+74),'분홍 상자: 학원 100×100 후보 · 빨간 상자: 보스 15×15 후보 · 보라 점: 등반로 분기 후보 · 노란 선: 섬 간 최근접 해안 · 노란 점: 기존 상륙점',font=F(18),fill=(40,40,40))
d.text((PAD,ly+104),'초록 점: 진입로 끝점 · 주황 점: 미니화산(온천 동반) · 파란 상자: 툰드라 성채 · 이 지도는 실데이터 렌더이며 개념 시안이 아님',font=F(18),fill=(40,40,40))
im.save('m/01_W05_실측_기준도.png',optimize=True)
print(im.size)
