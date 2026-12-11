"""16-0 설계시안 15번: 늪 추가 구조물·작은 마을 제안 자리와 개념(위에서 본 그림, 읽기만). 모양은 개념(칸 설계 아님)."""
import sys, math, textwrap
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 19); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(C.HERE/'판독_늪.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
BASE = C.shade_rgb(d['rgb'], d['vy']).astype(np.float32)*0.85+30
rng = np.random.default_rng(1650)
a, b, c, e = 1100, 3980, 2460, 5240; k = 0.7
im = Image.fromarray(np.clip(BASE[b-Z0:e-Z0, a-X0:c-X0], 0, 255).astype(np.uint8)).resize((int((c-a)*k), int((e-b)*k)), Image.LANCZOS)
pad = 36
notes = [
 'A ★ 물 위 장대 마을(남동 평지, x2000–2300 z4880–5150): 학원에 딸린 뱃사람·필사공 마을. 평지를 얕게 파 물길 3–4줄(수심 1–2)을 내고, 장대 위 집 6–9채(크기·높이 다르게, 같은 집 되풀이 금지)·널판 다리·작은 나루·물레방아 1. 밋밋 타일이 가장 많이 모인 곳을 채우고 물:땅을 45:55 쪽으로 올림. 학원(대형)을 물 건너 바라보는 자리(삼각형 법칙: 마을=중형, 학원=대형).',
 'B 길목 관문 탑(북쪽 둑길, 1870 4200 둘레): 쌍둥이 산에서 내려오는 큰길이 늪에 들어서는 곳에 무너진 관문 탑 1(높이 25–35). 관문을 지나면 학원이 정면으로 드러나는 "첫 조망" 자리(엘든 링 관문 원칙). 큰길은 그대로, 탑은 길 옆 둔덕에.',
 'C 수정 실험 폐허 섬(동쪽 큰 물, x2050–2250 z4100–4420): 학원의 실험이 남긴 자수정 덩어리가 솟은 작은 섬 2–3개와 반쯤 잠긴 돌 방. 밤에 빛남(자수정·발광 이끼), 물속 보상. 배나 둑을 건너 닿음(새 다리 없이 얕은 여울).',
 'D 젖은 숲 섬·둔덕(늪 전체 바탕): 나무가 0.1%라 맹그로브·짙은 참나무 고사목·덩굴 숲 섬을 무리로(물가 위주, 자작 금지), 갈대 둔덕 +2~+5. 다른 안과 같이 하면 효과가 큼.']
lines = [l for t in notes for l in textwrap.wrap(t, int(im.size[0]/14.2))]
can = Image.new('RGB', (im.size[0]+pad+10, im.size[1]+pad+40+22*len(lines)), 'white'); can.paste(im, (pad, pad))
dr = ImageDraw.Draw(can, 'RGBA')
P = lambda x, z: (pad+(x-a)*k, pad+(z-b)*k)
for x in range((a//100+1)*100, c, 100):
    if x % 200 == 0: dr.text((P(x, b)[0]-14, 10), str(x), fill='black', font=FS)
for z in range((b//100+1)*100, e, 100):
    if z % 200 == 0: dr.text((0, P(a, z)[1]-8), str(z), fill='black', font=FS)
# A 장대 마을
for pts in ([(2010, 4930), (2060, 4960), (2120, 4950), (2190, 4990), (2260, 5010)], [(2040, 5020), (2100, 5040), (2160, 5080), (2230, 5090)], [(2080, 4890), (2110, 4930), (2130, 4990), (2120, 5060)]):
    dr.line([P(*p) for p in pts], fill=(40, 100, 220, 230), width=max(3, int(8*k)))
for i, (x, z, s) in enumerate([(2045, 4945, 9), (2090, 4985, 12), (2150, 4965, 8), (2175, 5030, 10), (2230, 4985, 7), (2075, 5050, 8), (2215, 5070, 9), (2135, 4910, 7)]):
    dr.rectangle([*P(x-s/2, z-s/2), *P(x+s/2, z+s/2)], fill=(120, 80, 50, 255), outline=(40, 20, 10))
dr.line([P(2045, 4945), P(2090, 4985), P(2150, 4965), P(2175, 5030), P(2215, 5070)], fill=(160, 120, 70, 255), width=2)
x, y = P(2000, 4870); dr.text((x, y-26), 'A ★ 물 위 장대 마을', fill=(150, 0, 0), font=FB)
# B 관문 탑
x, y = P(1872, 4205); dr.rectangle([x-7, y-7, x+7, y+7], fill=(90, 90, 100), outline='black'); dr.text((x+10, y-12), 'B 길목 관문 탑', fill=(150, 0, 0), font=FB)
dr.line([P(1872, 4205), P(1800, 4700)], fill=(255, 255, 255, 160), width=2)
# C 수정 섬
for (x, z, r) in [(2100, 4170, 14), (2180, 4260, 10), (2130, 4360, 12)]:
    q = P(x, z); dr.ellipse([q[0]-r*k, q[1]-r*k, q[0]+r*k, q[1]+r*k], fill=(170, 90, 220, 255), outline=(80, 20, 120))
x, y = P(2060, 4120); dr.text((x, y-24), 'C 수정 실험 폐허 섬', fill=(110, 0, 140), font=FB)
# D 숲 섬
for i in range(28):
    x = rng.uniform(1300, 2300); z = rng.uniform(4080, 4900); q = P(x, z)
    if d['wy'][int(z)-Z0, int(x)-X0] > d['hg'][int(z)-Z0, int(x)-X0]: continue
    rr = rng.uniform(6, 16)*k; dr.ellipse([q[0]-rr, q[1]-rr*0.7, q[0]+rr, q[1]+rr*0.7], fill=(30, 80, 30, 200))
x, y = P(1250, 4650); dr.text((x, y), 'D 젖은 숲 섬(짙은 초록 점, 자리 예시)', fill=(20, 70, 20), font=FB)
x, y = P(1748, 4731); dr.text((x+40, y+60), '레아 루카리아(마술학원)', fill='black', font=FS)
dr.text((pad, im.size[1]+pad+6), '늪 추가 구조물·작은 마을 제안 자리(개념, 칸 설계 아님)', fill='black', font=FB)
for i, t in enumerate(lines): dr.text((pad, im.size[1]+pad+36+22*i), t, fill='black', font=FS)
can.save(C.PV/'설계시안_늪_제안개념.png'); print(can.size)
