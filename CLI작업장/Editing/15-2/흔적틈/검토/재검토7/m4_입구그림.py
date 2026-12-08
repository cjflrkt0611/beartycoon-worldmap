"""재검토7(읽기만): 7판 굴 입구 앞(틈 바닥 10칸 뒤 눈높이)과 입구 위 테두리 옆에서 본 그림, 6판 같은 자리와 나란히. 지느러미 후보 둘레 높이 찍기.
python -I -X utf8 m4_입구그림.py → 입구_틈{1,2,3}.png, m4.json"""
import sys, json, math
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import importlib.util
sp = importlib.util.spec_from_file_location('m2', str(HERE / 'm2_눈높이.py'))
src = (HERE / 'm2_눈높이.py').read_text(encoding='utf8').split('for k in range(3):')[0]   # 정의 부분만
G = {'__file__': str(HERE / 'm2_눈높이.py'), '__name__': 'm2def'}; exec(compile(src, 'm2def', 'exec'), G)
view, PL, AF, F, Wd, Hd = G['view'], G['PL'], G['AF'], G['F'], G['Wd'], G['Hd']
res = {}
for k in range(3):
    c7 = PL['7']['틈'][k]; a = math.radians(c7['각']); ax = (math.cos(a), math.sin(a)); pe = (-ax[1], ax[0])
    rcx, rcy, rcz = c7['방중심']; fl = c7['바닥최저']
    # 입구 = 방 가운데에서 축 반대로 약 5칸
    px, pz = rcx - ax[0] * 5, rcz - ax[1] * 5
    VIEWS = [('틈 바닥 입구 12칸 앞 눈높이', px - ax[0] * 12, pz - ax[1] * 12, px, fl + 3, pz, 0.0),
             ('입구 옆 테두리(축 옆 12칸)에서 입구 위 면', px - ax[0] * 4 + pe[0] * 12, pz - ax[1] * 4 + pe[1] * 12, px, fl + 5, pz, 1.0),
             ('방 지붕 위에서 입구 쪽 내려다봄', rcx + ax[0] * 3, rcz + ax[1] * 3, px - ax[0] * 8, fl + 2, pz - ax[1] * 8, 1.0)]
    rows = []
    for tag, cx, cz, tx, ty, tz, lift in VIEWS:
        pair = []; cyv = None
        for v in ('6', '7'):
            im, cyv2 = view(v, int(round(cx)), int(round(cz)), tx, ty, tz, None, lift)
            if v == '7': cyv = cyv2
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 360, 22), fill=(0, 0, 0)); d.text((4, 2), f'{v}판 · {tag}', fill=(255, 255, 255), font=F(13)); pair.append(im)
        rows.append((pair, f'카메라(7판) /tp {int(round(cx))} {int(cyv - 1.62)} {int(round(cz))} → 보는 곳 {int(tx)} {int(ty)} {int(tz)}'))
        print(k + 1, tag, flush=True)
    cv = Image.new('RGB', (2 * Wd + 10, len(rows) * (Hd + 24) + 30), (255, 255, 255)); dc = ImageDraw.Draw(cv)
    dc.text((4, 4), f"{c7['이름']} 굴 입구(왼쪽 6판 / 오른쪽 7판, 카메라 높이는 판마다 그 자리 지면)", fill=(0, 0, 0), font=F(14))
    for i, (pair, cap) in enumerate(rows):
        y = 30 + i * (Hd + 24); dc.text((4, y), cap, fill=(0, 0, 0), font=F(12))
        for j, im in enumerate(pair): cv.paste(im, (j * (Wd + 10), y + 20))
    cv.save(HERE / f'입구_틈{k + 1}.png')
# 지느러미 후보 둘레 높이(7판 후)
FINS = [(1867, 2425), (1853, 2438), (1858, 2443), (1858, 2448), (2315, 2678), (2318, 2680), (1725, 2113), (1727, 2114)]
NONSOL = G.get('NONSOL') or set()
import importlib
m1 = (HERE / 'm1_틈재기.py').read_text(encoding='utf8'); NS = eval(m1.split('NONSOL = ')[1].split('\nRUB')[0])
nm = lambda s: s.split('[')[0].split(':')[-1]
for (X, Z) in FINS:
    _, A2, K2 = AF['7'].crop(X - 3, Z - 3, X + 3, Z + 3, 40, 115); _, A1, K1 = AF['7'].crop(X - 3, Z - 3, X + 3, Z + 3, 40, 115, with_trace=False)
    s2 = ~np.isin(np.array([nm(q) for q in K2]), list(NS))[A2]; s1 = ~np.isin(np.array([nm(q) for q in K1]), list(NS))[A1]
    t2 = np.where(s2.any(0), s2.shape[0] - 1 - np.argmax(s2[::-1], 0), 0) + 40; t1 = np.where(s1.any(0), s1.shape[0] - 1 - np.argmax(s1[::-1], 0), 0) + 40
    cov = ((s1 & ~s2) & (np.flip(np.cumsum(np.flip(s2, 0), 0), 0) - s2 > 0)).any(0)
    res[f'{X},{Z}'] = dict(후지면=t2.tolist(), 전지면=t1.tolist(), 덮인열=cov.astype(int).tolist())
json.dump(res, open(HERE / 'm4.json', 'w', encoding='utf8'), ensure_ascii=False)
for kk, v in res.items(): print(kk, '후', v['후지면'][2:5], '전', v['전지면'][3], '덮', v['덮인열'][2:5])
