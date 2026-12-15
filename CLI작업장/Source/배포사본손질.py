"""배포 사본용 손질(배포압축.py가 사본에만 부른다. 정본은 읽기만).
python -I -X utf8 배포사본손질.py <종류> <사본 파일>
- storage   : 설치 기록의 되돌리기 보관 번호(slot)를 뺌 → 설치 도구가 "보관본이 없어 못 되돌립니다"로 막음(undo 차원 리전을 배포에서 빼므로)
- scoreboard: '#'으로 시작하지 않는 점수(제작자 닉네임)를 뺌
- level     : 켜진/꺼진 데이터팩 목록에서 제작자 검수용 팩(bt_tour16)을 뺌"""
import gzip, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import b31_io as io
kind, f = sys.argv[1], Path(sys.argv[2])
name, root = io.parse(gzip.decompress(f.read_bytes()))
n = 0
if kind == 'storage':
    for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]: n += e.pop('slot', None) is not None
elif kind == 'scoreboard':
    d = root['data'][1]
    if 'PlayerScores' in d:
        et, a = d['PlayerScores'][1]; b = [e for e in a if str(e['Name'][1]).startswith('#')]; n = len(a) - len(b); d['PlayerScores'] = (9, (et, b))
elif kind == 'level':
    dp = root['Data'][1]['DataPacks'][1]
    for k in ('Enabled', 'Disabled'):
        et, a = dp[k][1]; b = [x for x in a if x != 'file/bt_tour16']; n += len(a) - len(b); dp[k] = (9, (et if b else 0, b))
f.write_bytes(gzip.compress(io.serialize(name, root)))
io.parse(gzip.decompress(f.read_bytes()))
print('손질', kind, '뺀 것', n)
