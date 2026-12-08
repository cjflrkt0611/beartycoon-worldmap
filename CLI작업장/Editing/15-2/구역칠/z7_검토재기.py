"""독립 검토 측정 스크립트(검토/r2·r3·r4·r7·r9)를 판 번호만 바꿔 검토<판>/ 에 복사해 돌린다(읽기만, 검토 원본은 그대로).
python -I -X utf8 z7_검토재기.py 8"""
import sys, subprocess, json
from pathlib import Path
Z = Path(__file__).parent; V = sys.argv[1]; SRC = Z / '검토'; DST = Z / f'검토{V}'; DST.mkdir(exist_ok=True)
for n in ('r2_대조.py', 'r3_품질.py', 'r4_자세히.py', 'r7_나분포.py', 'r9_고리·곧은.py'):
    t = (SRC / n).read_text(encoding='utf8')
    t = t.replace("HERE / 'r1_판독.npz'", "HERE.parent / '검토' / 'r1_판독.npz'").replace('_구역칠_7.json', f'_구역칠_{V}.json')
    (DST / n).write_text(t, encoding='utf8')
for n in ('r2_대조.py', 'r3_품질.py', 'r4_자세히.py', 'r7_나분포.py', 'r9_고리·곧은.py'):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(DST / n)], capture_output=True, text=True, encoding='utf8')
    print('=====', n, '끝코드', r.returncode); print((r.stderr or '')[-800:])
# 요약
J = lambda f: json.load(open(DST / f, encoding='utf8'))
r2, r3, r4, r7, r9 = J('r2_대조.json'), J('r3_품질.json'), J('r4_자세히.json'), J('r7_나분포.json'), J('r9.json')
print('목록 전 불일치(블록·바이옴):', {k: v for k, v in r2.items() if '불일치' in k and not isinstance(v, list)})
print('설치상자 안·옆:', r2.get('설치상자_안·옆_바뀐칸'), '길 둘레:', r2['둘레']['길'])
for z, v in r3['5_지면재질'].items():
    print(z, '평지600↑', v['평지600칸이상'], '새흙 1-7칸', v['새흙덩어리_크기분포']['1to7'], '85%↓창', v['주재질85미만창'], '자갈1-3', v['자갈_1to3칸조각'], '32창최대', v['거친흙_32창최대비율'])
print('덮개', {z: (v['덮개_전'], v['덮개_후']) for z, v in r3['6_덮개'].items()})
print('r4 새칸든 600↑', r4['흙덩어리600↑(새칸이든것)'], '64창', r4['64창_변경탓'], '예', r4['64창_변경탓_예'][:3])
print('r4 가 물나란', r4['가_경계_물나란'], '나 물나란 0±2', r4['나_경계_물나란']['물거리0±2'])
print('r4 흐린경계 곧은줄', r4['가_흐린경계_곧은줄'], r4['나_흐린경계_곧은줄'], r4['다_흐린경계_곧은줄'])
print('r4 가 거친흙 뼈거리', r4['가_거친흙비율_뼈거리별(잔디중)'])
print('r7', r7['나_거친흙비율_랜드마크거리별'], r7['다_새꽃_무리'].get('다_꽃전체비율_후'))
print('r9', {k: v for k, v in r9.items() if k != '새거친흙_큰무리(300↑)'})
