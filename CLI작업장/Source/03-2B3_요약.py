"""03-2B3 보고용 요약(읽기만): 검수·설계·적용·나무검사·로더·그림 결과에서 보고서에 쓸 값만 뽑고, 변경리전 목록을 쓴다.
출력: 산출물/03-2B3_변경리전.txt, 화면 출력
실행: python -I Source/03-2B3_요약.py"""
import json, time
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; QA = WS/'QA'; ED = WS/'Editing'
R = json.loads((QA/'03-2B3_검수.json').read_text(encoding='utf8'))
D = json.loads((QA/'03-2B3_설계수치.json').read_text(encoding='utf8'))
A = json.loads((QA/'03-2B3_적용_기록.json').read_text(encoding='utf8'))
T = json.loads((QA/'03-2B3_나무검사.json').read_text(encoding='utf8'))
L = json.loads((QA/'03-2B3_로더_표본.json').read_text(encoding='utf8'))
G = json.loads((QA/'03-2B3_그림좌표.json').read_text(encoding='utf8'))
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
regs = R['리전']['적용전과다른리전']
(WS/'산출물/03-2B3_변경리전.txt').write_text(''.join(r+'\n' for r in regs), encoding='utf8')
print('리전', len(regs), ' · '.join(f"{r[:-4]} {time.strftime('%H:%M:%S', time.localtime((REGION/r).stat().st_mtime))}" for r in regs))
print('리전검수', {k: v for k, v in R['리전'].items() if k != '적용전과다른리전'})
for k in ('바뀐열', '보존', '테라코타', '바닥비율', '지표식물비율', 'W11짝_서명비율', '급변_64표본', '반점', '지표식물', '선인장', '날씨', '바뀐열_최고지면Y',
          '바이옴반점_48칸미만_바뀐칸포함', '남은옛바이옴섬_48칸미만_바뀐칸에둘러싸임', '바이옴_바뀐열_내역', '전환선_재질–바이옴_겹침(길이,x,z,64이상조각수)'):
    print('==', k, json.dumps(R[k], ensure_ascii=False))
print('== 직선', json.dumps({k: v for k, v in R['직선'].items() if '목록' not in k}, ensure_ascii=False))
print('== 나무', json.dumps(R['나무'], ensure_ascii=False))
print('== 설계', json.dumps({k: D[k] for k in ('바뀌는바닥열', '덮개', '바닥블록', '선인장', '나무교체', '바이옴', '바이옴경계이동', '전환선겹침', '날씨', '진입로잠금_도메인', 'B12바뀐열중_B3도메인', '단색외테라코타_새로')}, ensure_ascii=False))
print('== TL나무 설계', json.dumps(D['시뮬레이션']['TL'], ensure_ascii=False)[:1500])
for t in ('LD', 'WD'):
    s = D['시뮬레이션'][t]
    print('==', t, '잠김', s['잠긴열비율'], '선인장', s['선인장'], s['선인장_진입대1천칸당'], '식물바꿈', s['식물바꿈열'])
    print('   바닥부족', [(b['p'], b.get('테라코타_부족', b.get('침식암반_부족')), b.get('모래자갈_부족', b.get('테라코타모래_부족'))) for b in s['바닥부족'][::4]])
    print('   식물', [(b['p'], b['마른풀몫_현재'], b['마른풀몫_목표']) for b in s['식물'][::4]])
tot = {}
for rn, st in A['리전'].items():
    for k in ('바닥_바꾼열', '사암받침', '아래물이라_안바꿈', '노출면_블록', '덮개_바꾼칸', '두칸풀_윗부분지움', '나무_지움', '나무_심음', '나무_자리없어되돌림', '선인장_심음', '선인장_건너뜀', '바뀐청크', '바뀐블록', '바이옴_바꾼칸'):
        tot[k] = tot.get(k, 0)+st.get(k, 0)
print('== 적용합', tot, '되돌린리전', A['되돌린리전'])
print('== 나무검사', json.dumps({k: v for k, v in T.items() if k != '늘어난청크'}, ensure_ascii=False))
print('== 로더', json.dumps(L, ensure_ascii=False))
print('== 그림 타일', len(G['타일']), [(t['유형'], t['상자'][0], t['상자'][1]) for t in G['타일']])
print('== 눈높이', json.dumps(G['눈높이'], ensure_ascii=False))
