"""16-0 던전새 2호 기계 무덤 정본 쓰기(주 세션만): python -I -X utf8 apply_던전새2.py 보기|쓰기
칸: 던전새2_칸.json(옛 2호 칸 → 던전 넣기 전 땅, 새 설계 칸 → 새 블록). 보기 결과 → 이 폴더 16-0_던전새2_보기.json
쓰기: 게임 꺼짐·세계잠금 확인 → 백업 CLI작업장/백업/16-0/16-0_던전새2_전 → 지금=전 인 칸만 씀 → 다시 읽기 → QA/16-0/16-0_던전새2_write.json
쓴 뒤: 데이터팩(bt_dungeon 에 d2 합침) 넣고 /reload → 2호 청크가 불러와지면 d2/first 가 저절로 한 번(옛 2호 함수 d2/* 는 새것으로 바뀜)."""
import sys, json; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); import _쓰기공용 as w
w.HERE = HERE
C = json.load(open(HERE/'던전새2_칸.json', encoding='utf8'))['칸']
r = w.apply([{k: c[k] for k in ('x', 'y', 'z', '전', '후')} for c in C], '16-0_던전새2', sys.argv[1], log=print)
print('건너뜀 예', r.get('건너뜀', [])[:8])
