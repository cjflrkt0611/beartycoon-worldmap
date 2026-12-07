"""모으기(읽기만): res/*.json → QA/15-1/건물검사_전.json, 제안 다시 읽어 확인 → QA/15-1/건물고침_제안.json, 표 → 표.md"""
import sys, os, json, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

LST = json.load(open(OUT/'건물목록.json', encoding='utf8'))
QA = WS/'QA/15-1'; QA.mkdir(parents=True, exist_ok=True)
R = {}
for b in LST['건물']:
    f = OUT/'res'/f'{b["id"]}.json'
    if f.exists(): R[b['id']] = (b, json.load(open(f, encoding='utf8')))
print('결과', len(R), '/', len(LST['건물']))


def cat(x):
    out = []
    for c in x['내용']:
        if x['종류'] == '문':
            if '막힘' in c: out.append('문 앞뒤 막힘')
            elif '발밑' in c: out.append('문 앞뒤 발밑 빔')
            elif '윗쪽' in c: out.append('문 윗쪽 반 없음')
            elif '닿지' in c: out.append('문에 바깥에서 못 닿음')
            elif '단차' in c: out.append('문 앞 3칸 안 2칸↑ 턱')
        elif x['종류'] == '사다리': out.append(c)
        elif x['종류'] == '광원': out.append('광원 없는 층')
        elif x['종류'] == '위층': out.append('위층 방에 못 닿음')
        elif x['종류'] == '밑빈칸': out.append('건물 밑 빈칸(땅에 닿을 열)')
        elif x['종류'] == '뜬블록': out.append('뜬 블록 덩어리')
        elif x['종류'] == '길박힘': out.append('흙길이 건물에 박힘')
        elif x['종류'] == '물박힘': out.append('물이 건물에 듦')
    return out


# 세계에 없음/불일치
for k, (b, o) in R.items():
    i = o['정보']
    if i.get('주의'):
        i['상태'] = '세계에 거의 없음(걷힘?)' if i['건물칸'] < 300 else '설계와 다름(옛 판·바뀜) → 상자 안 인공 블록으로 검사'
    else:
        i['상태'] = '설계 일치 %.0f%%' % (100 * i['일치']) if i.get('일치') is not None else '설계 없음 → 상자 안 인공 블록으로 검사'
# 겹침(건물 칸이 같은 칸)
ids = [k for k in R if not R[k][1]['정보'].get('주의') or R[k][1]['정보']['건물칸'] >= 300]
box = {k: R[k][1]['정보']['상자'] for k in ids}
masks = {}


def mk(k):
    if k not in masks:
        m = np.load(OUT/'res'/f'{k}_mask.npy').astype(np.int64)
        masks[k] = np.unique((m[:, 0] + 64) * 10 ** 8 + m[:, 1] * 10 ** 4 + m[:, 2])
    return masks[k]


over = []
for a_ in range(len(ids)):
    for b_ in range(a_):
        A, B = box[ids[a_]], box[ids[b_]]
        if A[0] > B[2] or B[0] > A[2] or A[1] > B[3] or B[1] > A[3]: continue
        n = len(np.intersect1d(mk(ids[a_]), mk(ids[b_]), assume_unique=True))
        if n: over.append(dict(가=ids[a_], 가이름=R[ids[a_]][0]['이름'], 나=ids[b_], 나이름=R[ids[b_]][0]['이름'], 겹친칸=int(n)))
print('겹침', len(over))
for x in over: print(' ', x)
for x in over:
    for k, other in ((x['가'], x['나이름']), (x['나'], x['가이름'])):
        R[k][1]['문제'].append(dict(종류='겹침', 자리=None, 내용=[f'다른 건물({other})과 {x["겹친칸"]}칸 겹침']))
# 세는 표
cnt = collections.Counter(); nb = collections.Counter()
for k, (b, o) in R.items():
    seen = set()
    for x in o['문제']:
        cs = cat(x) if x['종류'] != '겹침' else ['다른 건물과 겹침']
        for c in cs:
            cnt[c] += 1; seen.add(c)
    for c in seen: nb[c] += 1
# 제안 다시 읽어 확인(청크 단위)
props = [p for k, (b, o) in R.items() if not o['정보'].get('주의') for p in o['제안']]
seen = set(); uniq = []
for p in props:
    c = (p['x'], p['y'], p['z'])
    if c in seen: continue
    seen.add(c); uniq.append(p)
byck = collections.defaultdict(list)
for p in uniq: byck[(p['x'] >> 4, p['z'] >> 4)].append(p)
ok = []; changed = []
for (cx, cz), ps in byck.items():
    V, (X0, Z0) = L.read_box(cx * 16, cz * 16, cx * 16 + 15, cz * 16 + 15)
    for p in ps:
        now = io.REG.keys[V[p['y'] + 64, p['z'] - Z0, p['x'] - X0]]
        if now == p['전']: ok.append(p)
        else: changed.append(dict(p, 지금=now))
print('제안', len(props), '중복 뺀', len(uniq), '확인됨', len(ok), '달라짐', len(changed))
json.dump(ok, open(QA/'건물고침_제안.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
sian = [s for k, (b, o) in R.items() if not o['정보'].get('주의') for s in o['시안']]
allres = dict(요약=dict(건물=len(R), 기록=sum(1 for b, o in R.values() if b['출처'] == '기록'), 기록밖=sum(1 for b, o in R.values() if b['출처'] != '기록'),
                      중복기록=LST['중복'], 문제수=dict(cnt), 문제건물수=dict(nb), 제안칸=len(ok), 제안달라짐=len(changed), 시안필요=len(sian)),
              겹침=over, 시안=sian, 건물={k: dict(목록=b, 정보=o['정보'], 문제=o['문제'], 방=o['방'], 제안수=sum(1 for p in ok if p['번호'] == k)) for k, (b, o) in R.items()})
json.dump(allres, open(QA/'건물검사_전.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
print(json.dumps(allres['요약'], ensure_ascii=False, indent=1))
print('제안 종류', collections.Counter(p['문제'] for p in ok))
print('시안 종류', collections.Counter(re.sub(r'[\d(y)]+', '', s['문제'])[:20] for s in sian))
