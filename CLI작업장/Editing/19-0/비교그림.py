"""2차 삽화 지도 5장 비교 그림(한 장)"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
O = Path(__file__).resolve().parents[3]/'output/19-0_지도시안'; N = ['1 모험가의 낡은 지도', '2 잉크 화첩', '3 채색 세계지도', '4 어두운 보물지도', '5 큰 명소와 리본 이름표']
w, h = 1200, 675; S = Image.new('RGB', (w*2+30, (h+60)*3+10), (24, 20, 18)); d = ImageDraw.Draw(S); f = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 34)
for i, n in enumerate(N): x, y = (10+(i % 2)*(w+10), 8+(i//2)*(h+60)) if i < 4 else (w//2+15, 8+2*(h+60)); S.paste(Image.open(O/f'2차_{i+1}.png').resize((w, h), Image.LANCZOS), (x, y+48)); d.text((x+8, y), n, font=f, fill=(240, 226, 196))
S.save(O/'2차_비교.png')
