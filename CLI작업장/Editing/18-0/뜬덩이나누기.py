"""18-0: 뜬덩이.json 을 종류·곳으로 나눈다(읽기만). 곳 = 설치 기록 건물 상자(+3) 안이면 그 건물 이름. → QA/18-0/뜬덩이_나눔.json"""
import sys, json, gzip, struct, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
R = json.load(open(WS/'QA/18-0/뜬덩이.json', encoding='utf8'))
name, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BX = []
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    if 'box' not in e: continue
    d = e['box'][1]; g = lambda k: struct.unpack('>i', d[k][1])[0]
    BX.append((min(g('x1'), g('x2'))-3, max(g('x1'), g('x2'))+3, min(g('z1'), g('z2'))-3, max(g('z1'), g('z2'))+3, e['label'][1] if 'label' in e else '?'))
ART = lambda b: any(k in b for k in ('planks', 'brick', 'stairs', 'slab', 'wall', 'glass', 'fence', 'lantern', 'concrete', 'wool', 'carpet', 'polished', 'cut_', 'chiseled', 'gold', 'copper', 'iron', 'terracotta', 'stripped', 'door', 'chain', 'torch', 'bars', 'smooth'))
def kind(r):
    b = r['블록']; tot = sum(b.values())
    if r['물'] >= r['n']*0.8: return '물만'
    if r['잎'] + r['줄기'] >= r['n']*0.9: return '나무(잎·줄기)'
    if any(ART(k) for k in b): return '인공 블록'
    return '땅·돌'
for r in R:
    r['종류'] = kind(r); x, z = r['x'], r['z']
    r['곳'] = next((f'건물:{nm}' for x1, x2, z1, z2, nm in BX if x1 <= x <= x2 and z1 <= z <= z2), '건물 밖')
    r['크기'] = '1' if r['n'] == 1 else '2-9' if r['n'] < 10 else '10-99' if r['n'] < 100 else '100+'
c = collections.Counter((r['종류'], r['곳'] if r['곳'] == '건물 밖' else '건물 안', r['크기']) for r in R)
for k, v in sorted(c.items()): print(k, v)
json.dump(R, open(WS/'QA/18-0/뜬덩이_나눔.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('--- 건물 안')
for k, v in collections.Counter(r['곳'] for r in R if r['곳'] != '건물 밖').most_common(): print(k, v, sum(r['n'] for r in R if r['곳'] == k))
print('--- 건물 밖 10칸↑ (나무 제외)')
for r in sorted([r for r in R if r['곳'] == '건물 밖' and r['n'] >= 10 and r['종류'] != '나무(잎·줄기)'], key=lambda r: -r['n'])[:40]: print(r['종류'], r['n'], r['bbox'], r['블록'])
print('--- 건물 밖 나무 20칸↑', sum(1 for r in R if r['곳'] == '건물 밖' and r['종류'] == '나무(잎·줄기)' and r['n'] >= 20))
for r in sorted([r for r in R if r['곳'] == '건물 밖' and r['종류'] == '나무(잎·줄기)'], key=lambda r: -r['n'])[:15]: print(r['n'], r['bbox'], r['블록'])
