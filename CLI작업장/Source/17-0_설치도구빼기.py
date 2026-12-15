"""17-0 정본에서 건축물 설치 도구(bt_place) 빼기(12/15 사용자 "원래 맵도 빼기"). 지우지 않고 백업 폴더로 옮긴다.
- 옮김: datapacks/bt_place, dimensions/bt_place(되돌리기 보관)  - 고침: level.dat·level.dat_old 팩 목록, scoreboard 설치 도구 점수판 5개
- 남김: data/bt_place/command_storage.dat = 설치 기록(건물 자리 목록). 지형 스크립트가 건물 보호에 읽는다. 게임에는 영향 없음
- 투어·던전 팩과 블록은 안 건드림
실행: python -I -X utf8 17-0_설치도구빼기.py [plan|write|restore]   restore = 백업에서 되돌림(그 뒤 level·점수판은 백업본이 됨)"""
import gzip, shutil, subprocess, sys
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
W, BK = L.AW, WS/'백업/17-0/설치도구_전'
DIRS = ['datapacks/bt_place', 'dimensions/bt_place']
FILES = ['level.dat', 'level.dat_old', 'data/minecraft/scoreboard.dat', 'data/bt_place/command_storage.dat']
OBJ = {'bt_p', 'bt_use', 'bt_left', 'bt_pt', 'bt_id'}
cnt = lambda d: sum(p.is_file() for p in d.rglob('*'))
if MODE != 'plan' and b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
if MODE == 'restore':
    for d in DIRS: assert not (W/d).exists(), d; shutil.move(BK/d, W/d)
    for f in FILES[:3]: shutil.copy2(BK/f, W/f)
    sys.exit('되돌림')
for pk in (W/'datapacks').iterdir():
    if pk.name != 'bt_place':
        for p in pk.rglob('*'):
            if p.is_file() and b'bt_place' in p.read_bytes(): print('다른 팩이 부름!', p.relative_to(W))
new = {}
for f in FILES[:3]:
    nm, r = io.parse(gzip.decompress((W/f).read_bytes()))
    if 'level' in f:
        dp = r['Data'][1]['DataPacks'][1]
        for k in ('Enabled', 'Disabled'):
            et, a = dp[k][1]; b = [x for x in a if x != 'file/bt_place']; dp[k] = (9, (et if b else 0, b)); print(f, k, b)
    else:
        d = r['data'][1]
        for k, key in (('PlayerScores', 'Objective'), ('Objectives', 'Name')):
            et, a = d[k][1]; b = [e for e in a if e[key][1] not in OBJ]; d[k] = (9, (et, b)); print(f, k, len(a), '→', len(b))
    new[f] = gzip.compress(io.serialize(nm, r)); io.parse(gzip.decompress(new[f]))
n = {d: cnt(W/d) for d in DIRS}; print('옮길 파일', n)
if MODE == 'write':
    assert not BK.exists(), '백업 폴더가 이미 있음'
    for f in FILES: (BK/f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(W/f, BK/f)
    for d in DIRS:
        (BK/d).parent.mkdir(parents=True, exist_ok=True); (W/d).rename(BK/d); assert cnt(BK/d) == n[d] and not (W/d).exists()
    for f, b in new.items(): (W/f).write_bytes(b)
    print('끝. 남은 팩', sorted(p.name for p in (W/'datapacks').iterdir()), '백업', BK)
