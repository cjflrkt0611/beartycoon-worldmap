"""16-0 화산 쓰기 공용: 설계 목록(npz: X,Y,Z,B,A + json '열쇠')을 정본에 '전 블록 비교 후' 얹는다.
보기 = 세계를 읽어 칸마다 지금 블록과 '전'을 대조만(쓰기 0). 쓰기 = 게임 꺼짐·잠금 확인 → 리전 백업(있으면 덮지 않음) → 타일마다 같은 칸만 바꿈
→ 다시 읽어 대조 → 잠금 줄 지움 → 기록 CLI작업장/QA/16-0/<tag>_write.json."""
import sys, json, time, shutil, subprocess, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L
ROOT = hc.ROOT; WS = hc.WS
BE = ('chest', 'barrel', 'sign', 'banner', 'furnace', 'smoker', 'blast_furnace', 'hopper', 'dispenser', 'dropper', 'lectern', 'brewing_stand', 'campfire',
      'beehive', 'bee_nest', 'decorated_pot', 'chiseled_bookshelf', 'spawner', 'jukebox', 'bell', 'skull', 'head', 'shulker_box', 'command_block', 'structure_block', 'crafter', 'trial_spawner', 'vault')
def parse_key(k):
    nm = k.split('[')[0]; pr = {}
    if '[' in k: pr = dict(p.split('=') for p in k[k.index('[')+1:-1].split(','))
    return io.REG.get(nm, **pr)
def load(names):
    """여러 설계를 차례로 합친다(같은 칸이면 앞 설계의 '전'과 뒤 설계의 '후')."""
    cells = {}
    for nm in names:
        p = np.load(hc.HERE/f'{nm}.npz'); kl = json.load(open(hc.HERE/f'{nm}.json', encoding='utf8'))['열쇠']
        for x, y, z, b, a in zip(p['X'].tolist(), p['Y'].tolist(), p['Z'].tolist(), p['B'].tolist(), p['A'].tolist()):
            if (x, y, z) in cells: cells[(x, y, z)] = (cells[(x, y, z)][0], kl[a])
            else: cells[(x, y, z)] = (kl[b], kl[a])
    return cells
def tiles(cells):
    T = collections.defaultdict(list)
    for (x, y, z), ba in cells.items(): T[(x//128, z//128)].append((x, y, z, ba[0], ba[1]))
    return T
def run(tag, names, mode):
    cells = load(names); T = tiles(cells)
    regs = sorted({(x >> 9, z >> 9) for (x, y, z) in cells})
    print(f'[{tag}] 바꿀 칸 {len(cells):,}, 타일 {len(T)}, 리전 {len(regs)}: ' + ' '.join(f'r.{a}.{b}.mca' for a, b in regs))
    if mode == '쓰기':
        if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
        LOCK = ROOT/'handoff/교신/세계잠금.md'
        if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
        bk = WS/f'백업/16-0/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
        for a, b in regs:
            f_ = L.AR/f'r.{a}.{b}.mca'
            if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
        if len(list(bk.glob('*.mca'))) < len(regs): sys.exit('백업 개수 부족')
        (WS/'QA/16-0').mkdir(parents=True, exist_ok=True)
        json.dump(dict(tag=tag, 상태='쓰는 중'), open(WS/'QA/16-0'/(tag+'_write.json'), 'w', encoding='utf8'), ensure_ascii=False)
        LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 16-0 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
    stat = collections.Counter(); skipped = []; nchunk = 0; bad = 0
    try:
        for (tx, tz), lst in sorted(T.items()):
            xs = [c[0] for c in lst]; zs = [c[2] for c in lst]
            x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
            V, (RX, RZ) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
            for x, y, z, b, a in lst:
                cur = io.REG.keys[V[y+64, z-RZ, x-RX]]
                if cur == a: stat['이미 후'] += 1; continue
                if cur != b:
                    stat['전과 다름(건너뜀)'] += 1
                    if len(skipped) < 300: skipped.append((x, y, z, b, cur))
                    continue
                if any(t_ in b.split('[')[0] for t_ in BE):
                    stat['블록 엔티티(건너뜀)'] += 1; skipped.append((x, y, z, b, cur)); continue
                V[y+64, z-RZ, x-RX] = parse_key(a); stat['바꿈'] += 1
            if mode == '쓰기' and (V != V0).any():
                nchunk += L.write_box(V, V0, (RX, RZ), log=lambda *a_: None)
                V2, _ = L.read_box(x0, z0, x1, z1); bad += int((V2 != V).sum())
    finally:
        if mode == '쓰기':
            LOCK = ROOT/'handoff/교신/세계잠금.md'
            LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
    res = dict(tag=tag, 방식=mode, 설계=names, 칸=len(cells), 결과=dict(stat), 리전=[f'r.{a}.{b}.mca' for a, b in regs], 청크=nchunk,
               다시읽기불일치=bad if mode == '쓰기' else None, 건너뛴칸_보기=skipped[:50], 시각=time.strftime('%Y-%m-%d %H:%M'))
    if mode == '쓰기':
        res['백업'] = str(WS/f'백업/16-0/{tag}_전/region')
        json.dump(res, open(WS/'QA/16-0'/(tag+'_write.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    else:
        json.dump(res, open(hc.HERE/(tag+'_보기.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != '건너뛴칸_보기'}, ensure_ascii=False))
    return res
