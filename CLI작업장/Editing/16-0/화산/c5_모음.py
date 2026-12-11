# 보고서용 위에서 본 전/후 모음: 지형 고침 3곳, 길 중턱 둘레, 길 북쪽(둑길~온천1~미니화산) (읽기만)
import sys
from PIL import Image, ImageDraw
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, hv
S0 = hv.Surf(); S1 = S0.copy()
for nm in ('물설계', '지형설계', '길설계_B'):
    X, Y, Z, AK, BK = hv.load_plan(nm); S1.apply([(X, Y, Z, AK)])
def stack(panels, path):
    W = max(p.size[0] for p in panels); H = sum(p.size[1]+8 for p in panels)
    out = Image.new('RGB', (W, H), 'white'); y = 0
    for p in panels: out.paste(p, (0, y)); y += p.size[1]+8
    out.save(path); print(path.name, out.size)
T = [('4번 자리(북동 초지 1538,401)', (1480, 340, 1610, 460), 3), ('5번 자리(북서 초지 532,478)', (470, 410, 600, 545), 3), ('9번 자리(서쪽 초지 421,628)', (360, 580, 480, 680), 3)]
stack([hv.pair(hv.top_img(S0, b, k), hv.top_img(S1, b, k), f'지금 — {t}', '후: 물 걷기 + 바닥 윤곽 풀기') for t, b, k in T], hc.PV/'화산_지형_전후_위.png')
G = [('중턱(성문·신전) 둘레: 큰길 끝, 정상 오름길, 동쪽 순환 턱길', (1060, 1150, 1400, 1420), 2),
     ('남쪽 비탈 굽잇길과 마을·온천2·온천3', (880, 1300, 1360, 1640), 2),
     ('북쪽: 둑길 → 온천1 → 북쪽 미니화산', (1030, 360, 1380, 1060), 2)]
stack([hv.pair(hv.top_img(S0, b, k), hv.top_img(S1, b, k), f'지금 — {t}', '후(★B)') for t, b, k in G], hc.PV/'화산_길_전후_위.png')
