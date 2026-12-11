"""16-0 섬나무 쓰기 스크립트. python -I -X utf8 apply_섬나무.py <아칼라|멜레멜레|포니> 보기|쓰기
칸 목록 <섬>_칸.json (x,y,z,전,후) 을 나무섬흙/_쓰기공용.py 의 apply 로 넘긴다(tag 16-0_섬나무_<섬>).
보기 = 정본을 읽어 '지금 = 전' 대조만(세계·백업·잠금 손대지 않음) → 이 폴더 16-0_섬나무_<섬>_보기.json
쓰기 = 게임 꺼짐·다른 잠금 없음 확인 → 백업 CLI작업장/백업/16-0/<tag>_전/region(있으면 덮지 않음) → 잠금 줄 → 전 블록 다르면 건너뛰고 셈 → 다시 읽어 대조
      → 잠금 줄 지움 → 기록 CLI작업장/QA/16-0/<tag>_write.json. 쓰기는 주 세션이 돌린다."""
import sys, json, pathlib, importlib.util
HERE = pathlib.Path(__file__).parent
nm, mode = sys.argv[1], sys.argv[2]; assert mode in ('보기', '쓰기') and nm in ('아칼라', '멜레멜레', '포니')
spec = importlib.util.spec_from_file_location('w', HERE.parent/'나무섬흙/_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
w.HERE = HERE
if w.game_on(): sys.exit('게임이 켜져 있어 읽지도 쓰지도 않음')
cells = json.load(open(HERE/f'{nm}_칸.json', encoding='utf8'))
w.apply(cells, f'16-0_섬나무_{nm}', mode)
