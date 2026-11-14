"""03-2B3 사전 조사(읽기만): 판독 파일·마스크 키, 도메인 크기, 바람 진입로 복구 범위, 사막 재질·식물 이름.
실행: python -I Source/03-2B3_조사.py"""
import sys, json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ROOT = WS.parent; ED = WS/'Editing'; QA = WS/'QA'
import numpy as np
for f in ('03-2B2_저장후판독.npz', '04-1A_복구.npz', '04-1A_판독.npz', '03-2A_진단.npz', '03-2A_측정.npz', '03-2B2_설계.npz'):
    p = ED/f
    if p.exists():
        z = np.load(p)
        print(f, {k: (z[k].shape, str(z[k].dtype)) for k in z.files})
    else:
        print(f, '없음')
j = json.loads((QA/'04-1A_복구.json').read_text(encoding='utf8'))
print('복구json keys', list(j.keys())[:40])
for k, v in j.items():
    s = json.dumps(v, ensure_ascii=False)
    print(' ', k, s[:400])
M = np.load(ED/'03-2A_측정.npz'); pair = M['pair']; own = M['own']
wz = np.load(ROOT/'통합월드_W07/Editing/01_W구역_W05.npz')['mask']
for nm, m in (('W6', wz == 6), ('W8', wz == 8), ('306', (wz == 11) & (pair == 306)), ('507', (wz == 11) & (pair == 507)), ('607', (wz == 11) & (pair == 607))):
    zz, xx = np.nonzero(m)
    regs = sorted({f'r.{a}.{b}' for a, b in set(zip((xx//512).tolist(), (zz//512).tolist()))})
    print(nm, int(m.sum()), 'X', int(xx.min()), int(xx.max()), 'Z', int(zz.min()), int(zz.max()), regs)
names = json.loads((ED/'03-2B2_저장후_블록이름.json').read_text(encoding='utf8'))
bn = json.loads((ED/'03-2B2_저장후_바이옴이름.json').read_text(encoding='utf8'))
print('사막 관련 블록', [n for n in names if any(k in n for k in ('terracotta', 'sand', 'dry', 'dead', 'cactus'))])
print('바이옴', bn)
