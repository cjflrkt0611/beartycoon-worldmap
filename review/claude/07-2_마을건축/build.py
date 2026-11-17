"""마을 건축물 만들기·검사·그림. 실행: python -I build.py <26.2.jar> <props.json> volcano|steampunk [이름...]"""
import importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import read_schem, validate, render  # noqa: E402

jar, props, mod = sys.argv[1], sys.argv[2], sys.argv[3]
only = set(sys.argv[4:])
m = importlib.import_module(mod)
OUT = os.path.join(HERE, 'out', mod)
os.makedirs(OUT, exist_ok=True)
rp = os.path.join(OUT, '검사.json')
report = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else {}
for key, title, fn in m.DESIGNS:
    if only and key not in only:
        continue
    b = fn()
    for k_, v_ in list(b.b.items()):  # 축이 필요한 블록에 기본 축
        if '[' not in v_ and (v_ in ('basalt', 'polished_basalt', 'hay_block', 'bone_block') or v_.endswith(('_log', '_wood', '_stem'))):
            b.b[k_] = v_ + '[axis=y]'
    fl = b.floating()
    errs = validate(list(b.b.values()), jar, props)
    path = os.path.join(OUT, key + '.schem')
    W, H, L, npal = b.save_schem(path)
    same = read_schem(path) == b.b
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    render(b.b, os.path.join(OUT, key + '.png'), title, a=10 if max(W, L) > 24 else 13)
    report[key] = {'제목': title, '크기(가로X·높이·세로Z)': [W, H, L], '땅위높이': y1 + 1, '땅속깊이': -y0,
                   '블록수': len(b.b), '뜬블록수': len(fl), '뜬블록': fl[:8], '이름속성오류': errs, '왕복일치': same}
    print(key, [W, H, L], '블록', len(b.b), '뜬', len(fl), fl[:4], '오류', len(errs), '왕복', same)
    for e in errs[:6]:
        print('   ', e)
json.dump(report, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# 한 장 모음
from PIL import Image
ims = [Image.open(os.path.join(OUT, k + '.png')) for k, _, _ in m.DESIGNS if os.path.exists(os.path.join(OUT, k + '.png'))]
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
print('sheet', sheet.size)
