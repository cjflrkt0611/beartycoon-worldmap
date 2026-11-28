"""12-10 검사(12-7 check7 과 같은 항목) + 그림. python -I -X utf8 check10.py → 검사10.json, 건축시안/12-10_*.png"""
import sys, os, json, glob
H10 = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(H10), "12-7")
sys.path.insert(0, P7)
from lib7 import *  # noqa
import check09, climbcheck, passcheck as PC, entrycheck as E  # noqa
import work, work2  # noqa
import gen7  # noqa (색)
import render09
from PIL import Image, ImageDraw, ImageFont
OUT10 = os.path.join(H10, 'schem')
JB = jar_blocks()
PROPS = os.path.join(P3, '_속성기준.json')
fix_light()                                                                   # light 구멍 보정판으로 검사
res = {}
for key, before in (('bt_vol_v11_stack', os.path.join(P7, 'schem', 'bt_vol_stack_시안2.schem')), ('bt_aka_h5_beacon', os.path.join(P7, 'schem', 'bt_aka_h5_beacon.schem'))):
    path = os.path.join(OUT10, key + '.schem')
    S = Schem(path); B = S.blocks()
    A = Schem(before).blocks()
    c = check09.check(dict(B), key)
    r = {'이름': S.name, '기준점': S.off, '크기(X·Y·Z)': [S.W, S.H, S.L], '블록': len(B), '직전 판과 다른 칸': len(diff(A, B)),
         '왕복': schemlib.read_schem(path) == B, 'jar에 없는 이름': sorted({v.split('[')[0] for v in B.values()} - JB),
         '이름·속성 오류': schemlib.validate(sorted(set(B.values())), JAR, PROPS), '금지 블록': sorted(n for n in {v.split('[')[0] for v in B.values()} if 'birch' in n or 'sign' in n or 'banner' in n)}
    for k in ('문문제', '유리판', '사다리', '다락문', '비대칭면', '원형문제', '반칸틈', '어두운층', '뜬블록', '굴뚝', '창없는방', '창칸'):
        v = c.get(k); r[k] = len(v) if isinstance(v, list) else v
    cr = climbcheck.report(B)
    r['오르기(못 닿는 방·사다리·계단)'] = [len(cr['못닿는방']), len(cr['사다리']), len(cr['계단'])]
    j, two, up = work.door_extra(B, max(p[1] for p in B))
    r['문 앞뒤 둘째 칸 막힘'] = len(two); r['바깥문 점프 없이 못 닿음'] = len(work2.door_jump(B))
    runs = [len(run) for (_, _, _, run) in PC.ladders(B)]
    r['사다리 가장 긴 줄'] = max(runs) if runs else 0
    low, high, nroom, cells = work.room_heights(B)
    r['층고 3 미만'] = len(low); r['층고 7 초과'] = len(high)
    R = work2.nojump_reach(B)
    r['점프 없이 닿는 가장 높은 발 높이'] = max(h for (_, _, h) in R) / 2
    if key == 'bt_vol_v11_stack':
        plat = sorted((x, z) for (x, z, h) in R if h == 42)
        r['전망 턱(발 높이 21)에 점프 없이 닿는 칸'] = len(plat); r['전망 턱 칸 예'] = plat[:40]
        doors = E.doors(B)
        r['문'] = doors
        dx_, dy_, dz_, f = doors[0]
        r['문 앞 2칸(발·머리)'] = [[(dx_, y, dz_ + t), B.get((dx_, y, dz_ + t))] for t in (1, 2) for y in (dy_, dy_ + 1)]
        r['가마 아치 앞(점프 없이 닿음)'] = {sx: any((sx * 9, -5, h) in R for h in (0, 1)) and any((sx * 9, -3, h) in R for h in (0, 1)) for sx in (-1, 1)}
        fire = [p for p, v in B.items() if E.nm(v) == 'campfire' and 'signal_fire=true' in v]
        r['신호 모닥불과 그 밑'] = [(p, B.get((p[0], p[1] - 1, p[2]))) for p in fire]
    else:
        r['꼭대기 전망 마루에 닿음'] = (4, -7, 42) in R
        fire = [p for p, v in B.items() if E.nm(v) == 'campfire' and 'signal_fire=true' in v]
        r['신호 모닥불과 그 밑'] = [(p, B.get((p[0], p[1] - 1, p[2]))) for p in fire]
    res[key] = r
    print(key, json.dumps(r, ensure_ascii=False, default=str)[:2600])
json.dump(res, open(os.path.join(H10, '검사10.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)

# ---------------- 그림
F = lambda n: ImageFont.truetype(FONT, n)
S = Schem(os.path.join(OUT10, 'bt_vol_v11_stack.schem')); B = S.blocks()
A = Schem(os.path.join(P7, 'schem', 'bt_vol_stack_시안2.schem')).blocks()
render09.elev_sheet(B, os.path.join(OUT, '12-10_vol_v11_stack_4면.png'), 'bt_vol_v11_stack  화산 중턱 11. 무너진 굴뚝 탑  (위 = 보정 전, 아래 = 보정 뒤)', before=Schem(os.path.join(H10, 'schem_보정전', 'bt_vol_v11_stack.schem')).blocks(), s=9)
schemlib.render(B, os.path.join(OUT, '12-10_vol_v11_stack_등각.png'), 'bt_vol_v11_stack  화산 중턱 11. 무너진 굴뚝 탑', a=10)


def sil(Bk, s):
    cells = {(x, y) for (x, y, z) in Bk if y >= 0}
    us = [c[0] for c in cells]; ys = [c[1] for c in cells]
    U0, Y1 = min(us), max(ys)
    im = Image.new('RGB', ((max(us) - U0 + 1) * s, (Y1 + 1) * s), (196, 222, 244))
    d = ImageDraw.Draw(im)
    for (u, y) in cells:
        d.rectangle([(u - U0) * s, (Y1 - y) * s, (u - U0 + 1) * s - 1, (Y1 - y + 1) * s - 1], fill=(40, 46, 56))
    return im


items = [(os.path.basename(p)[:-6], schemlib.read_schem(p)) for p in sorted(glob.glob(os.path.join(SCH, 'bt_vol_v*.schem')))] + [('시안2', A), ('v11_stack 최종', B)]
s1, s2 = 5, 4
el = [render09.elevation(Bk, '남', s1) for _, Bk in items]
sl = [sil(Bk, s2) for _, Bk in items]
W = max(sum(e.width for e in el) + 16 * (len(el) + 1), 1500)
H1 = max(e.height for e in el); H2 = max(e.height for e in sl)
im = Image.new('RGB', (W, H1 + H2 + 150), (252, 252, 252))
d = ImageDraw.Draw(im)
d.text((12, 8), f'화산 마을: 기존 10채 · 시안 2 · 최종 을 같은 축척으로 (남쪽 정면, 1칸={s1}픽셀)', fill=(20, 20, 20), font=F(17))
x = 16
for (k, Bk), e in zip(items, el):
    im.paste(e, (x, 40 + H1 - e.height))
    d.text((x, 44 + H1), f"{k.replace('bt_', '')}\n높이 {max(p[1] for p in Bk) + 1}", fill=(150, 30, 30) if '시안' in k or '최종' in k else (60, 60, 60), font=F(12))
    x += e.width + 16
y2 = 40 + H1 + 50
d.text((12, y2), f'200칸 떨어져서 본 정면 윤곽(1080p 화면·시야 70° 기준 1칸이 약 {s2}픽셀)', fill=(20, 20, 20), font=F(17))
d.rectangle([0, y2 + 30, W, y2 + 30 + H2 + 14], fill=(196, 222, 244))
x = 16
for e in sl:
    im.paste(e, (x, y2 + 36 + H2 - e.height)); x += e.width + 16
d.rectangle([0, y2 + 36 + H2, W, y2 + 36 + H2 + 8], fill=(90, 120, 80))
im.save(os.path.join(OUT, '12-10_vol_v11_stack_실루엣.png'))
S2 = Schem(os.path.join(OUT10, 'bt_aka_h5_beacon.schem'))
render09.elev_sheet(S2.blocks(), os.path.join(OUT, '12-10_aka_h5_beacon_4면.png'), 'bt_aka_h5_beacon  (위 = 12-7 보정판, 아래 = 봉화 밑 건초)',
                    before=Schem(os.path.join(P7, 'schem', 'bt_aka_h5_beacon.schem')).blocks())
print('그림 끝')
