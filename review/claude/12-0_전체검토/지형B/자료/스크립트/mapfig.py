import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
Image.MAX_IMAGE_PIXELS=None
base=Image.open(A/'overview_raw.png').convert('RGB')   # 3000x3000, 1px=2블록, 눈금 있음
C=json.load(open(A/'cands.json',encoding='utf8'))
V={'P01':'문제','P02':'문제','P03':'문제','P04':'문제','P05':'보통','P06':'보통','P07':'문제','P08':'문제','P09':'문제','P10':'보통','P11':'통과','P12':'보통','P13':'보통','P14':'보통','P15':'보통','P16':'보통','P17':'통과','P18':'통과','P19':'문제','P20':'보통'}
col={'문제':(255,40,40),'보통':(255,200,0),'통과':(80,255,80)}
im=base.copy(); d=ImageDraw.Draw(im)
for k,(x0,z0,x1,z1) in REG.items():
    d.rectangle([x0/2,z0/2,x1/2,z1/2],outline=(255,255,255),width=2); d.text((x0/2+6,z0/2+4),k,fill=(255,255,255),font=FN(34),stroke_width=3,stroke_fill=(0,0,0))
for c in C:
    x,z=c['c']; v=V[c['id']]; r=max(14,c['w']/4)
    d.ellipse([x/2-r,z/2-r,x/2+r,z/2+r],outline=col[v],width=5)
    d.text((x/2+r*0.7,z/2-r*0.9),f"{c['id']} {v}",fill=col[v],font=FN(30),stroke_width=3,stroke_fill=(0,0,0))
d.rectangle([0,2930,3000,3000],fill=(0,0,0)); d.text((10,2940),'W2 인위 후보 지도: 빨강=문제 · 노랑=보통 · 초록=통과(그림 확인 후). 흰 상자=검토용 지역 상자(근사). 눈금 500블록, 1px=2블록',fill=(255,255,255),font=FN(32))
im.save(FIG/'W2_후보지도.png'); print(im.size)
# W1-라 불일치 지도
H=np.load(A/'mismatch_map.npy')
cmap=np.array([[0,0,0],[255,255,255],[255,220,0],[255,120,0],[255,0,255],[255,0,0],[0,255,255],[120,255,0]],np.uint8)
names=['','눈블록·비눈바이옴','내륙 모래','테라코타·비악지','잔디·사막/악지','평지 돌판(비산악)','화산암 지표','진흙·비늪']
small=H[::2,::2]
over=np.array(base).copy(); m=small>0
over=(over*0.45).astype(np.uint8); over[m]=cmap[small[m]]
im2=Image.fromarray(over); d=ImageDraw.Draw(im2)
for k,(x0,z0,x1,z1) in REG.items(): d.text((x0/2+6,z0/2+4),k,fill=(255,255,255),font=FN(34),stroke_width=3,stroke_fill=(0,0,0))
y=2600
for i in range(1,8):
    d.rectangle([20,y,60,y+36],fill=tuple(int(c) for c in cmap[i])); d.text((70,y),names[i],fill=(255,255,255),font=FN(30),stroke_width=2,stroke_fill=(0,0,0)); y+=44
d.text((10,2950),'W1-라 바이옴-지표 불일치 칸 (바닐라 지표 문법 기준, 2블록당 1px 표본)',fill=(255,255,255),font=FN(32),stroke_width=2,stroke_fill=(0,0,0))
im2.save(FIG/'W1라_불일치지도.png'); print('ok')
