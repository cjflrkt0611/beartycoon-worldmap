"""16-0 마을길 쓰기 공용. 마을별 apply_마을길_<마을>.py 가 부른다.  python -I -X utf8 apply_마을길_<마을>.py 보기|쓰기
- 바꿀 칸 목록(바꿀칸_<마을>.npz: x, y, z, 전 블록, 후 블록)을 128칸 타일로 나눠 정본에서 읽고,
  칸마다 지금 블록이 '전 블록'과 같을 때만 바꾼다(다르면 건너뛰고 셈 — 다른 작업이 먼저 바꾼 칸).
- 보기: 세계를 읽기만 하고 바꿀 칸·건너뛸 칸·리전을 센다.
- 쓰기: 게임 꺼짐 확인 → 다른 잠금 없음 확인 → 리전 백업(CLI작업장/백업/16-0/<tag>_전/region, 이미 있으면 덮지 않음)
        → 잠금 줄 → 타일마다 쓰기 → 다시 읽어 불일치 0 확인 → 잠금 줄 지움 → 기록 CLI작업장/QA/16-0/<tag>_write.json
- 블록 번호는 새 블록을 모두 등록한 뒤에만 쓴다(번호 표를 먼저 만들면 IndexError)."""
import sys, json, time, shutil, subprocess, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
import b31_io as io
HERE = Path(__file__).resolve().parent
def kid(key):
    """'minecraft:x[a=b,c=d]' → 전역 번호(없으면 등록)"""
    if key in io.REG.idx: return io.REG.idx[key]
    if '[' in key:
        nm, pr = key[:-1].split('[', 1); props = dict(p.split('=', 1) for p in pr.split(','))
    else: nm, props = key, {}
    return io.REG.get(nm, **props)
def game_on():
    return b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower()
def main(VIL):
    MODE = sys.argv[1] if len(sys.argv) > 1 else '보기'
    if MODE not in ('보기', '쓰기'): sys.exit('보기|쓰기')
    tag = f'16-0_마을길_{VIL}'
    if game_on(): sys.exit('게임(javaw.exe)이 켜져 있어 읽지도 쓰지도 않음')
    d = np.load(HERE/f'바꿀칸_{VIL}.npz'); A = d['E'].astype(np.int64); KT = [str(k) for k in d['KT']]; WHY = [str(w) for w in d['WHY']]
    ids = np.array([kid(k) for k in KT], np.int64)          # 새 블록 등록을 먼저 끝냄
    regs = sorted({(int(x) >> 9, int(z) >> 9) for x, _, z, _, _ in A})
    T = 128
    tiles = collections.defaultdict(list)
    for i, (x, y, z, b, a) in enumerate(A): tiles[(int(x)//T*T, int(z)//T*T)].append(i)
    print(f'[{tag}] {MODE}: 바꿀 칸 목록 {len(A)}, 타일 {len(tiles)}, 리전 {len(regs)} {[f"r.{a}.{b}.mca" for a, b in regs]}', flush=True)
    if MODE == '쓰기':
        LOCK = ROOT/'handoff/교신/세계잠금.md'
        if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l):
            sys.exit('다른 잠금 줄이 있어 쓰지 않음')
        bk = WS/f'백업/16-0/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
        for a, b in regs:
            f_ = L.AR/f'r.{a}.{b}.mca'
            if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
        if len([1 for a, b in regs if (bk/f'r.{a}.{b}.mca').exists()]) < len(regs): sys.exit('백업 개수 부족')
        LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 16-0 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
    done = collections.Counter(); skip = collections.Counter(); skip_pts = []; bad = 0; nchunk = 0
    try:
        for k, ((tx, tz), idx) in enumerate(sorted(tiles.items())):
            V, (ox, oz) = L.read_box(tx, tz, tx+T-1, tz+T-1); V0 = V.copy()
            for i in idx:
                x, y, z, b, a = A[i]
                cur = V[y+64, z-oz, x-ox]
                if cur != ids[b]:
                    skip[WHY[i]] += 1
                    if len(skip_pts) < 30: skip_pts.append((int(x), int(y), int(z), io.REG.keys[cur], KT[b]))
                    continue
                V[y+64, z-oz, x-ox] = ids[a]; done[WHY[i]] += 1
            if MODE == '쓰기' and (V != V0).any():
                nchunk += L.write_box(V, V0, (ox, oz), log=lambda *a_: None)
                V2, _ = L.read_box(tx, tz, tx+T-1, tz+T-1); bad += int((V2 != V).sum())
            del V, V0
            if k % 10 == 0: print(f'  타일 {k+1}/{len(tiles)}', flush=True)
    finally:
        if MODE == '쓰기':
            LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
    res = dict(마을=VIL, 방식=MODE, 바꿀칸=int(sum(done.values())), 까닭별=dict(done), 건너뜀=int(sum(skip.values())), 건너뜀까닭=dict(skip), 건너뜀보기=skip_pts[:10],
               리전=[f'r.{a}.{b}.mca' for a, b in regs])
    if MODE == '쓰기':
        res.update(다시읽기불일치=bad, 쓴청크=nchunk, 백업=str(WS/f'백업/16-0/{tag}_전/region'))
        (WS/'QA/16-0').mkdir(parents=True, exist_ok=True)
        json.dump(res, open(WS/'QA/16-0'/(tag+'_write.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    else:
        json.dump(res, open(HERE/f'보기_{VIL}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))
