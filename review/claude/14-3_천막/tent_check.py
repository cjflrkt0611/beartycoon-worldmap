"""14-3 바람 마을 천막 양식 23종 검사·그림. 실행: python -I -X utf8 tent_check.py [key...]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
import designs09, pipe09, check09, climbcheck, wind_tents
from kit import render
import schemlib as sl
for k, v in {'light_blue_wool': (58, 175, 217), 'light_blue_carpet': (58, 175, 217), 'light_blue_terracotta': (113, 108, 137), 'orange_terracotta': (161, 83, 37),
             'purple_wool': (121, 42, 172), 'orange_carpet': (230, 120, 30), 'red_carpet': (160, 39, 34), 'yellow_carpet': (248, 197, 39)}.items():
    sl.COL[k] = v
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
only = set(sys.argv[1:])
def floating(B):
    ks = list(B); mn = [min(k[i] for k in ks) for i in range(3)]; mx = [max(k[i] for k in ks) for i in range(3)]
    a = np.zeros([mx[i]-mn[i]+1 for i in range(3)], bool)
    for k in ks: a[tuple(k[i]-mn[i] for i in range(3))] = True
    lab, n = nd.label(a, nd.generate_binary_structure(3, 1))
    base = set(lab[:, :max(0, -mn[1]) + 1, :].ravel()) - {0}
    bad = []
    for c in range(1, n + 1):
        if c in base: continue
        w = np.argwhere(lab == c); p = tuple(int(v) for v in w[0] + mn)
        bad.append((len(w), p, B[p].split('[')[0]))
    return bad
res = {}; paths = []
for e in designs09.all_designs():
    if e[1] not in wind_tents.DESIGNS_BY_KEY or (only and e[1] not in only): continue
    b, rr = pipe09.build(e)
    B = dict(b.b)
    c = check09.check(B, e[1]); fl = floating(B)
    try:
        cl = climbcheck.report(B, False)
    except Exception as ex:
        cl = f'오류 {ex}'
    dim = [max(k[i] for k in B) - min(k[i] for k in B) + 1 for i in (0, 2, 1)]
    res[e[1]] = dict(제목=e[2], 크기=dim, 블록=len(B), 문문제=c.get('문문제'), 문문제예=c.get('문문제예'), 유리판=c.get('유리판'), 사다리=c.get('사다리'),
                    뜬덩어리=len(fl), 뜬예=fl[:3], 오르기=cl, 규칙=rr)
    print(e[1], json.dumps({k: v for k, v in res[e[1]].items() if k != '규칙'}, ensure_ascii=False, default=str)[:420], flush=True)
    p = os.path.join(OUT, f'{e[1]}.png'); render(B, p, e[2], a=6); paths.append(p)
json.dump(res, open(os.path.join(OUT, '검사.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
if not only:
    ims = [Image.open(p) for p in paths]
    for part in range(0, len(ims), 8):
        grp = ims[part:part + 8]
        w = max(i.width for i in grp)
        rows = [grp[i:i + 2] for i in range(0, len(grp), 2)]
        H = sum(max(i.height for i in r) + 8 for r in rows) + 40
        can = Image.new('RGB', (w * 2 + 10, H), (255, 255, 255))
        ImageDraw.Draw(can).text((10, 8), f'바람 마을 천막 양식 ({part // 8 + 1}/3) — 위에서 본 그림 위쪽 = 북, 문 = 남쪽', fill=(0, 0, 0), font=ImageFont.truetype('malgun.ttf', 22))
        y = 40
        for r in rows:
            for j, im in enumerate(r): can.paste(im, (j * (w + 10), y))
            y += max(i.height for i in r) + 8
        can.save(os.path.join(OUT, f'천막양식_모음{part // 8 + 1}.png'))
    print('모음 저장')
