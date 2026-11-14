"""03-1B 9차 요약(읽기만): 설계·검수·저장 검수·적용 기록에서 보고서용 수치를 뽑는다.
출력: Editing/03-1B_9차요약.json
실행: python -I Source/03-1B_9차요약.py"""
import json
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
def J(p): return json.loads(p.read_text(encoding='utf8'))
S = J(ED/'03-1A_설계수치_설계9.json'); C = J(ED/'03-1A_설계수치_9차.json'); E = J(ED/'03-1A_탐험_9차.json')
Q = J(QA/'03-1B_검수.json'); R = J(QA/'03-1B_적용_기록.json')
O = {}
O['설계'] = {k: S[k] for k in ('범위_바뀐칸', '보존마스크_8차대비', '보존마스크_예외(원지반 대비)', '변경범위_최고', '턱면조각', '경사_8블록', '1:1.2초과_남은무리', '걷는사면_국소경사(3칸, 단차2이상 2칸 밖)',
                                 '8차_같은방식_국소경사', '칼날', '칼날_보이는높이감소(얼음 열 표본, 20칸 안 지반 올림 최대)', '분지_Y100이하(%)', '산맥길_옆칸(바뀐칸)', '함정골', '못나오는칸')}
O['검수9'] = {k: C[k] for k in ('검수', '변경범위_최고', '분지_X4850-5300_Z1150-1500', '경사_8블록', '8차범위밖_1:1.2초과_무리', '인접단차', '함정골(변경칸, 협곡 제외)',
                               '빠지면못나오는칸(오르기1)', '연결성', '언덕', '안부', '길목보행')}
O['검수9']['동선'] = [dict(이름=r['이름'], 길이=r['길이'], 단차분포=r['단차분포'], 최대단차=r['최대단차'], 최고Y=r['최고Y'], 최저Y=r['최저Y']) for r in C['동선요약']]
O['탐험'] = {k: ({kk: vv for kk, vv in v.items() if kk not in ('좌표', '칸')} if isinstance(v, dict) else v) for k, v in E.items()}
O['저장검수'] = {k: v for k, v in Q.items() if not k.startswith('바뀐열_')}
O['저장검수']['바뀐열_겉면재질_핵심'] = Q.get('바뀐열_겉면재질_핵심')
O['적용'] = dict(재질=R['재질'], 나무후보=R['나무후보'], 툰드라나무후보=R['툰드라나무후보'], 툰드라나무크기=R['툰드라나무크기'], 새로백업=R['새로백업한리전'],
               리전={k: dict(저장=v.get('저장'), 바뀐청크=v.get('바뀐청크'), 바뀐블록=v.get('바뀐블록'), 나무_심음=v.get('나무_심음'), 해식동_공기블록=v.get('해식동_공기블록'),
                            돌무더기블록=v.get('돌무더기블록'), 노두블록=v.get('노두블록')) for k, v in R['리전'].items()},
               산계지운나무성분=len(R['산계지운나무성분']), 산계인공블록=len(R['산계인공블록']))
(ED/'03-1B_9차요약.json').write_text(json.dumps(O, ensure_ascii=False, indent=1), encoding='utf8')
print('ok')
