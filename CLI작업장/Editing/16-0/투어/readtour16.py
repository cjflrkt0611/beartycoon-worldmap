"""16-0 투어 결과 읽기 (review/claude/게임확인_투어/readtour10.py 꼴): 정본 세계 scoreboard.dat 의 bt16_v + 게임 로그 채팅 + 보물 상자 상태.
읽기만 한다. 게임을 닫고 실행: python -I -X utf8 readtour16.py"""
import gzip, os, sys, json, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(HERE))
import b31_io as io
import points16 as PT
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있어 읽지 않음(닫은 뒤 다시)')
W = Path(os.environ['APPDATA'])/'.minecraft'/'saves'/'BearTycoon_W07_건축배치'
pts = json.load(open(HERE/'tour16_points.json', encoding='utf-8'))
v = {}; flags = {}
p = W/'data'/'scoreboard.dat'
if not p.exists(): p = W/'data'/'minecraft'/'scoreboard.dat'
if p.exists():
    _, r = io.parse(gzip.decompress(p.read_bytes()))
    def find(o):
        if isinstance(o, dict):
            for k, val in o.items():
                if k == 'PlayerScores': return val
                x = find(val[1] if isinstance(val, tuple) else val)
                if x is not None: return x
        return None
    ps = find(r)
    for e in (ps[1][1] if ps else []):
        e = {k: val[1] for k, val in e.items()}
        sc = e.get('Score', 0)   # 0 점은 Score 키가 빠져 저장됨
        sc = int.from_bytes(sc, 'big', signed=True) if isinstance(sc, bytes) else sc
        if e.get('Objective') == 'bt16_v': v[e['Name']] = sc
        if e.get('Objective') == 'bt16_n': flags[e['Name']] = sc
else:
    print('scoreboard.dat 없음:', p)
n_ok = sum(1 for s in v.values() if s == 1); n_bad = sum(1 for s in v.values() if s == 2)
print(f'── 결과: ✔ {n_ok} / ✘ {n_bad} / · {len(pts) - n_ok - n_bad} (전체 {len(pts)}) ──')
for pid, num, title, star in pts:
    s = v.get(pid); print(f"{'✔' if s == 1 else '✘' if s == 2 else '·'} {num}{'★' if star else ''} {title}")

print('--- 보물 상자 ---')
for key, (x, y, z, st) in PT.CHESTS.items():
    f = W/'dimensions'/'minecraft'/'overworld'/'region'/f'r.{x >> 9}.{z >> 9}.mca'
    raw = f.read_bytes(); pl = io.payload(raw, ((z % 512) // 16)*32 + (x % 512) // 16)
    found = None
    if pl:
        _, root = io.parse(pl)
        for e in (root['block_entities'][1][1] if 'block_entities' in root else []):
            if (io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')) == (x, y, z): found = e
    if found is None: print(f'{key} ({x} {y} {z}): 블록 엔티티 없음 → 보물 목록 아직 안 붙음 (데이터팩 #loot 표시 {flags.get("#loot_" + key.lower())})')
    else:
        lt = found['LootTable'][1] if 'LootTable' in found else None
        items = len(found['Items'][1][1]) if 'Items' in found else 0
        print(f'{key} ({x} {y} {z}): id {found["id"][1]} · LootTable {lt} · 든 물건 {items}칸 (LootTable 이 없고 물건이 있으면 이미 열어 채워진 것)')

logs = [Path(os.environ['APPDATA'])/'.minecraft'/d/'logs'/'latest.log' for d in ('shader-instance-26.2', '')]
logs = [q for q in logs if q.exists()]
if logs:
    log = max(logs, key=os.path.getmtime)
    print('--- 채팅 ---', log)
    for l in open(log, encoding='utf-8', errors='replace'):
        if '[CHAT]' in l and ('<' in l or '[투어]' in l): print(l.strip())
