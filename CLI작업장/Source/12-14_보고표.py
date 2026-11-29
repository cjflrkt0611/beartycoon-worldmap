# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
R0 = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); E = R0/'CLI작업장'/'Editing'/'12-14'
J = json.load(open(E/'M4_계산.json', encoding='utf8')); R = J['경로']; J3 = json.load(open(E/'M4_계산_300.json', encoding='utf8'))['경로']
L = ['| # | 마을 | 관문(보는 자리) `/tp` | 다음 목적지 | 거리 | 지금 보임 | 가리는 것 | 가장 가벼운 해법 | 표지 수(250칸 / 300칸) | 넣으면 끝까지 보임 |', '|---|---|---|---|---|---|---|---|---|---|']
first = {}
for i, (r, r3) in enumerate(zip(R, J3), 1):
    ch = r['사슬']; tw = [c for c in ch if c['종류'].startswith(('전망', '등대'))]; dm = [c for c in ch if c['종류'] == '목적지 표지']; no = [c for c in ch if c['종류'].startswith('놓을')]
    if not ch: sol = '없음(이미 보임)'
    elif not tw and dm and dm[0].get('필요높이') and dm[0]['필요높이'] <= 4: sol = f'① 관문 자리만 몇 칸 옮기거나 목적지에 {dm[0]["필요높이"]}칸 표식'
    elif not tw and dm: sol = f'④ 목적지에 {dm[0].get("필요높이")}칸 높은 표식' if dm[0].get('필요높이') else '④ 표식으로도 안 됨'
    else:
        c = tw[0]; sol = f'③ {c["종류"]} 첫 표지 ({c["x"]},{c["z"]}) Y{c.get("꼭대기Y")}' + ('' if c['보임'] else ' — 관문에서 안 보임') + (f' + 사슬 {len(tw)-1}개' if len(tw) > 1 else '') + (f' + ④ 목적지 표식 {dm[0].get("필요높이")}칸' if dm and dm[0].get('필요높이') else '') + (' + 바다 구간(놓을 땅 없음)' if no else '')
        if c['보임']: first[(c['x'], c['z'])] = c['종류']
    g = r['관문자리']
    L.append(f'| {i} | {r["마을"]} | {r["관문"]} `/tp @s {g[0]} {g[1]} {g[2]}` | {r["목적지"]} ({r["목적지자리"][0]},{r["목적지자리"][1]}) | {r["거리"]} | {"예" if r["지금보임"] else "아니오"} | {r["가리는것"] or "–"} | {sol} | {r["표지수"]} / {r3["표지수"]} | {"예" if r["마지막표지에서_목적지보임"] else "아니오"} |')
tot = lambda RR, f: sum(f(r) for r in RR)
cnt = lambda RR: (tot(RR, lambda r: r['새망루수']), tot(RR, lambda r: sum(1 for c in r['사슬'] if c['종류'] == '목적지 표지')), tot(RR, lambda r: sum(1 for c in r['사슬'] if c['종류'].startswith(('전망', '등대')) and not c['보임'])), tot(RR, lambda r: sum(1 for c in r['사슬'] if c['종류'].startswith('놓을'))), tot(RR, lambda r: r['마지막표지에서_목적지보임']))
uniq = lambda RR: len({(c['x']//24, c['z']//24) for r in RR for c in r['사슬'] if c['종류'].startswith(('전망', '등대'))})
print('\n'.join(L)); print('250:', cnt(R), '겹치지 않는 자리', uniq(R), '| 300:', cnt(J3), uniq(J3), '| 첫 표지(관문에서 보임)', len(first), first)
sp = [c['앞자리에서거리'] for r in R for c in r['사슬'] if '앞자리에서거리' in c and c['종류'].startswith(('전망', '등대'))]
import statistics as st; print('간격 중앙', st.median(sp), '최소', min(sp), '최대', max(sp), '표준편차', round(st.pstdev(sp), 1))
(E/'M4_표.md').write_text('\n'.join(L), encoding='utf8')
