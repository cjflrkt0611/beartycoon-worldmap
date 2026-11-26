r"""A→B 004 쌍둥이 신전 꼭대기 사당 비교 그림(설계도·세계 안 씀).
지금(사당 폭 15·벽 8·볏 2) / 안1(벽 12·볏 4, 폭 그대로) / 안2(폭 19·깊이 16·벽 12·볏 5)
같은 시점·축척 4면 + 45° 한 장 → Preview/10-1/신전_사당비교.png, 수치·검사 → QA/10-1/신전_사당비교.json
python -I -X utf8 -B shrine_cmp.py
"""
import importlib.util, json, os, sys
sys.dont_write_bytecode = True
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
spec = importlib.util.spec_from_file_location('az', os.path.join(WS, 'Source', '10-1_아즈텍.py'))
az = importlib.util.module_from_spec(spec); spec.loader.exec_module(az)
import render09, check09, climbcheck, leakcheck, rules  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
B_ = az.Build
WHITE, PLAST, RED, BLUE, JADE, GOLD, PTUF = az.WHITE, az.PLAST, az.RED, az.BLUE, az.JADE, az.GOLD, az.PTUF


def shrine_house2(b, cx, z0, z1, hw, y, h, col, gold_dots=False, crest=2):
    """az.shrine_house 와 같고, 볏(톱니) 높이만 crest 층으로. crest>2 면 위로 갈수록 흰·색 띠를 번갈아 쌓고 맨 위 금 점."""
    az.shrine_house(b, cx, z0, z1, hw, y, h, col, gold_dots)
    if crest <= 2:
        return
    x0, x1 = cx - hw, cx + hw
    yr = y + h
    for x in range(x0 + 2, x1 - 1):                       # 앞뒤 볏을 위로 이어 올림(같은 톱니 칸)
        for z in (z0 + 2, z1 - 2):
            if (x - x0) % 2 == 0:
                for k in range(2, crest):
                    s = WHITE if k % 2 == 0 else col
                    if k == crest - 1 and gold_dots and (x - cx) % 4 == 0:
                        s = GOLD
                    b.set(x, yr + 3 + k, z, s)
    for z in range(z0 + 3, z1 - 2):                       # 옆 볏도 한 층 더
        for x in (x0 + 2, x1 - 2):
            if (z - z0) % 2 == 1:
                b.set(x, yr + 4, z, WHITE)


def temple(hw=7, h=8, depth=12, crest=2):
    b = B_('쌍둥이 신전', 101)
    X0, X1, ZN, ZS = -40, 40, -69, -1
    T, H = 5, 6
    SC = (-12, 12)
    SW, ALF = 4, 3
    TOP = T * H - 1

    def chan(x, z):
        return any(abs(x - c) <= SW + ALF for c in SC) and z >= -TOP

    for t in range(T):
        x0, x1 = X0 + 4 * t, X1 - 4 * t
        z0, z1 = ZN + 4 * t, ZS - 6 * t
        az.tt(b, x0, z0, x1, z1, H * t, H, RED if t % 2 == 0 else BLUE, near=chan, gold=8)
    az.ground(b, X0 - 1, ZN - 1, X1 + 1, 1)
    for c in SC:
        az.front_stairs(b, c, SW, 0, TOP, alf=ALF, heads=2, clear_to=TOP + 3)
        for x in list(range(c - SW - ALF, c - SW)) + list(range(c + SW + 1, c + SW + ALF + 1)):
            for z in (-TOP, -TOP - 1):
                for yy in range(TOP - 1, TOP + 3):
                    b.set(x, yy, z, RED if yy == TOP + 1 else WHITE)
            b.set(x, TOP + 3, -TOP, WHITE)
    tx0, tx1, tz0, tz1 = X0 + 16, X1 - 16, ZN + 16, ZS - 24
    for (cx, col, gd) in ((-12, BLUE, False), (12, RED, True)):
        shrine_house2(b, cx, tz0 + 3, tz0 + 2 + depth, hw, TOP + 1, h, col, gd, crest)
        for dx in (-4, 4):
            b.set(cx + dx, TOP + 1, min(tz0 + 5 + depth, tz1 - 4), az.CAMP)
    for x in range(tx0 + 1, tx1):
        b.set(x, TOP + 1, tz0, WHITE)
    for z in range(tz0, tz1 + 1):
        for x in (tx0, tx1):
            b.set(x, TOP + 1, z, WHITE if z % 2 else RED)
    for x in range(-4, 5):
        for z in range(tz1 - 3, tz1 + 1):
            b.set(x, TOP + 1, z, PLAST)
    b.set(0, TOP + 2, tz1 - 2, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    az.serpent(b, X0 + 6, 0, ZS + 1, 'south', 2)
    az.serpent(b, X1 - 6, 0, ZS + 1, 'south', 2)
    return az.finish(b)


VARS = [('지금', dict()), ('안1 높이·볏', dict(h=12, crest=4)), ('안2 폭·높이·볏', dict(hw=9, h=12, depth=16, crest=5))]
FN0 = {d[0]: d for d in az.DESIGNS}['az_twin_temple']
res, rows = {}, []
for name, kw in VARS:
    fn = (lambda kw=kw: temple(**kw))
    b, rr = az.build('az_twin_temple', FN0[1], fn)
    B = dict(b.b)
    ys = [p[1] for p in B]; xs = [p[0] for p in B]
    top_base = 30
    sh = [p for p in B if p[1] >= top_base and -21 - 2 <= p[0] <= -3 + 2 and -53 <= p[2] <= -30]   # 왼쪽 사당 둘레
    s_top = max(p[1] for p in sh) + 1
    r = check09.check(B, 'az_twin_temple')
    bb = B_('c', 1); bb.b = B
    hw = kw.get('hw', 7)
    out = {'전체높이': max(ys) + 1, '기단높이': top_base, '사당높이(바닥~볏 끝)': s_top - top_base,
           '사당폭': 2 * hw + 1, '사당깊이': kw.get('depth', 12), '기단폭': 81,
           '사당높이/기단높이': round((s_top - top_base) / top_base, 2), '사당폭/기단폭': round((2 * hw + 1) / 81, 2),
           '뜬블록': len(bb.floating()), '반칸틈': len(leakcheck.half_gaps(B)), '창없는방': len(check09.no_window_rooms(B)),
           '대칭': r.get('대칭') if isinstance(r.get('대칭'), (int, str)) else (len(r['대칭']) if r.get('대칭') else 0)}
    c = climbcheck.report(B, rooms_too=False)
    out['오르기'] = {k: (len(v) if isinstance(v, list) else v) for k, v in c.items()}
    out['검사요약'] = {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in r.items() if k not in ('원형',)}
    res[name] = out
    print(name, {k: v for k, v in out.items() if k != '검사요약'}, flush=True)
    faces = render09.sheet_row(B, 6)
    tmp = os.path.join(WS, 'Editing', '10-1', f'_iso_{len(rows)}.png')
    az._sl.render(B, tmp, '', a=4)
    rows.append((name, out, faces, Image.open(tmp).convert('RGB')))

f = render09._font(18); f2 = render09._font(14)
colw = [max(r[2][i].width for r in rows) for i in range(4)] + [max(r[3].width for r in rows)]
W = sum(colw) + 20 * 6
H = sum(max(max(i.height for i in r[2]), r[3].height) + 60 for r in rows) + 40
sheet = Image.new('RGB', (W, H), (252, 252, 252))
d = ImageDraw.Draw(sheet)
d.text((10, 8), '쌍둥이 신전 꼭대기 사당 비교 — 같은 축척(정면도 1칸=6px, 45° 1칸=4)  남·동·북·서 + 45°', fill=(20, 20, 20), font=f)
y = 40
for name, o, faces, iso in rows:
    d.text((10, y), f"{name}: 사당 폭 {o['사당폭']}·높이 {o['사당높이(바닥~볏 끝)']} / 전체 높이 {o['전체높이']} / 사당높이÷기단높이 {o['사당높이/기단높이']} · 사당폭÷기단폭 {o['사당폭/기단폭']}",
           fill=(150, 30, 30), font=f2)
    x = 10
    for i, im in enumerate(faces + [iso]):
        sheet.paste(im, (x, y + 22))
        x += colw[i] + 20
    y += max(max(i.height for i in faces), iso.height) + 60
out = os.path.join(WS, 'Preview', '10-1', '신전_사당비교.png')
sheet.save(out)
json.dump(res, open(os.path.join(WS, 'QA', '10-1', '신전_사당비교.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('그림', out, sheet.size)
