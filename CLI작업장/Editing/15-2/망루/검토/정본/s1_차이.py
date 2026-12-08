"""독립 검토(읽기만): 백업(망루_전) r.3.4 와 지금 정본 r.3.4 를 청크마다 통째로 비교.
- 청크 바이트(압축 풀린 NBT)가 다른 청크 목록
- 다른 청크마다: 블록 칸 차이, 다른 NBT 키(블록 외 무엇이 바뀌었나), 블록 엔티티 전후, 섹션 해독 오류
- 목록(plan_망루_4.json)과 대조: 목록 밖 변경, '후' 불일치, 목록인데 안 바뀐 칸
- 바뀐 칸의 '전'(백업) 종류 집계, '후'(정본) 종류 집계
python -I -X utf8 s1_차이.py   → s1_차이.json"""
import sys, json, os, struct, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io
OUT = Path(__file__).parent
CUR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'dimensions/minecraft/overworld/region/r.3.4.mca'
BK = WS/'백업/15-2/망루_전/region/r.3.4.mca'
PLAN = WS/'Editing/15-2/망루/plan_망루_4.json'
RX, RZ = 3, 4
def nm(s): return s.split('[')[0].replace('minecraft:', '')
def full(s): return s if s.startswith('minecraft:') else 'minecraft:'+s

plan = json.load(open(PLAN, encoding='utf8'))['칸']
want = {(c['x'], c['y'], c['z']): c for c in plan}
ra, rb = BK.read_bytes(), CUR.read_bytes()
R = dict(백업크기=len(ra), 정본크기=len(rb))
nA = sum(1 for i in range(1024) if int.from_bytes(ra[i*4:i*4+4], 'big'))
nB = sum(1 for i in range(1024) if int.from_bytes(rb[i*4:i*4+4], 'big'))
R['청크수'] = dict(백업=nA, 정본=nB)
changed_chunks = []; errors = []
diff_cells = {}  # (x,y,z) -> (전, 후)
nbt_keydiff = collections.Counter(); be_report = []; tick_report = []
def be_list(root):
    if 'block_entities' not in root: return []
    out = []
    for e in root['block_entities'][1][1]:
        out.append((io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), e['id'][1] if 'id' in e else '?'))
    return out
for i in range(1024):
    pa, pb = io.payload(ra, i), io.payload(rb, i)
    if pa == pb: continue
    cz, cx = divmod(i, 32); X, Z = RX*512+cx*16, RZ*512+cz*16
    changed_chunks.append((X//16, Z//16))
    try:
        na_, A = io.parse(pa); nb_, B = io.parse(pb)
        va = io.chunk_volume(A); vb = io.chunk_volume(B)
    except Exception as e:
        errors.append((X//16, Z//16, repr(e))); continue
    # 블록 외 NBT 키 차이
    for k in sorted(set(A) | set(B)):
        if k == 'sections': continue
        if A.get(k) != B.get(k): nbt_keydiff[k] += 1
    # 섹션 안 블록 외(바이옴·빛) 차이
    sa = {struct.unpack('>b', s['Y'][1])[0]: s for s in A['sections'][1][1]}
    sb = {struct.unpack('>b', s['Y'][1])[0]: s for s in B['sections'][1][1]}
    if set(sa) != set(sb): errors.append((X//16, Z//16, '섹션 Y 목록 다름'))
    for y in sa:
        for k in set(sa[y]) | set(sb.get(y, {})):
            if k == 'block_states': continue
            if sa[y].get(k) != sb.get(y, {}).get(k): nbt_keydiff['섹션.'+k] += 1
    K = io.REG.keys
    for yy, zz, xx in np.argwhere(va != vb):
        diff_cells[(int(xx)+X, int(yy)-64, int(zz)+Z)] = (K[va[yy, zz, xx]], K[vb[yy, zz, xx]])
    ba, bb = be_list(A), be_list(B)
    be_report.append(dict(청크=(X//16, Z//16), 엔티티_전=len(ba), 엔티티_후=len(bb), 없어짐=[e for e in ba if e not in bb], 생김=[e for e in bb if e not in ba]))
    for tag in ('block_ticks', 'fluid_ticks'):
        ta = len(A[tag][1][1]) if tag in A else None; tb = len(B[tag][1][1]) if tag in B else None
        if ta != tb: tick_report.append(((X//16, Z//16), tag, ta, tb))
    R.setdefault('청크_상태', []).append(dict(청크=(X//16, Z//16), Status=B.get('Status', (0, '?'))[1], isLightOn=io.I(B['isLightOn'][1], 1) if 'isLightOn' in B else None,
                                          DataVersion_전=io.gint(A, 'DataVersion'), DataVersion_후=io.gint(B, 'DataVersion'), 높이지도=sorted(B['Heightmaps'][1].keys())))
R['바뀐청크'] = dict(수=len(changed_chunks), 목록=changed_chunks)
R['해독오류'] = errors
R['블록외_NBT_바뀐키(청크수)'] = dict(nbt_keydiff)
R['블록엔티티'] = be_report
R['틱목록변화'] = tick_report
# 목록 대조
outside = [(*p, *v) for p, v in diff_cells.items() if p not in want]
mism = []
for p, (a, b) in diff_cells.items():
    if p in want:
        w = full(want[p]['후'])
        ok = (b == w) if '[' in w else (nm(b) == nm(w))
        if not ok: mism.append((*p, w, b))
pre_mism = [(*p, want[p]['전'], diff_cells[p][0]) for p in diff_cells if p in want and full(want[p]['전']) != diff_cells[p][0]]
unchanged = [p for p in want if p not in diff_cells]
R['칸'] = dict(바뀐칸=len(diff_cells), 목록칸=len(want), 목록밖변경=len(outside), 목록밖예=outside[:10], 후불일치=len(mism), 후불일치예=mism[:10],
              전불일치=len(pre_mism), 전불일치예=pre_mism[:10], 목록인데안바뀜=len(unchanged), 안바뀜예=unchanged[:10])
R['전_종류(백업)'] = dict(collections.Counter(nm(a) for a, b in diff_cells.values()).most_common())
R['전_물잠김'] = sum(1 for a, b in diff_cells.values() if 'waterlogged=true' in a)
R['후_종류(정본)'] = dict(collections.Counter(nm(b) for a, b in diff_cells.values()).most_common())
# 블록 엔티티가 필요한 블록이 '후'에 있나
NEED_BE = ('chest', 'barrel', 'sign', 'furnace', 'smoker', 'hopper', 'spawner', 'banner', 'bed', 'bell', 'campfire', 'lectern', 'beehive', 'bee_nest', 'skull', 'head',
           'shulker_box', 'dispenser', 'dropper', 'brewing_stand', 'enchanting_table', 'jukebox', 'decorated_pot', 'chiseled_bookshelf', 'crafter', 'vault', 'trial_spawner', 'conduit', 'beacon', 'shelf')
R['후_엔티티필요블록'] = [(*p, b) for p, (a, b) in diff_cells.items() if any(t in nm(b) for t in NEED_BE)]
R['전_엔티티있던블록'] = [(*p, a) for p, (a, b) in diff_cells.items() if any(t in nm(a) for t in NEED_BE)]
xs = [p[0] for p in diff_cells]; ys = [p[1] for p in diff_cells]; zs = [p[2] for p in diff_cells]
R['바뀐칸_범위'] = dict(x=(min(xs), max(xs)), y=(min(ys), max(ys)), z=(min(zs), max(zs)))
R['후_최고Y_공기아님'] = max(p[1] for p, (a, b) in diff_cells.items() if not nm(b).endswith('air'))
json.dump(R, open(OUT/'s1_차이.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in R.items() if k not in ('블록엔티티', '청크_상태')}, ensure_ascii=False, default=str, indent=0))
print('엔티티 변화 청크:', [b for b in be_report if b['없어짐'] or b['생김']])
print('청크 상태 예:', R.get('청크_상태', [])[:2])
