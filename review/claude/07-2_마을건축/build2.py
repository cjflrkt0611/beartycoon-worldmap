"""마을 건축물 2차 만들기·검사·그림.
실행: python -I build2.py <26.2.jar> <props.json> volcano2|steampunk2|lobby [이름...]

검사
- 26.2 블록 이름·속성(jar + 실제 팔레트, 나무 종류·색만 다른 블록은 같은 틀로 봄)
- 뜬 블록, .schem 왕복
- 크기: 1차(out/volcano·out/steampunk 검사.json)와 같은 이름이면 가로·세로가 1.5배(부유 기지 2배) 이상인지
- 화산(volcano2): 붉은 벽돌(bricks·brick_stairs·brick_slab·brick_wall) 0
"""
import importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import read_schem, validate, render  # noqa: E402
from kit2 import no_brick  # noqa: E402

import rules as _rules  # noqa: E402
jar, props, mod = sys.argv[1], sys.argv[2], sys.argv[3]
only = set(sys.argv[4:])
m = importlib.import_module(mod)
OUT = os.path.join(HERE, 'out', mod)
os.makedirs(OUT, exist_ok=True)

# 속성 기준 넓히기: 나무 종류·색만 다른 같은 꼴 블록
real = json.load(open(props, encoding='utf-8'))
WOODS = ['oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo', 'crimson', 'warped']
COLORS = ['white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray', 'light_gray', 'cyan', 'purple',
          'blue', 'brown', 'green', 'red', 'black']
TMPL = {'_hanging_sign': 'spruce_hanging_sign', '_wall_hanging_sign': None, '_wall_sign': 'spruce_wall_sign', '_sign': 'spruce_sign'}
for w in WOODS:
    for suf, src in (('_hanging_sign', 'spruce_hanging_sign'), ('_wall_sign', 'spruce_wall_sign'), ('_sign', 'spruce_sign')):
        if src in real:
            real.setdefault(w + suf, real[src])
    real.setdefault(w + '_wall_hanging_sign', [['facing', 'waterlogged']])
for c in COLORS:
    real.setdefault(c + '_wall_banner', real.get('red_wall_banner', [['facing']]))
    real.setdefault(c + '_banner', real.get('light_gray_banner', [['rotation']]))
    real.setdefault(c + '_bed', [['facing', 'occupied', 'part']])
props2 = os.path.join(OUT, '_속성기준.json')
json.dump(real, open(props2, 'w', encoding='utf-8'))

# 1차 크기
old = {}
for d in ('volcano', 'steampunk'):
    p = os.path.join(HERE, 'out', d, '검사.json')
    if os.path.exists(p):
        for k, v in json.load(open(p, encoding='utf-8')).items():
            old[k] = v['크기(가로X·높이·세로Z)']

rp = os.path.join(OUT, '검사.json')
report = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else {}
bad_total = 0
for key, title, fn in m.DESIGNS:
    if only and key not in only:
        continue
    b = fn()
    _rr = _rules.apply_rules(b, title, key)      # 11/20 공통 규칙(굴뚝 0–1개, 층마다 광원)
    print('  규칙', key, _rr)
    for k_, v_ in list(b.b.items()):  # 축이 필요한 블록에 기본 축
        if '[' not in v_ and (v_ in ('basalt', 'polished_basalt', 'hay_block', 'bone_block') or v_.endswith(('_log', '_wood', '_stem'))):
            b.b[k_] = v_ + '[axis=y]'
    fl = b.floating()
    errs = validate(list(b.b.values()), jar, props2)
    if mod == 'volcano2':
        try:
            no_brick(b, key)
        except AssertionError as e:
            errs.append(str(e))
    path = os.path.join(OUT, key + '.schem')
    W, H, L, npal = b.save_schem(path)
    same = read_schem(path) == b.b
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    ratio = None
    if key in old:
        need = 2.0 if key.endswith('base') else 1.5
        ow, oh, ol = old[key]
        ratio = [round(W / ow, 2), round(L / ol, 2), round(H / oh, 2)]
        if W < need * ow - 0.01 or L < need * ol - 0.01:
            errs.append(f'크기 부족: 가로 {W}/{ow} 세로 {L}/{ol} (목표 {need}배)')
    big = max(W, L)
    a = 13 if big <= 24 else 10 if big <= 40 else 7 if big <= 70 else 5 if big <= 120 else 3 if big <= 210 else 2
    render(b.b, os.path.join(OUT, key + '.png'), title, a=a)
    report[key] = {'제목': title, '크기(가로X·높이·세로Z)': [W, H, L], '1차대비(가로·세로·높이)': ratio, '땅위높이': y1 + 1,
                   '땅속깊이': -y0, '블록수': len(b.b), '뜬블록수': len(fl), '뜬블록': fl[:8], '이름속성오류': errs, '왕복일치': same}
    bad_total += len(fl) + len(errs) + (0 if same else 1)
    print(key, [W, H, L], '1차대비', ratio, '블록', len(b.b), '뜬', len(fl), fl[:4], '오류', len(errs), '왕복', same)
    for e in errs[:6]:
        print('   ', e)
json.dump(report, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 한 장 모음(너무 크면 줄여서)
from PIL import Image
ims = []
for k, _, _ in m.DESIGNS:
    p = os.path.join(OUT, k + '.png')
    if os.path.exists(p):
        im = Image.open(p)
        if im.width > 1800:
            im = im.resize((1800, int(im.height * 1800 / im.width)))
        ims.append(im)
cols = 2
Wd = max(i.width for i in ims)
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
H = sum(max(x.height for x in r) for r in rows)
sheet = Image.new('RGB', (Wd * cols, H), (255, 255, 255))
y = 0
for r in rows:
    for j, im in enumerate(r):
        sheet.paste(im, (j * Wd, y))
    y += max(x.height for x in r)
sheet.save(os.path.join(OUT, mod + '_전체시안.png'))
print('sheet', sheet.size, '문제 합계', bad_total)
