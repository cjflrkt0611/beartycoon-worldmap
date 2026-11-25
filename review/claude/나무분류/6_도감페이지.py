"""나무 도감 페이지(artifact): 나무분류.json + 카드/t###.png → 도감/도감.html
지역별 추천(11/25): 설정집 4장 지역 모티브 + 05-0 바이옴 배정에 맞춰 계열·크기·모양으로 고른 번호. 자작 잎 계열은 쓰지 않음(사용자 11/25).
실행: python -I review/claude/나무분류/6_도감페이지.py"""
import json, os, collections
from pathlib import Path
D = Path(__file__).resolve().parent
T = json.load(open(D/'나무분류.json', encoding='utf8'))
by = {t['번호']: t for t in T}
def pick(f, n=None):
    r = [t['번호'] for t in T if f(t)]
    return r[:n] if n else r
fam = lambda t: t['계열']
deco = lambda t: t['장식'] != ''
NOBIRCH = lambda t: fam(t) != '자작 잎 나무'
REC = [
    dict(id='lobby', name='로비마을 고원', biome='meadow · plains', motif='시작의 대지. 평범한 평야·고원, 큰 특이 나무 없이 숲 덩어리와 외딴 표지 나무',
         groups=[('숲 덩어리(지금 심은 참나무)', 't071 t078 t202 t124 t125 t126 t072 t082 t199 t123 t056 t242 t243 t244 t245 t241 t037 t039 t040'.split()),
                 ('외딴 표지 나무(멀리서 보이는 한 그루)', pick(lambda t: fam(t) == '참나무 잎 나무' and t['크기'] == '대' and t['모양'].startswith('우산') and not deco(t), 6)),
                 ('북쪽 섞음(가문비 작은 것)', 't148 t285 t206 t208 t220 t009'.split())]),
    dict(id='elf', name='엘프마을 숲', biome='dark_forest · forest · flower_forest', motif='코로그 숲 + 오래된 고목. 짙고 굵은 줄기, 넓은 수관',
         groups=[('짙은참나무·아카시아 잎', pick(lambda t: fam(t) == '짙은참나무·아카시아 잎 나무' and t['크기'] in ('중', '대'))),
                 ('짙은 줄기 큰 수관(정글 잎)', 't317 t335 t364'.split()),
                 ('굵은 줄기 참나무 대·거대', pick(lambda t: fam(t) == '참나무 잎 나무' and t['크기'] in ('대', '거대') and '굵은' in t['줄기굵기'] and not deco(t), 12)),
                 ('숲 바닥 고사목(드물게)', 't015 t048 t050 t051'.split())]),
    dict(id='volcano', name='화산마을', biome='pale_garden · badlands', motif='데스마운틴. 잎 없는 고사목만',
         groups=[('고사목(짙은참나무 줄기)', pick(lambda t: fam(t) == '고사목·가지 나무' and t['줄기종류'] == '짙은참나무')),
                 ('작은 고사목(가지)', 't044 t045 t046 t047 t240'.split())]),
    dict(id='twilight', name='황혼의 숲', biome='단풍 바이옴 6종(maple·copper·amber·russet·olive·old_lakebed)', motif='단풍 산·호수·운석. 참나무 잎은 단풍 바이옴에서 단풍 색으로 물듦',
         groups=[('단풍 블록 나무(호숫가 표지)', 't302 t307'.split()),
                 ('둥근 참나무 대(숲 본체)', pick(lambda t: fam(t) == '참나무 잎 나무' and t['크기'] == '대' and t['모양'] == '둥근형' and not deco(t), 14)),
                 ('북쪽 침엽(taiga 쪽)', 't001 t005 t007 t008 t011'.split())]),
    dict(id='tundra', name='툰드라', biome='snowy_plains · snowy_taiga · snowy_slopes', motif='거인의 설원. 원뿔 침엽수, 눈에 덮인 숲',
         groups=[('원뿔 침엽 중', pick(lambda t: fam(t) == '침엽수(가문비 잎)' and t['크기'] == '중' and t['모양'] == '원뿔형', 12)),
                 ('원뿔 침엽 대', pick(lambda t: fam(t) == '침엽수(가문비 잎)' and t['크기'] == '대' and t['모양'] == '원뿔형', 10)),
                 ('설원 표지(거대 원뿔)', 't003 t006 t185 t215'.split())]),
    dict(id='wind', name='바람마을 고원', biome='meadow · forest', motif='우링위안 바위기둥 + 공기의 사원. 바위 위에 넓게 퍼진 소나무 느낌',
         groups=[('넓게 퍼진 침엽(소나무 느낌)', pick(lambda t: fam(t) == '침엽수(가문비 잎)' and t['모양'].startswith('우산'))),
                 ('좁고 높은 참나무(절벽 가장자리)', 't097 t098 t110 t111'.split())]),
    dict(id='desert', name='사막·오아시스', biome='desert · badlands · savanna', motif='오아시스 둘레에만 몇 그루, 바깥은 마른 고사목',
         groups=[('오아시스(넓게 퍼진 정글 잎 중)', 't063 t117 t118 t120 t129 t131'.split()),
                 ('마른 땅 고사목', 't044 t046 t047'.split())]),
    dict(id='islands', name='바다마을 섬', biome='아칼라 sparse_jungle · 멜레멜레 meadow · 포니 wooded_badlands · 버려진 섬 plains', motif='알로라. 섬마다 다른 나무',
         groups=[('아칼라(정글 잎 둥근·퍼진 중)', 't116 t128 t130 t132 t251 t282'.split()),
                 ('멜레멜레(작은 참나무·정글)', 't071 t124 t202 t077'.split()),
                 ('포니(아카시아 줄기·고사목)', 't356 t045 t283'.split()),
                 ('버려진 섬(고사목·앙상한 나무)', 't283 t013 t057'.split())]),
    dict(id='twin', name='쌍둥이산·사토리 중턱', biome='meadow · cherry_grove(선반) · forest', motif='중턱 연못 옆 크고 단독인 꽃나무 1그루, 둘레는 드물게',
         groups=[('사토리 단독 꽃나무(한 그루만)', 't299 t315'.split()),
                 ('둘레 드문 꽃나무', 't034 t032 t300'.split()),
                 ('산록 숲', pick(lambda t: fam(t) == '참나무 잎 나무' and t['크기'] == '중' and t['모양'] == '둥근형' and not deco(t), 8))]),
    dict(id='swamp', name='늪지대·마술학원', biome='swamp', motif='레아 루카리아. 낮게 퍼진 나무와 고사목, 물가에 늘어짐',
         groups=[('낮게 퍼진 참나무(늪)', pick(lambda t: fam(t) == '참나무 잎 나무' and t['모양'].startswith('우산') and t['크기'] in ('중', '대') and not deco(t), 8)),
                 ('짙은 고사목', 't014 t017 t049 t059 t060'.split())]),
]
for r in REC:
    for g, lst in r['groups']:
        for t in lst:
            assert t in by, t
            assert by[t]['계열'] != '자작 잎 나무', (r['id'], t)
data = [dict(id=t['번호'], f=t['계열'], s=t['크기'], m=t['모양'], tr=t['줄기종류'], lv=t['잎종류'], th=t['줄기굵기'], h=t['높이'], w=t['수관폭'],
             d=t['장식'], sp=t['특수블록'], tp=t['디자인월드_tp']) for t in T]
OUT = D/'도감'; OUT.mkdir(exist_ok=True)
html = (D/'6_도감틀.html').read_text(encoding='utf8')
html = html.replace('/*DATA*/', 'const TREES=' + json.dumps(data, ensure_ascii=False) + ';\nconst REC=' + json.dumps(REC, ensure_ascii=False) + ';')
(OUT/'도감.html').write_text(html, encoding='utf8')
print('나무', len(data), '추천 지역', len(REC), '추천 번호', sum(len(l) for r in REC for _, l in r['groups']), '크기 KB', len(html)//1024)
