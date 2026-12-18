"""시안 5장 비교 그림(한 장)"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
O = Path(__file__).resolve().parents[3]/'output/19-0_지도시안'; N = dict(A='A 모험가의 양피지', B='B 갈색 펜화 고지도', C='C 실제 지형 음영', D='D 구역 문장 지도', E='E 청록 산수 두루마리')
w, h = 860, 800; S = Image.new('RGB', (w*3+40, (h+56)*2+20), (28, 24, 22)); d = ImageDraw.Draw(S); f = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 32)
for i, (k, n) in enumerate(N.items()):
    x, y = (10+i*(w+10), 10) if i < 3 else (w//2+10+(i-3)*(w+10), h+66); S.paste(Image.open(O/f'시안_{k}.png').resize((w, h), Image.LANCZOS), (x, y+44)); d.text((x+8, y), n, font=f, fill=(240, 226, 196))
S.save(O/'시안_비교.png'); print(S.size)
