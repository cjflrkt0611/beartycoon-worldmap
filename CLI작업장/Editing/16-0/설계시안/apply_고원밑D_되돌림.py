"""16-0 고원 밑 D 거미줄 그늘 골 걷기(사용자 투어 12/11 '없애자').
python -I -X utf8 apply_고원밑D_되돌림.py 보기|쓰기
 - 고원밑D_칸.json 의 칸마다 전/후를 바꿔(지금 = D 쓴 뒤 블록이어야 함) D 쓰기 전 블록으로 되돌림
 - 쓰기 규칙은 _쓰기공용.py(게임 꺼짐·잠금 줄 16-0_고원밑D_되돌림·백업·칸마다 지금=전일 때만·다시 읽기·기록)
 - D 고치 방 상자 블록 엔티티(투어가 보물 목록을 붙임)는 상자 칸이 공기 등으로 바뀌면서 함께 지워짐"""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'고원밑D_칸.json', encoding='utf8'))['칸']
rev = [dict(x=c['x'], y=c['y'], z=c['z'], 전=c['후'], 후=c['전'], 왜='D 걷기') for c in cells if c['전'] != c['후']]
w.apply(rev, '16-0_고원밑D_되돌림', mode)
