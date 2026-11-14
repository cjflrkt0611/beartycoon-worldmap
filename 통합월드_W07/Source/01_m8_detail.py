import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from PIL import Image, ImageDraw, ImageFont
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def F(s): return ImageFont.truetype(FONT,s,index=1)
g=np.load('rb_ground.npy');t=np.load('rb_topid.npy');wet=np.load('m/wet.npy');road=np.load('m/road.npy');own=np.load('m/owner05.npy')
def sheet(x0,z0,x1,z1,step,title,marks,boxes,lines,out,grid=100):
    G=g[z0:z1:step,x0:x1:step].astype(float);T=t[z0:z1:step,x0:x1:step]
    dz,dx=np.gradient(G);shade=np.clip(0.7+0.3*(-dx-dz)/2*step,0.4,1.3)
    v=np.clip((G-60)/190,0,1);rgb=np.stack([110+130*v,145+80*v,90+120*v],-1)*shade[...,None]
    rgb[wet[z0:z1:step,x0:x1:step]]=[60,110,170];rgb[road[z0:z1:step,x0:x1:step]]=[235,195,120]
    rgb[isin_names(T,['cherry_leaves','pink_petals'])]=[245,160,205]
    c=(G//20)!=(np.roll(G,1,1)//20);rgb[c&(G>75)]*=0.75
    O=own[z0:z1:step,x0:x1:step];e=(O!=np.roll(O,1,0))|(O!=np.roll(O,1,1));rgb[e]=[255,255,255]
    PAD=60;im=Image.new('RGB',(G.shape[1]+PAD*2,G.shape[0]+PAD+90),(246,244,238));im.paste(Image.fromarray(np.clip(rgb,0,255).astype('u1')),(PAD,PAD));d=ImageDraw.Draw(im)
    P=lambda x,z:(PAD+(x-x0)/step,PAD+(z-z0)/step)
    for x in range((x0//grid+1)*grid,x1,grid): d.line([P(x,z0),P(x,z1)],fill=(30,30,30));d.text((P(x,z0)[0],PAD-6),str(x),font=F(13),fill=(30,30,30),anchor='mb')
    for z in range((z0//grid+1)*grid,z1,grid): d.line([P(x0,z),P(x1,z)],fill=(30,30,30));d.text((PAD-6,P(x0,z)[1]),str(z),font=F(13),fill=(30,30,30),anchor='rm')
    for (a,b,col) in lines: d.line([P(*p) for p in a],fill=col,width=3)
    for (x0_,z0_,x1_,z1_,col,lab) in boxes:
        d.rectangle([P(x0_,z0_),P(x1_,z1_)],outline=col,width=3); px,pz=P(x1_,z0_); bb=d.textbbox((px+6,pz),lab,font=F(15),anchor='lt'); d.rectangle(bb,fill=(255,255,255)); d.text((px+6,pz),lab,font=F(15),fill=col,anchor='lt')
    for (x,z,lab,col) in marks:
        px,pz=P(x,z);d.ellipse([px-6,pz-6,px+6,pz+6],fill=col,outline=(255,255,255),width=2)
        bb=d.textbbox((px+10,pz),lab,font=F(15),anchor='lm');d.rectangle([bb[0]-2,bb[1]-1,bb[2]+2,bb[3]+1],fill=(255,255,255));d.text((px+10,pz),lab,font=F(15),fill=(20,20,20),anchor='lm')
    [d.text((PAD,PAD+G.shape[0]+14+i*28),ln,font=F(19),fill=(20,20,20)) for i,ln in enumerate(title.split('\n'))]
    im.save(out,optimize=True)
A=json.load(open('m/academy_candidates.json'));ac=[A[1],A[3],A[5]]
boxes=[(c['corner_min_xz'][0],c['corner_min_xz'][1],c['corner_max_xz'][0],c['corner_max_xz'][1],(220,0,160),f'학원 후보{i} 기준Y{c["proposed_base_y"]}') for i,c in enumerate(ac,1)]
boxes+=[(1794,3662,1808,3676,(220,0,0),'보스1 북쪽 협곡 어귀 Y69'),(1754,4044,1768,4058,(220,0,0),'보스2 남쪽 협곡 출구 Y67'),(1778,3793,1792,3807,(220,0,0),'보스3 협곡 중간 Y64 (재조형 필요)')]
marks=[(1749,3775,'서봉 정상 Y246',(0,0,0)),(1838,3787,'동봉 정상 Y235',(0,0,0)),(1844,3865,'동봉 분기 후보(벚꽃 연못 선반 Y135)',(150,0,200)),(1707,3718,'서봉 분기 후보(턱 Y164)',(150,0,200)),(1683,3872,'서봉 분기 대안(턱 Y164)',(150,0,200)),(1882,3895,'벚꽃 연못 수면 Y138 (763㎡)',(60,110,170))]
line=[[(1785,3560),(1801,3669),(1796,3700),(1785,3780),(1772,3840),(1780,3900),(1781,3960),(1775,4040),(1790,4200),(1801,4372)]]
sheet(1300,3450,2300,4550,1,'쌍둥이산·늪 상세 (W05 실측, 1블록=1px)\n분홍: 학원 100×100 후보, 빨강: 보스 15×15 후보, 보라: 등반로 분기 후보, 노랑 선: 엘프↔늪 통로 후보선',marks,boxes,[(line[0],None,(255,220,0))],'m/01_상세_쌍둥이산_늪.png')
Wn=json.load(open('m/wind.json'));KR={'CENTRAL':'중앙','NW':'NW(툰드라 최근접)','NE':'NE','W':'W(로비·서쪽 최근접)','SE':'SE','S':'S(남서 2순위)'}
mk=[(p['centroid_xz'][0],p['centroid_xz'][1],f"{KR[p['name']]} 정상 Y{p['top_max']} 상부 {p['upper_area']:,}㎡",(200,90,0)) for p in Wn['plateaus']]
mk+=[(4931,2261,'기존 SOUTH 진입로 하단 Y70',(220,0,0)),(5334,2238,'기존 SE 진입로 하단 Y77',(220,0,0))]
bx=[(b['bbox_xz'][0],b['bbox_xz'][1],b['bbox_xz'][2],b['bbox_xz'][3],(90,60,20),f"다리 {b['axis']}축 {b['length']}") for b in Wn['bridges']]
sheet(4150,1200,5700,2650,2,'바람마을 고원 상세 (W05 실측, 1px=2블록)\n6고원 정상 Y·상부면적, 기존 진입로, 축 정렬 다리 6',mk,bx,[],'m/01_상세_바람고원.png')
