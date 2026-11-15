"""05-0A 보고용 요약(읽기만): 지역별 바이옴 전후 주요 구성 + 몹·풀색·잎색·물색·음악·날씨 변화표(26.2 바이옴 json),
변경리전(시험)·예상변경리전(전면 적용 시). 출력: QA/05-0A_요약.json, Editing/05-0A_변화표.md, 산출물/05-0A_변경리전.txt, 산출물/05-0A_예상변경리전.txt"""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from b50_공통 import *
D = json.loads((QA/'05-0A_바이옴설계.json').read_text(encoding='utf8'))
Z = np.load(ED/'05-0A_바이옴설계.npz'); cur = Z['cur']; new = Z['new']; BN = list(Z['names'])
S, names, _ = load_read(); g = S['g']; fl = S['fl']
MUS = {None: '일반 지상 음악', 'minecraft:music.overworld.meadow': '초원(meadow)', 'minecraft:music.overworld.forest': '숲', 'minecraft:music.overworld.badlands': '악지',
       'minecraft:music.overworld.desert': '사막', 'minecraft:music.overworld.snowy_slopes': '눈 비탈', 'minecraft:music.overworld.frozen_peaks': '얼어붙은 봉우리',
       'minecraft:music.overworld.grove': '숲속 빈터(grove)', 'minecraft:music.overworld.cherry_grove': '벚꽃', 'minecraft:music.overworld.flower_forest': '꽃숲',
       'minecraft:music.overworld.stony_peaks': '돌 봉우리', 'minecraft:music.overworld.swamp': '늪', 'minecraft:music.overworld.jungle': '정글', 'minecraft:music.game': '일반 지상 음악'}
def info(b):
    i = BINFO.get(b, {}); m = i.get('음악'); m = m if isinstance(m, str) else None
    w = '없음' if not i.get('강수') else ('눈' if i.get('기온', 1) < 0.15 else '비(높은 곳 눈)' if i.get('기온', 1) < 0.95 and b in ('taiga', 'windswept_hills', 'windswept_forest', 'grove', 'stony_shore', 'old_growth_spruce_taiga') else '비')
    return dict(동물=i.get('몹', {}).get('creature', []), 풀색=i.get('풀색') or '기본(기온·습도)', 잎색=i.get('잎색') or '기본', 물색=i.get('물색'), 음악=MUS.get(m, m), 날씨=w)
rows = []
for r, v in D['지역별'].items():
    before = list(v['전'].items())[:3]; after = list(v['후'].items())[:4]
    nb = set(v['후']) - set(v['전'])
    eff = []
    for b in [k for k in v['후'] if v['후'][k] >= 3 and k not in v['전']]:
        i = info(b); eff.append(f"{b}: 동물 {', '.join(i['동물']) or '없음'} / 풀 {i['풀색']} / 잎 {i['잎색']} / 음악 {i['음악']} / 날씨 {i['날씨']}")
    rows.append(dict(지역=r, 전=before, 후=after, 바뀐칸비율=v['바뀐칸비율'], 새바이옴효과=eff))
md = ['| 지역 | 지금(상위) | 설계(상위) | 바뀐 칸 | 새로 들어오는 바이옴이 바꾸는 것(26.2 바이옴 파일) |', '|---|---|---|---|---|']
for r_ in rows:
    md.append(f"| {r_['지역']} | {', '.join(f'{a} {b}%' for a, b in r_['전'])} | {', '.join(f'{a} {b}%' for a, b in r_['후'])} | {r_['바뀐칸비율']}% | {'<br>'.join(r_['새바이옴효과']) or '—'} |")
(ED/'05-0A_변화표.md').write_text('\n'.join(md), encoding='utf8')
# 바이옴별 효과 사전(보고서 부록)
used = sorted(set(BN[i] for i in np.unique(new)) | set(BN[i] for i in np.unique(cur)))
eff = {b: info(b) for b in used if b in BINFO}
# 예상 변경 리전
chg_cells = new != cur
CR = np.zeros((12, 12), bool)
zz, xx = np.nonzero(chg_cells); CR[(zz*4)//512, (xx*4)//512] = True
land = (g > -64) & (fl <= g)
LR = np.zeros((12, 12), bool)
for rz in range(12):
    for rx in range(12):
        if land[rz*512:rz*512+512, rx*512:rx*512+512].sum() > 2000: LR[rz, rx] = True
exp = sorted({f'r.{rx}.{rz}.mca' for rz in range(12) for rx in range(12) if CR[rz, rx] or LR[rz, rx]}, key=lambda s: tuple(map(int, s.split('.')[1:3])))
(WS/'산출물/05-0A_예상변경리전.txt').write_text('\n'.join(exp)+'\n', encoding='utf8')
J = json.loads((QA/'05-0A_검수.json').read_text(encoding='utf8'))
(WS/'산출물/05-0A_변경리전.txt').write_text('\n'.join(sorted(J['리전']['바뀐리전'], key=lambda s: tuple(map(int, s.split('.')[1:3]))))+'\n', encoding='utf8')
import time
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
mt = {r: time.strftime('%H:%M:%S', time.localtime((REGION/r).stat().st_mtime)) for r in J['리전']['바뀐리전']}
(QA/'05-0A_요약.json').write_text(json.dumps(dict(바이옴효과=eff, 지역표=rows, 예상변경리전=exp, 예상_바이옴바뀌는리전=int(CR.sum()), 예상_지면리전=int(LR.sum()), 변경리전_시각=mt), ensure_ascii=False, indent=1), encoding='utf8')
print(len(exp), int(CR.sum()), int(LR.sum()), mt)
