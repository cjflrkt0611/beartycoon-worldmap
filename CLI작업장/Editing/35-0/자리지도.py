# -*- coding: utf-8 -*-
"""위에서 본 지금 지도에 번호와 권장 이름을 얹는다."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
R = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); D = R/'CLI작업장/Preview/35-0'
JU = next((R/'CLI작업장/Editing/19-0/글꼴_주아').rglob('*.ttf')); F = lambda s: ImageFont.truetype(str(JU), s)
im = ImageEnhance.Brightness(Image.open(D/'위지도_지금.png').convert('RGB').resize((2400, 2400), Image.LANCZOS)).enhance(0.86); S = 0.4
dr = ImageDraw.Draw(im)
# 번호, 이름, 글자 가운데(세계 좌표), 노랑 = 지역
지역 = [('나1', '산들바람언덕', 3080, 3500), ('나2', '텁터비사막', 4930, 3830), ('나3', '꾸벅나른숲', 800, 2330), ('나4', '화끈불끈산', 1080, 760), ('나5', '바스락노을숲', 2800, 1130),
      ('나6', '겨울잠설원', 4560, 760), ('나7', '둥실구름고원', 5010, 1900), ('나8', '어깨동무산', 1740, 3700), ('나9', '첨벙달빛늪', 1720, 4640), ('나10', '벌러덩들판', 2540, 2400),
      ('나11', '녹슨파도섬', 3080, 4200), ('나12', '퐁퐁물방울섬', 3860, 4200), ('나13', '야호메아리섬', 3080, 5330), ('나14', '꽃바람섬', 3860, 5330)]
# 번호, 이름, 점, 글자 자리(점에서 화면 픽셀, 왼쪽 기준 l / 오른쪽 r / 가운데 c)
마을 = [('가1', '새벽녘마을', 3122, 3194, 'c', -46), ('가2', '매마린마을', 5208, 3103, 'c', 46), ('가3', '아랫목마을', 1070, 1080, 'c', 44), ('가4', '재투성이마을', 1007, 1567, 'c', 44),
      ('가5', '소곤잎새마을', 1404, 2771, 'c', -44), ('가6', '그믐달마을', 2000, 4230, 'r', 0), ('가7', '꼬르륵마을', 1630, 4220, 'l', 0), ('가8', '휘파람마을', 5417, 2130, 'c', 46),
      ('가9', '삐거덕마을', 3063, 4466, 'c', 42), ('가10', '뭉게굴뚝마을', 3123, 5031, 'c', 42), ('가11', '호호입김마을', 3750, 370, 'c', -44)]
def tag(cx, cy, no, nm, size, col, an='c'):
    fn, fs = F(size), F(int(size*.62)); a = dr.textlength(no, font=fs)+14; b = dr.textlength(nm, font=fn); w = a+8+b
    x = cx-w/2 if an == 'c' else (cx+20 if an == 'r' else cx-20-w); h = size*1.18; y = cy-h/2
    dr.rounded_rectangle([x, y+h*.14, x+a, y+h*.86], 8, fill=col, outline=(30, 25, 20), width=2)
    dr.text((x+a/2, y+h/2), no, font=fs, fill=(30, 25, 20), anchor='mm')
    dr.text((x+a+8, y+h/2), nm, font=fn, fill=col, anchor='lm', stroke_width=5, stroke_fill=(30, 25, 20))
for x, z in ((4700, 1486), (5414, 1468), (4499, 1934), (5041, 2223)):      # 휘파람마을은 다섯 고원에 흩어져 있음
    dr.ellipse([x*S-6, z*S-6, x*S+6, z*S+6], fill=(255, 255, 255), outline=(30, 25, 20), width=2)
for no, nm, x, z in 지역: tag(x*S, z*S, no, nm, 46, (255, 224, 110))
for no, nm, x, z, an, dy in 마을:
    X, Y = x*S, z*S; dr.ellipse([X-9, Y-9, X+9, Y+9], fill=(255, 255, 255), outline=(30, 25, 20), width=3)
    tag(X, Y+dy, no, nm, 34, (255, 255, 255), an)
im = im.crop((20, 0, 2400, 2170)); im.save(D/'이름자리_권장.jpg', quality=90); print(im.size, JU.name)
