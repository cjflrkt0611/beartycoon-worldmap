"""16-0 나무섬흙 14: 쌍둥이 산 중턱 벚꽃나무 심기 + 확실한 고침(기존 꽃잎 방향·송이 섞기).
python -I -X utf8 apply_쌍둥이산.py 보기|쓰기 [모두|벚꽃|꽃잎]   (기본 모두 ★)
 - 벚꽃: 벚꽃_칸.json (e1_벚꽃설계.py) — 어머니 벚나무 1(사토리 선반 연못 북쪽) + 작은 벚나무 7(선반 둘레 2·서봉 3·동봉 2) + 밑 꽃잎
 - 꽃잎: 꽃잎다듬기_칸.json (e3_꽃잎다듬기.py) — 기존 꽃잎 자리 그대로 방향·송이만 섞음
 형태 고침(동봉 사면·보스 해자·선반 가장자리)은 시안 그림만 있고 이 스크립트에 없다(사용자 결정 뒤 따로 칸 설계).
쓰기 규칙은 _쓰기공용.py: 게임 꺼짐·잠금 줄(16-0_쌍둥이산)·백업 CLI작업장/백업/16-0/16-0_쌍둥이산_전/region·전 블록 대조·다시 읽기·기록 QA/16-0/16-0_쌍둥이산_write.json"""
import sys, json, importlib.util
from pathlib import Path
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; part = sys.argv[2] if len(sys.argv) > 2 else '모두'
cells = []
if part in ('모두', '벚꽃'): cells += json.load(open(HERE/'벚꽃_칸.json', encoding='utf8'))['칸']
if part in ('모두', '꽃잎'): cells += json.load(open(HERE/'꽃잎다듬기_칸.json', encoding='utf8'))['칸']
seen = {}
for c in cells:
    k = (c['x'], c['y'], c['z'])
    assert k not in seen, ('같은 칸 두 번', k)
    seen[k] = 1
w.apply(cells, '16-0_쌍둥이산', mode)
