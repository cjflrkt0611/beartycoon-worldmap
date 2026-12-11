"""16-0 길정리 추가(흙길 큰 무리 돌길) 쓰기: python -I -X utf8 apply_흙길큰무리.py 보기|쓰기 [부분 ...]
부분: 큰무리10, 바람아래(잔디 아닌 땅 위만), 사막북서 (바뀐칸_<부분>.npz, plan_흙길큰무리.py <부분> 이 만듦)
칸마다 '전 블록'을 저장해 두었고, 쓰는 순간 지금 블록이 '전 블록'과 다르면 그 칸은 건너뛰고 센다
(앞 부분이 이미 바꾼 칸과 겹치면 뒤 부분 칸은 건너뜀 — 둑 계획은 13번 재질을 이미 넣어 둠).
쓰기: 게임 꺼짐 확인 → 세계잠금 줄 → 리전 백업(CLI작업장/백업/16-0/16-0_길정리_전/region, 있으면 덮지 않음) → 128칸 타일마다 쓰기 → 다시 읽어 대조 → 잠금 해제 → 기록 QA/16-0/16-0_길정리_write.json"""
import sys, json, time, shutil, subprocess, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
MODE = sys.argv[1] if len(sys.argv) > 1 else '보기'
if MODE not in ('보기', '쓰기'): sys.exit('보기|쓰기')
DEFAULT = ['큰무리10', '바람아래', '사막북서']
PARTS = sys.argv[2:] or DEFAULT
TAG = '16-0_흙길큰무리'
def kid(key):
    if '[' in key:
        n, p = key[:-1].split('[', 1); props = dict(kv.split('=', 1) for kv in p.split(','))
    else: n, props = key, {}
    return io.REG.get(n, **props)
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 읽지도 쓰지도 않음')
ch = []
for p in PARTS:
    f = HERE/f'바뀐칸_{p}.npz'
    if not f.exists(): sys.exit(f'없음: {f.name}')
    Q = np.load(f)
    for x, y, z, b, a in zip(Q['x'].tolist(), Q['y'].tolist(), Q['z'].tolist(), Q['before'].tolist(), Q['after'].tolist()): ch.append((p, x, y, z, b, a))
order = {p: i for i, p in enumerate(PARTS)}
tiles = collections.defaultdict(list)
for c in ch: tiles[(c[1]//128, c[3]//128)].append(c)
regs = sorted({(tx*128 >> 9, tz*128 >> 9) for tx, tz in tiles})
print('부분', PARTS, '바꿀 블록', len(ch), '타일', len(tiles), '리전', len(regs), [f'r.{a}.{b}.mca' for a, b in regs])
if MODE == '쓰기':
    LOCK = ROOT/'handoff/교신/세계잠금.md'
    if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
    bk = WS/f'백업/16-0/{TAG}_전/region'; bk.mkdir(parents=True, exist_ok=True)
    for a, b in regs:
        f_ = L.AR/f'r.{a}.{b}.mca'
        if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
    if len([1 for a, b in regs if (bk/f'r.{a}.{b}.mca').exists()]) < len(regs): sys.exit('백업 개수 부족')
    LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 16-0 | {time.strftime("%m-%d %H:%M")} | {TAG} |\n', encoding='utf8')
stat = collections.defaultdict(collections.Counter); skipped = []; bad = 0; nchunk = 0
try:
    for (tx, tz), cs in sorted(tiles.items()):
        V, o = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127); V0 = V.copy()
        for p, x, y, z, b, a in sorted(cs, key=lambda c: order[c[0]]):
            i = (y+64, z-o[1], x-o[0]); cur = io.REG.keys[V[i]]
            if cur == b: V[i] = kid(a); stat[p]['씀' if MODE == '쓰기' else '쓸수있음'] += 1
            else:
                stat[p]['건너뜀(전 블록 다름)'] += 1
                if len(skipped) < 40: skipped.append(dict(부분=p, x=x, y=y, z=z, 전=b, 지금=cur, 후=a))
        if MODE == '쓰기' and (V != V0).any():
            nchunk += L.write_box(V, V0, o, log=lambda *a_: None)
            V2, _ = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127); bad += int((V2 != V).sum())
finally:
    if MODE == '쓰기':
        LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {TAG} |' not in l)+'\n', encoding='utf8')
res = dict(모드=MODE, 부분=PARTS, 부분별={p: dict(stat[p]) for p in PARTS}, 바꿀블록=len(ch), 리전=[f'r.{a}.{b}.mca' for a, b in regs],
           건너뜀_보기=skipped[:20])
if MODE == '쓰기':
    res.update(다시읽기불일치=bad, 청크=nchunk, 백업=str(WS/f'백업/16-0/{TAG}_전/region'))
    (WS/'QA/16-0').mkdir(parents=True, exist_ok=True)
    json.dump(res, open(WS/'QA/16-0'/f'{TAG}_write.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
else:
    json.dump(res, open(HERE/'apply_흙길큰무리_보기결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != '건너뜀_보기'}, ensure_ascii=False, indent=1))
for s in skipped[:8]: print(' 건너뜀 예', s)
