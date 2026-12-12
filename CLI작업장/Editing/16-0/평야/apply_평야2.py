# -*- coding: utf-8 -*-
"""16-0 평야 12절(덩어리 1c·4) 쓰기. 정본 쓰기는 주 세션이 게임을 끈 뒤에만.
python -I -X utf8 apply_평야2.py 보기|쓰기|작업장보기 1c|4 [리전 예: r.4.7 | 모두]
 - 먼저 d5_칸.py <덩어리> 정본 으로 칸_<덩어리>.npz 를 만든다(그때 정본에서 '전'을 읽음). 그 파일이 없으면 멈춤.
 - 리전 하나씩 쓰면 tag = 16-0_평야_<덩어리>_<리전>, 백업·기록도 리전마다 따로. '모두'는 tag 16-0_평야_<덩어리>.
 - 리전 경계를 넘는 나무가 있으므로 나눠 쓰더라도 같은 덩어리 리전은 한 자리에서 이어서 모두 쓴다.
 - 쓰기 규칙은 _쓰기공용.py(게임 꺼짐·잠금·백업·지금=전 인 칸만·다시 읽기). 작업장보기 = 작업장 옛 월드로 칸 형식만 시험(쓰기 없음)."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w); io, L = w.io, w.L
mode, BL_ = sys.argv[1], sys.argv[2]; R = sys.argv[3] if len(sys.argv) > 3 else '모두'; assert mode in ('보기', '쓰기', '작업장보기') and BL_ in ('1c', '4')
TEST = mode == '작업장보기'; f = HERE/(f'칸작업장_{BL_}.npz' if TEST else f'칸_{BL_}.npz')
if not f.exists(): sys.exit(f'{f.name} 없음 → 게임을 끄고 d5_칸.py {BL_} 정본 을 먼저')
if not TEST and w.game_on(): sys.exit('게임이 켜져 있어 정본을 열지 않음')
d = np.load(f); assert str(d['읽은곳']) == ('작업장' if TEST else '정본'); x, y, z = d['x'].astype(int), d['y'].astype(int), d['z'].astype(int); pal = [str(p) for p in d['pal']]
q = np.load(HERE/f'잠금_{BL_}.npz'); ox, oz = [int(v) for v in q['origin']]; s = np.load(HERE/f'설계_{BL_}.npz')
assert len(np.unique((x*8192+z)*512+y+64)) == len(x), '같은 칸 두 번'
assert not any('birch' in pal[i] for i in np.unique(d['후'])), '자작 금지'
assert y.min() >= 55 and y.max() <= 115, ('높이 밖', y.min(), y.max())
assert not s['PROT'][z-oz, x-ox].any(), '지킬 곳(물·나무·길·마을·16-0에서 쓴 칸·흙길 흔적)에 닿음'
assert not ((x >= 1271) & (x <= 1350) & (z >= 2791) & (z <= 2854)).any(), '엘프 폭포'
if TEST: BX = [[e['box'][k] for k in ('x1', 'z1', 'x2', 'z2')] for e in json.load(open(HERE.parent/'길지우기/설치기록.json', encoding='utf8'))]
else:
    _, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes())); BX = [[io.gint(e['box'][1], k) for k in ('x1', 'z1', 'x2', 'z2')] for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]]
hit = sum(int(((x >= min(b[0], b[2])-8) & (x <= max(b[0], b[2])+8) & (z >= min(b[1], b[3])-8) & (z <= max(b[1], b[3])+8)).sum()) for b in BX); print('설치 상자(둘레 8) 칸', hit, '/ 상자', len(BX))
if hit: sys.exit('설치 건물 둘레에 닿는 칸이 있어 멈춤')
k = np.ones(len(x), bool)
if R != '모두': a, b = [int(v) for v in R.replace('.mca', '').split('.')[1:]]; k = ((x >> 9) == a) & ((z >> 9) == b); assert k.any(), '그 리전에 칸 없음'
if TEST: L.AR = next(p.parent for p in (w.WS/'월드/BearTycoon_W07_6000').rglob('r.2.7.mca') if p.parent.name == 'region')
cells = [dict(x=int(i), y=int(j), z=int(l), 전=pal[m], 후=pal[n]) for i, j, l, m, n in zip(x[k], y[k], z[k], d['전'][k], d['후'][k])]
w.apply(cells, ('시험_' if TEST else '')+f'16-0_평야_{BL_}'+('' if R == '모두' else '_'+R.replace('.mca', '')), '보기' if TEST else mode)
