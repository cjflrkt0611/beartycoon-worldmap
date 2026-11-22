"""09-1 재검토표 만들기: python -I table09.py <전 검사.json> <후 검사.json> <후 스냅숏 폴더> <출력.md>"""
import json, os, pickle, sys

b0 = json.load(open(sys.argv[1], encoding='utf-8'))
a1 = json.load(open(sys.argv[2], encoding='utf-8'))
snap, outp = sys.argv[3], sys.argv[4]
ORDER = ['로비', '화산', '바다', '스팀', '바람', '사막', '유적', '경유 구조물', '오브제', '오브제(특수)', '엘프']


def bad_glass(r):
    g = r.get('유리판') or {}
    return sum(v for k, v in g.items() if k in ('외톨이', '반쪽', '막힘'))


rows = {}
for k, r in a1.items():
    d = pickle.load(open(os.path.join(snap, k + '.pkl'), 'rb'))
    rr = d.get('rules') or {}
    w = rr.get('창·톱니') or {}
    fixed = []
    if w.get('건너뜀'):
        fixed.append('창 규칙 대상 아님')
    else:
        if w.get('메움'):
            fixed.append(f"작은 창 {w['메움']}칸 걷고 새 창 {w.get('새 창 칸', 0)}칸")
        g = w.get('앞단계')
        if g:
            kinds = sorted({t[0] for t in g})
            fixed.append('톱니: ' + '·'.join(kinds))
    if rr.get('통행 보수'):
        fixed.append(f"통행 보수 {rr['통행 보수']}")
    if rr.get('광원 추가'):
        fixed.append(f"광원 +{rr['광원 추가']}")
    if rr.get('굴뚝 걷음'):
        fixed.append(f"굴뚝 -{rr['굴뚝 걷음']}")
    b = b0.get(k)
    left = []
    if r.get('큰배치'):
        left.append('큰 배치: 문·유리판·사다리만 검사(안의 건물은 각 설계도에서 검사)')
    for key, lab in (('창없는방', '창 없는 방'), ('비대칭면', '대칭 면 비대칭'), ('사다리', '사다리'), ('반칸틈', '반 칸 틈'),
                     ('어두운층', '어두운 층'), ('뜬블록', '뜬 블록'), ('문문제', '문')):
        if r.get(key):
            left.append(f'{lab} {r[key]}')
    if bad_glass(r):
        left.append(f'유리판 외톨이·반쪽·막힘 {bad_glass(r)}')
    if r.get('원형문제'):
        kinds = sorted({p[0] for p in r['원형문제']})
        left.append('원형: ' + '·'.join(kinds))
    cmp_ = ''
    if b and not b.get('큰배치') and not r.get('큰배치'):
        cmp_ = f"창없는방 {b.get('창없는방', 0)}→{r.get('창없는방', 0)}, 비대칭 {b.get('비대칭면', 0)}→{r.get('비대칭면', 0)}, 유리 {bad_glass(b)}→{bad_glass(r)}"
    elif not b:
        cmp_ = '새 건물'
    rows.setdefault(d.get('g', '?'), []).append((k, d.get('title', ''), '; '.join(fixed) or '-', cmp_, '; '.join(left) or '없음'))

L = ['# 09-1 마을 건축물 재검토표', '',
     '건물마다 이번에 자동 규칙으로 고친 것, 검사 숫자 전→후(같은 검사기 `check09.py`), 남은 것. 숫자 뜻: 창없는방 = 창이 있어야 하는데 없는 방(바닥 9칸↑·높이 3↑·바깥벽 있음), '
     '비대칭 = 몸체가 대칭인 면에서 한쪽에만 있는 창·문 칸, 유리 = 외톨이·반쪽·앞뒤 막힌 유리판 칸.', '',
     '레아루카리아(맵에 박힌 블록, 07-0C 사용자 제작 마술학원·수도교)는 생성기 설계도가 아니라 원본 블록이라 규칙으로 다시 만들지 않고 뺐다. '
     '사용자 원본 세이브에서 가져온 바람 큰 수도원(`bt_wind_monastery`, `_자작3차`)도 같은 이유로 그대로 둔다.', '']
for g in ORDER + [g for g in rows if g not in ORDER]:
    if g not in rows:
        continue
    L += [f'## {g} ({len(rows[g])})', '', '| 설계도 | 이름 | 고친 것 | 전→후 | 남은 것 |', '|---|---|---|---|---|']
    for (k, t, f, c, l) in sorted(rows[g]):
        L.append(f'| bt_{k} | {t} | {f} | {c} | {l} |')
    L.append('')
open(outp, 'w', encoding='utf-8').write('\n'.join(L))
print('rows', sum(len(v) for v in rows.values()))
