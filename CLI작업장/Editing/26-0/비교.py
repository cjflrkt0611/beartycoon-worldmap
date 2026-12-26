from 공통 import *
for i in (0,1):
    if not (PV/f'쌍둥이_지금_{i}.png').exists(): Image.open(PV/'지금_쌍둥이_눈.png').crop((i*768,0,i*768+760,460)).save(PV/f'쌍둥이_지금_{i}.png')
I=[]
for n,t in (('지금','지금'),('두산가까이','가: 봉우리 사이 약 150칸'),('두산멀리','나: 봉우리 사이 약 210칸')):
    for i in (0,1):
        im=Image.open(PV/f'쌍둥이_{n}_{i}.png').copy(); d=ImageDraw.Draw(im); d.rectangle((0,0,440,34),fill=(20,20,20)); d.text((8,4),t+(' · 남쪽에서' if i==0 else ' · 북쪽에서'),font=F(20),fill='white'); I.append(im)
grid_im(I).save(PV/'두산_비교.png'); a,b=[Image.open(PV/f'쌍둥이_{n}_위.png') for n in ('두산가까이','두산멀리')]; grid_im([label(a,'가 위에서',22),label(b,'나 위에서',22)]).save(PV/'두산_위비교.png')
