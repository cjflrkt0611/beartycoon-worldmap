"""12-16 자기 검사 + 전후 그림. python -I -X utf8 qa16.py key... → 검사16.json, review/claude/07-2_마을건축/out/12-16_사다리/<key>_전후.png, <key>_사다리단면.png"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import reach16 as RC
from reach16 import *  # noqa
import check09, climbcheck, passcheck as PC
import render09
from schemlib import Build
from PIL import Image, ImageDraw, ImageFont
BK = os.path.join(os.path.dirname(os.path.dirname(H)), '백업', '12-16', '설계도_직전')
PD = os.path.join(ROOT, 'review', 'claude', '07-2_마을건축', 'out', '12-16_사다리')
os.makedirs(PD, exist_ok=True)
schemlib.COL.update({'spruce_planks': (114, 84, 48), 'dark_oak_planks': (66, 44, 26), 'oak_planks': (162, 130, 78), 'ladder': (230, 190, 60)})
JB = jar_blocks()
res = {}
F = ImageFont.truetype(FONT, 14)


def section(B, x, zr, yr, s=12, mark=()):
    im = Image.new('RGB', ((zr[1] - zr[0] + 1) * s, (yr[1] - yr[0] + 1) * s), (236, 240, 244))
    d = ImageDraw.Draw(im)
    for y in range(yr[0], yr[1] + 1):
        for z in range(zr[0], zr[1] + 1):
            v = B.get((x, y, z))
            if v is None:
                continue
            n = E.nm(v)
            c = (230, 190, 60) if n == 'ladder' else schemlib.color(n)
            px, py = (z - zr[0]) * s, (yr[1] - y) * s
            d.rectangle([px, py, px + s - 1, py + s - 1], fill=c, outline=(200, 30, 30) if (x, y, z) in mark else tuple(int(t * 0.7) for t in c), width=2 if (x, y, z) in mark else 1)
    return im


for k in sys.argv[1:]:
    cur = os.path.join(SCH, k + '.schem'); bk = os.path.join(BK, k + '.schem')
    S = Schem(cur); B = S.blocks(); A = Schem(bk).blocks()
    d = diff(A, B)
    r = {'바뀐 칸': len(d), '자리': [[list(p), a, c] for p, a, c in d], '이름·기준점 같음': S.name == Schem(bk).name and S.off == Schem(bk).off,
         '왕복': schemlib.read_schem(cur) == B, 'jar에 없는 이름': sorted({v.split('[')[0] for v in B.values()} - JB)}
    for lab, BB in (('전', A), ('후', B)):
        c = check09.check(dict(BB), k[3:])
        cr = climbcheck.report(BB, rooms_too=len(BB) <= 60000)
        bb = Build('c', 1); bb.b = BB
        a = RC.analyse(BB)
        r[lab] = {'문문제': c.get('문문제'), '사다리(기존 검사)': c.get('사다리'), '비대칭면': c.get('비대칭면'), '뜬블록': len(bb.floating()), '반칸틈': c.get('반칸틈'),
                  '오르기(기존 검사)': [len(cr['못닿는방']), len(cr['사다리']), len(cr['계단'])], '엄격 탐색 닿는 최고 설 자리': a['닿는 가장 높은 설 자리'],
                  '엄격 탐색 못 닿는 바닥': a['못 닿는 바닥'], '꼭대기 끊긴 사다리': [l['자리'] for l in a['사다리'] if l['길이'] >= 3 and not l['꼭대기에서 나갈 자리']]}
    res[k] = r
    render09.elev_sheet(B, os.path.join(PD, k + '_전후.png'), f'{k}  {S.name}  (위 = 전, 아래 = 후)', before=A)
    new = [p for p, a, c in d]
    xs = sorted({p[0] for p in new}); x = xs[0]
    ys = [p[1] for p in new]; zs = [p[2] for p in new]
    zr = (min(zs) - 6, max(zs) + 6); yr = (min(ys) - 6, max(ys) + 5)
    a_im = section(A, x, zr, yr); b_im = section(B, x, zr, yr, mark=set(new))
    im = Image.new('RGB', (a_im.width + b_im.width + 30, a_im.height + 30), (252, 252, 252))
    dr = ImageDraw.Draw(im)
    dr.text((6, 4), f'{k}  x={x} 단면(남북 방향), 왼쪽 = 전, 오른쪽 = 후 · 노랑 = 사다리 · 빨간 테 = 바뀐 칸', fill=(20, 20, 20), font=F)
    im.paste(a_im, (6, 26)); im.paste(b_im, (a_im.width + 20, 26))
    im.save(os.path.join(PD, k + '_사다리단면.png'))
    print(k, json.dumps({a: v for a, v in r.items() if a != '자리'}, ensure_ascii=False, default=str)[:900], flush=True)
old = json.load(open(os.path.join(H, '검사16.json'), encoding='utf-8')) if os.path.exists(os.path.join(H, '검사16.json')) else {}
old.update(res)
json.dump(old, open(os.path.join(H, '검사16.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
