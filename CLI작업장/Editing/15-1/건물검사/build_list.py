"""검사할 건물 목록(읽기만): 설치 기록 log[] 전부 + 기록 밖 15-0 설치분 + 기록 밖 큰 구조물.
결과: 건물목록.json  [{id, 이름, 출처, 종류(tpl/schem/cen/generic), ...}]  + 중복 목록."""
import json, collections
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

MENU = json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8'))
BN = {e['n']: e for e in MENU}; BL = collections.defaultdict(list)
for e in MENU: BL[e['label']].append(e)
LOG = json.load(open(OUT/'log_raw.json', encoding='utf8'))
out = []
for d in LOG:
    b = d['box']
    e = BN.get(d['n'])
    if e and e['label'] == d['label']: cands = [e]
    else: cands = sorted(BL.get(d['label'], []), key=lambda x: x['stem'].startswith('bt_kd_'))
    out.append(dict(id=f"L{d['i']:03d}", 이름=d['label'], 출처='기록', 기록번호=d['i'], n=d['n'], 후보=[c['n'] for c in cands],
                    stem=[c['stem'] for c in cands], r=d['r'], m=d['m'], x=d['x'], y=d['y'], z=d['z'],
                    box=[b['x1'], b['z1'], b['x2'], b['z2'], b['y1'], b['y2']], big2x=bool(d.get('big2x')), s15=bool(d.get('s15'))))
# 중복: 같은 이름 + 상자 80% 이상 겹침
def ov(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]) + 1); iz = max(0, min(a[3], b[3]) - max(a[1], b[1]) + 1)
    A = (a[2] - a[0] + 1) * (a[3] - a[1] + 1); B = (b[2] - b[0] + 1) * (b[3] - b[1] + 1)
    return ix * iz / min(A, B)
dup = []
for i in range(len(out)):
    for j in range(i):
        if out[i]['이름'] == out[j]['이름'] and ov(out[i]['box'], out[j]['box']) >= 0.8:
            out[i]['중복of'] = out[j]['id']; dup.append((out[i]['id'], out[j]['id'], out[i]['이름'], out[i]['box'], out[j]['box'])); break
# 기록 밖: 도적 입구(설계도·기준·돌림)
for k, p in enumerate(json.load(open(WS/'QA/15-0/도적입구설치.json', encoding='utf8'))['건물별']):
    st = BN[p['설계도']]['stem']; bx = p['상자']
    out.append(dict(id=f'X도입{k}', 이름='도적 입구 ' + p['이름'], 출처='기록 밖(15-0 도적 입구)', 종류='schem', stem=st, A=p['기준'], R=p['돌림'],
                    box=[bx[0], bx[1], bx[2], bx[3], p['발높이'] - 4, p['발높이'] + 30]))
# 기록 밖: 삼각 7번 봉화탑
for p in json.load(open(WS/'QA/15-0/삼각설치.json', encoding='utf8'))['자리별']:
    if p['설계도'] == 'way3':
        A = p['꼭대기']
        out.append(dict(id='X삼각7', 이름='무너진 봉화탑(삼각 7번)', 출처='기록 밖(15-0 삼각)', 종류='schem', stem=p['건물'], A=A, R=p['돌림'],
                        box=[A[0] - 20, A[2] - 20, A[0] + 20, A[2] + 20, A[1] - 6, A[1] + 45]))
# 기록 밖: 가운데 들 18곳(뼈는 5차 자리)
for p in json.load(open(WS/'QA/15-0/가운데들설치.json', encoding='utf8'))['자리']:
    key = p['자리'].rsplit('_', 1)[0] if p['자리'][-1].isdigit() and not p['자리'].startswith('cen_machine') else p['자리']
    if p['자리'].startswith('cen_machine'): key = 'cen_machine'
    out.append(dict(id='X' + p['자리'], 이름='가운데 들 ' + p['자리'], 출처='기록 밖(15-0 가운데 들)', 종류='cen', key=key, x=p['x'], z=p['z'],
                    R=p['돌림'], 발Y=p['발Y'] if p['자리'] != 'cen_giant_bones' else None))
# 기록 밖 큰 구조물
out.append(dict(id='X기둥신전', 이름='바람 기둥 신전(14-1)', 출처='기록 밖(14-1)', 종류='generic', box=[4833, 1641, 5286, 1938, 225, 319]))
out.append(dict(id='X로비오두막', 이름='로비 오두막(09-5)', 출처='기록 밖(09-5)', 종류='generic', box=[3207, 2990, 3227, 3011, 190, 230]))
json.dump(dict(건물=out, 중복=dup), open(OUT/'건물목록.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(len(out), '건, 중복', len(dup))
for d in dup: print(d)
