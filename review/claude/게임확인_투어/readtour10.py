"""투어 결과 읽기: 취합본 세계 scoreboard.dat의 bt_v + latest.log 채팅"""
import gzip, os, sys, json, re
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); sys.path.insert(0, os.path.join(B, 'CLI작업장', 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(os.environ['APPDATA'], '.minecraft', 'saves', 'BearTycoon_W07_취합본_검토')
pts = json.load(open(os.path.join(D, 'tour10_points.json'), encoding='utf-8'))
v = {}
p = os.path.join(W, 'data', 'scoreboard.dat')
if not os.path.exists(p): p = os.path.join(W, 'data', 'minecraft', 'scoreboard.dat')
if os.path.exists(p):
    _, r = io.parse(gzip.decompress(open(p, 'rb').read()))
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
        if e.get('Objective') == 'bt_v': v[e['Name']] = int.from_bytes(e['Score'], 'big', signed=True) if isinstance(e['Score'], bytes) else e['Score']
for pid, num, title, star in pts:
    s = v.get(pid); print(f"{'✔' if s == 1 else '✘' if s == 2 else '·'} {num}{'★' if star else ''} {title}")
logs = [os.path.join(os.environ['APPDATA'], '.minecraft', d, 'logs', 'latest.log') for d in ('shader-instance-26.2', '')]
log = max((p for p in logs if os.path.exists(p)), key=os.path.getmtime)
print('--- 채팅 ---')
for l in open(log, encoding='utf-8', errors='replace'):
    if '[CHAT]' in l and '<' in l: print(l.strip())
