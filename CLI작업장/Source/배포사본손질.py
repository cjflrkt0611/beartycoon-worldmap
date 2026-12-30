"""배포 사본용 손질(배포압축.py가 사본에만 부른다. 정본은 읽기만).
python -I -X utf8 배포사본손질.py <종류> <사본 파일>
- scoreboard: '#'으로 시작하지 않는 점수(제작자 닉네임)와 설치 도구·투어의 점수판을 뺌(던전 점수판은 둠)
- level     : 켜진/꺼진 데이터팩 목록에서 제작자 검수용 팩(bt_tour16)과 설치 도구(bt_place)를 뺌"""
import gzip, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import b31_io as io
kind, f = sys.argv[1], Path(sys.argv[2])
name, root = io.parse(gzip.decompress(f.read_bytes()))
n = 0
OBJ = {'bt_p', 'bt_use', 'bt_left', 'bt_pt', 'bt_id', 'bt16_t', 'bt16_i', 'bt16_m', 'bt16_c', 'bt16_v', 'bt16_n', 'bt_npc'}
if kind == 'scoreboard':
    d = root['data'][1]
    if 'PlayerScores' in d:
        et, a = d['PlayerScores'][1]; b = [e for e in a if str(e['Name'][1]).startswith('#') and e['Objective'][1] not in OBJ]; n = len(a) - len(b); d['PlayerScores'] = (9, (et, b))
    et, a = d['Objectives'][1]; b = [e for e in a if e['Name'][1] not in OBJ]; n += len(a) - len(b); d['Objectives'] = (9, (et, b))
elif kind == 'level':
    dp = root['Data'][1]['DataPacks'][1]
    for k in ('Enabled', 'Disabled'):
        et, a = dp[k][1]; b = [x for x in a if x not in ('file/bt_tour16', 'file/bt_place', 'file/bt_npc')]; n += len(a) - len(b); dp[k] = (9, (et if b else 0, b))
f.write_bytes(gzip.compress(io.serialize(name, root)))
io.parse(gzip.decompress(f.read_bytes()))
print('손질', kind, '뺀 것', n)
