"""16-0 설계시안 4번: 바람 고원 밑 탐험 지역 3안 위에서 본 개념 그림(읽기만, 자리 표시용 그림).
지금 정본 판독 위에 계획 모양을 그린다. 모양은 개념(칸 설계 아님)."""
import sys, math
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 19); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(C.HERE/'판독_바람.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
BASE = C.shade_rgb(d['rgb'], d['vy'])
rng = np.random.default_rng(1640)
def blob(dr, P, k, x, z, r, fill, outline, seed, elong=1.0, ang=0.0):
    g = np.random.default_rng(seed); n = 28; th = np.linspace(0, 2*np.pi, n, endpoint=False)
    rr = r*(1+0.22*nd.gaussian_filter1d(g.standard_normal(n), 2, mode='wrap'))
    pts = []
    for t, q in zip(th, rr):
        ex, ez = q*math.cos(t)*elong, q*math.sin(t)
        ca, sa = math.cos(ang), math.sin(ang)
        pts.append(P(x+ex*ca-ez*sa, z+ex*sa+ez*ca))
    dr.polygon(pts, fill=fill, outline=outline)
def panel(x0, z0, x1, z1, k, title, draw_fn, notes):
    sub = BASE[z0-Z0:z1-Z0, x0-X0:x1-X0].astype(np.float32)*0.85+30
    im = Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize((int((x1-x0)*k), int((z1-z0)*k)), Image.LANCZOS)
    import textwrap; wcap = max(30, int(im.size[0]/14.5)); notes = [l for t in notes for l in textwrap.wrap(t, wcap)]
    pad = 34; can = Image.new('RGB', (im.size[0]+pad+10, im.size[1]+pad+28+22*len(notes)), 'white'); can.paste(im, (pad, pad))
    dr = ImageDraw.Draw(can, 'RGBA')
    P = lambda x, z: (pad+(x-x0)*k, pad+(z-z0)*k)
    for x in range((x0//100+1)*100, x1, 100): dr.line([*P(x, z0), P(x, z0)[0], pad-5], fill='black'); dr.text((P(x, z0)[0]-14, 2), str(x), fill='black', font=FS)
    for z in range((z0//100+1)*100, z1, 100): dr.line([pad-5, P(x0, z)[1], *P(x0, z)], fill='black'); dr.text((0, P(x0, z)[1]-18), str(z), fill='black', font=FS)
    draw_fn(dr, P, k)
    dr.text((pad, im.size[1]+pad+4), title, fill='black', font=FB)
    for i, t in enumerate(notes): dr.text((pad, im.size[1]+pad+28+22*i), t, fill='black', font=FS)
    return can
# ---------------- 안 1: 바람에 깎인 버섯바위 들
def f1(dr, P, k):
    # 바람결(북동→남서) 쓸린 띠
    for i in range(14):
        x = 4660+rng.uniform(0, 560); z = 2430+rng.uniform(0, 170); L_ = rng.uniform(40, 110)
        dr.line([P(x, z), P(x-L_*0.8, z+L_*0.45)], fill=(150, 120, 80, 110), width=max(2, int(5*k)))
    big = [(4815, 2505, 14), (4990, 2470, 11), (5135, 2545, 16)]
    mid = [(4730, 2460, 7), (4760, 2545, 8), (4880, 2440, 6), (4905, 2575, 7), (5040, 2530, 8), (5075, 2455, 6), (5200, 2480, 7), (5210, 2590, 6), (4950, 2525, 5)]
    for i, (x, z, r) in enumerate(big): blob(dr, P, k, x, z, r*1.0, (235, 225, 205, 255), (90, 80, 70), 10+i, 1.3, 0.5)
    for i, (x, z, r) in enumerate(mid): blob(dr, P, k, x, z, r, (210, 205, 195, 255), (90, 80, 70), 30+i, 1.15, 0.4)
    for i in range(46):
        x = 4670+rng.uniform(0, 560); z = 2425+rng.uniform(0, 185); blob(dr, P, k, x, z, rng.uniform(1.8, 3.5), (180, 175, 168, 255), (90, 80, 70), 60+i)
    # 아치·구멍 바위·보상
    x, z = 4940, 2500; dr.arc([*P(x-16, z-10), *P(x+16, z+10)], 200, 340, fill=(120, 60, 40), width=4); dr.text((P(x, z)[0]+6, P(x, z)[1]-30), '바람 아치', fill=(120, 40, 20), font=FS)
    for (x, z, t) in [(5135, 2545, '큰 버섯바위 꼭대기 보상(옆 바위 턱으로 오름)'), (4815, 2505, '구멍 바위(바람 소리)'), (5040, 2530, '바위 밑 굴 보상')]:
        a, b = P(x, z); dr.ellipse([a-6, b-6, a+6, b+6], fill=(230, 50, 50)); dr.text((a+8, b+4), t, fill=(150, 0, 0), font=FS)
    a, b = P(4950, 2279); dr.ellipse([a-6, b-6, a+6, b+6], fill=(40, 90, 220)); dr.text((a+8, b-18), '별 보는 단(남 고원 끝): 내려다보는 첫 조망', fill=(20, 50, 160), font=FS)
    dr.line([P(4320, 2560), P(4560, 2540), P(4660, 2520)], fill=(240, 240, 40, 220), width=3); dr.text(P(4330, 2575), '본류 길(J4)에서 들을 걸어 들어옴(새 길 없음)', fill=(90, 70, 0), font=FS)
p1 = panel(4300, 2200, 5450, 2680, 1.05, '안 1 ★ 바람에 깎인 버섯바위 들 (고원 남쪽 들 띠, 약 600×200칸)', f1,
           ['크게 3·중간 9·작게 40여 개, 크기·모양·간격 다르게 무리 지어 둠(같은 간격·같은 모양 금지). 재질: 방해석·섬록암·응회암 줄무늬(사막 테라코타와 다른 흰·회색).',
            '모가지가 가는 버섯 모양(목 폭 = 갓 폭의 30–50%), 갓은 북동쪽(바람 오는 쪽)으로 기울게. 땅은 바람결 따라 쓸린 거친 흙·잔디 줄(곧은 띠 금지).',
            '고원 위로 오르는 길 없음: 모든 바위는 고원 벼랑에서 150칸↑ 떨어진 들에만. 보상은 바위 꼭대기·바위 밑 굴에.'])
# ---------------- 안 2: 그늘 협곡의 버려진 채석장
def f2(dr, P, k):
    # 남 고원 북쪽 벼랑 밑에 깎아 낸 계단 자국
    for i, (x, z, w, h) in enumerate([(4905, 2062, 40, 16), (4950, 2070, 30, 12), (4985, 2060, 26, 14), (4875, 2075, 20, 10)]):
        dr.rectangle([*P(x-w/2, z-h/2), *P(x+w/2, z+h/2)], fill=(170, 170, 175, 230), outline=(60, 60, 60))
        dr.rectangle([*P(x-w/2+4, z-h/2+3), *P(x+w/2-4, z+h/2-3)], outline=(90, 90, 90))
    for i in range(16):
        x = 4840+rng.uniform(0, 190); z = 2010+rng.uniform(0, 45)
        dr.rectangle([*P(x, z), *P(x+rng.uniform(3, 7), z+rng.uniform(3, 6))], fill=(150, 150, 150, 255), outline=(70, 70, 70))
    for (x, z) in [(4920, 2030), (4985, 2035)]:
        a, b = P(x, z); dr.line([a-14, b+10, a, b-14, a+14, b+10], fill=(110, 70, 30), width=4)
    dr.line([P(4870, 2040), P(4800, 2080), P(4740, 2150), P(4700, 2250)], fill=(110, 70, 30, 200), width=3)
    a, b = P(4955, 2072); dr.ellipse([a-6, b-6, a+6, b+6], fill=(20, 20, 20)); dr.line([a, b, a+20, b+40], fill=(20, 20, 20), width=3)
    dr.text((a+10, b+30), '막다른 갱도 40칸(고원 속, 윗면까지 100칸↑ 남김) → 보상 방', fill=(0, 0, 0), font=FS)
    dr.text((P(4720, 2005)[0], P(4720, 2005)[1]), '깨진 기중기 2·돌덩이 더미', fill=(110, 60, 20), font=FS)
    dr.text((P(4705, 2200)[0], P(4705, 2200)[1]), '돌 끌던 바퀴 자국(굽게)', fill=(110, 60, 20), font=FS)
p2 = panel(4620, 1960, 5130, 2320, 1.45, '안 2  그늘 협곡의 버려진 채석장 (중앙·남 고원 사이 그늘진 골, 약 250×120칸)', f2,
           ['고원 사원 돌을 캐던 옛 채석장: 남 고원 북쪽 벼랑 밑을 2–4단(단 높이 4–8, 최대 16) 네모로 깎은 자국, 돌덩이 더미, 깨진 나무 기중기.',
            '그늘(벼랑 북쪽, 하루 대부분 해 안 듦)이라 이끼·고사리. 갱도는 막다른 굴 40칸(고원 윗면까지 100칸↑ 남김, 폭포 동굴과 이어지지 않음).',
            '겹침 주의: 화산 폐레일과 겹치지 않게 레일은 쓰지 않음(나무 굴림대·끌던 자국).'])
# ---------------- 안 3: 해안 절벽 밑 지하 물길 동굴
def f3(dr, P, k):
    pts = [(5585, 1995), (5620, 2010), (5660, 2000), (5700, 2020), (5740, 2010), (5780, 2030), (5835, 2035)]
    dr.line([P(*p) for p in pts], fill=(40, 120, 230, 200), width=max(3, int(9*k)))
    a, b = P(5585, 1995); dr.ellipse([a-8, b-8, a+8, b+8], fill=(40, 160, 240)); dr.text((a-150, b-30), '남동 고원 벼랑 밑 샘(물 나오는 굴 입구, 낮은 벼랑 밑)', fill=(0, 60, 150), font=FS)
    for (x, z, t) in [(5660, 2000, '천장 뚫린 곳(빛 기둥, 지름 6–10 굽은 꼴)'), (5740, 2010, '물속 보상 상자'), (5835, 2035, '바다 쪽 해식 동굴 출구')]:
        a, b = P(x, z); dr.ellipse([a-6, b-6, a+6, b+6], fill=(230, 50, 50)); dr.text((a+8, b+6), t, fill=(150, 0, 0), font=FS)
    a, b = P(5630, 1838); dr.ellipse([a-50*k, b-50*k, a+50*k, b+50*k], outline=(200, 0, 0), width=2); dr.text((a+10, b-10), '기계(소재) — 80칸 띄움', fill=(200, 0, 0), font=FS)
p3 = panel(5450, 1700, 5900, 2200, 1.3, '안 3  고원 밑 지하 물길 동굴 (동쪽 해안 띠, 물길 약 260칸)', f3,
           ['남동 고원 벼랑 밑 샘에서 나온 물이 들 밑 굴(폭 6–10, 높이 5–9)로 흘러 바다 쪽 해식 동굴로 나감(설정집 8.2 "바람 고원 계곡수" 제안과 맞음).',
            '천장 뚫린 곳 1–2곳(빛), 발광 이끼·큰 흘림잎, 물속 보상. 입구는 구덩이가 아니라 벼랑 밑 굴(가운데 들 큰 구멍과 겹치지 않게).',
            '물 작업이라 물 이어짐·샘 검사(품질 규칙)와 바다 수면 맞춤이 필요해 셋 중 품이 가장 큼.'])
W = max(p.size[0] for p in (p1, p2, p3)); H = p1.size[1]+max(p2.size[1], p3.size[1])+10
can = Image.new('RGB', (max(W, p2.size[0]+p3.size[0]+10), H), 'white'); can.paste(p1, (0, 0)); can.paste(p2, (0, p1.size[1]+10)); can.paste(p3, (p2.size[0]+10, p1.size[1]+10))
can.save(C.PV/'설계시안_바람밑_3안개념.png'); print(can.size)
