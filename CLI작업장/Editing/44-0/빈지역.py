"""바이옴 무리별 빈 정도(8칸 눈금): 40칸 안에 지은 것·나무·물이 하나도 없는 땅의 몫. 판독은 12/29판. python 빈지역.py <그림>"""
import numpy as np, scipy.ndimage as ND, sys; from PIL import Image
d=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); gr=d['ground']; fl=d['fluid']; s=8; C=lambda a,f: getattr(a.reshape(750,8,750,8),f)((1,3))
land=C(~(fl>gr),'mean')>.5; ar=C(d['art'],'sum')>=6; tr=C(d['trunk'],'sum')>=1; wa=ND.binary_opening(C(fl>gr,'mean')>.3); B=d['biome'][4::8,4::8]; nb=[str(x) for x in d['biomes']]; D=lambda m: ND.distance_transform_edt(~m)*8
da,dt,dw=D(ar),D(tr),D(wa); G=dict(노을숲=['olive','copper','amber','maple','russet'],들판=['plains','sunflower_plains'],숲=['forest','flower_forest'],깊은숲=['dark_forest','pale_garden','taiga','sparse_jungle'],늪=['swamp'],사막=['desert','savanna'],악지=['badlands','wooded_badlands'],두산=['windswept_hills','stony_peaks','cherry_grove','old_lakebed'],고원=['meadow'],설원=['snowy_plains','snowy_taiga','snowy_slopes','frozen_peaks'])
for k,v in G.items():
    m=land&np.isin(B,[nb.index(x) for x in v]); z,x=np.nonzero(m); print(k,'넓이',int(m.sum())*64,'가운데',int(np.median(x))*8,int(np.median(z))*8,'나무까지',int(np.median(dt[m])),'지은 것까지',int(np.median(da[m])),'40칸 안 아무것도 없음 %',round(((da>40)&(dt>40)&(dw>40))[m].mean()*100))
col=dict(노을숲=(210,120,50),들판=(150,200,100),숲=(100,170,80),깊은숲=(50,110,70),늪=(110,120,80),사막=(230,210,140),악지=(200,100,60),두산=(170,170,160),고원=(150,220,160),설원=(240,245,250)); im=np.full((750,750,3),90,np.uint8); im[~land]=(70,120,200)
for k,v in G.items(): im[land&np.isin(B,[nb.index(x) for x in v])]=col[k]
e=land&(da>40)&(dt>40)&(dw>40); im[tr]=(20,80,30); im[ar]=(230,30,30); im[e]=(im[e]*.55+np.array([255,0,255])*.45).astype(np.uint8); I=Image.fromarray(im).resize((1500,1500),0)
from PIL import ImageDraw; q=ImageDraw.Draw(I); [(q.text((k/4,2),str(k),fill=(0,0,0)),q.text((2,k/4),str(k),fill=(0,0,0)),q.line((k/4,0,k/4,1500),fill=(0,0,0)),q.line((0,k/4,1500,k/4),fill=(0,0,0))) for k in range(0,6000,500)]; I.save(sys.argv[1],quality=88)
