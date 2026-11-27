"""12-7 검사: 결과 설계도 16개를 파일에서 다시 읽어 building-qa 검사 전부 + 12-0 덧검사 + 26.2 이름 + 왕복 + 전/후 칸 비교.
light 구멍: 원래 검사기와 보정판 두 번 돌려 차이를 적는다. python -I -X utf8 check7.py [light]  → 검사7.json (light = 전체 설계도 문 검사 비교도)"""
import sys, os, json, glob, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib7 import *  # noqa
import check09, climbcheck, passcheck as PC, entrycheck as E, leakcheck, rules, stairmix, windowplan  # noqa
import work, work2  # noqa
import gen as G  # noqa (색)

NEW = {'bt_az_alchemy': src_path('bt_az_alchemy'), 'bt_az_shop_obsidian': src_path('bt_az_shop_obsidian'), 'bt_aka_h5_beacon': None,
       'bt_vol_stack_시안2': os.path.join(P3, 'schem', 'bt_vol_stack_시안.schem')}
PATCH = ['bt_sp3_p13_alchemy', 'bt_sp3_p21_arcade', 'bt_sp3_p5_lighthouse', 'bt_sp3_p4_shop_tea', 'bt_sp3_p2_trade', 'bt_des3_d6_alchemy',
         'bt_des3_d15_shrine', 'bt_des3_d8_house_dome', 'bt_lob10_s4_guild_o', 'bt_elf_e2_stump_big', 'bt_sp3_p1_powerplant', 'bt_sp_p11_base']
TOPS = {'bt_aka_h5_beacon': (4, -7, 42), 'bt_vol_stack_시안2': None}
JB = jar_blocks()
PROPS = os.path.join(P3, '_속성기준.json')


def measure(B, key):
    r = {}
    c = check09.check(dict(B), key)
    for k in ('문문제', '유리판', '사다리', '다락문', '비대칭면', '원형문제', '반칸틈', '어두운층', '뜬블록', '굴뚝', '창없는방', '창칸'):
        v = c.get(k)
        r[k] = len(v) if isinstance(v, list) else v
    r['문문제예'] = c.get('문문제예'); r['창없는방예'] = c.get('창없는방예'); r['큰배치'] = c.get('큰배치', False)
    cr = climbcheck.report(B, rooms_too=len(B) <= 60000)
    r['오르기(못 닿는 방·사다리·계단)'] = [len(cr['못닿는방']), len(cr['사다리']), len(cr['계단'])]
    r['오르기예'] = {k: v[:2] for k, v in cr.items() if isinstance(v, list) and v}
    ymax = max(p[1] for p in B)
    j, two, up = work.door_extra(B, ymax)
    r['문 앞뒤 둘째 칸 막힘'] = len(two); r['위층 바깥문 발판 없음'] = len(up)
    r['바깥문 점프 없이 못 닿음'] = len(work2.door_jump(B))
    runs = [len(run) for (_, _, _, run) in PC.ladders(B)]
    r['사다리 가장 긴 줄'] = max(runs) if runs else 0
    if len(B) <= 40000:
        low, high, nroom, cells = work.room_heights(B)
        r['층고 3 미만'] = len(low); r['층고 7 초과'] = len(high)
        st_ = work.stair_extra(B, cells)
        r['계단이 창 앞'] = sum(1 for s in st_ if s.get('창가림')); r['계단 벽에 안 붙음'] = sum(1 for s in st_ if s.get('벽에안붙음'))
    R = work2.nojump_reach(B)
    r['점프 없이 닿는 가장 높은 발 높이'] = max(h for (_, _, h) in R) / 2
    r['_reach'] = R
    return r


res = {}
orig_passable = E.passable
keys = list(NEW) + PATCH
only = [a for a in sys.argv[1:] if a != 'light']
for key in keys:
    if only and key not in only:
        continue
    t = time.time()
    path = os.path.join(OUT7, key + '.schem')
    S = Schem(path)
    B = S.blocks()
    ent = {'파일': path, '이름': S.name, '기준점': S.off, '크기(X·Y·Z)': [S.W, S.H, S.L], '블록': len(B)}
    ent['왕복(schemlib 로 다시 읽은 것과 같음)'] = schemlib.read_schem(path) == B
    names = {v.split('[')[0] for v in B.values()}
    ent['26.2 jar 에 없는 이름'] = sorted(names - JB)
    ent['이름·속성 검사 오류'] = schemlib.validate(sorted(set(B.values())), JAR, PROPS)[:6]
    ent['금지 블록'] = sorted(n for n in names if 'birch' in n or 'sign' in n or 'banner' in n)
    before = NEW.get(key) if key in NEW else src_path(key)
    if before:
        A = Schem(before).blocks()
        d = diff(A, B)
        ent['전 설계도'] = before; ent['전과 다른 칸'] = len(d); ent['전 블록'] = len(A)
    # 보정판(light 구멍 막음)으로 먼저, 그다음 원래 검사기
    o, fixed = fix_light()
    m_fix = measure(B, key)
    reach = m_fix.pop('_reach')
    if key == 'bt_aka_h5_beacon':
        ent['꼭대기 전망 마루에 점프 없이 닿음'] = (4, -7, 42) in reach
    if key == 'bt_vol_stack_시안2':
        ent['무너진 전망 턱(발 높이 21)에 점프 없이 닿음'] = any(h == 42 for (_, _, h) in reach)
    if key == 'bt_lob10_s4_guild_o':
        W = PC.walk_reach(B); WA = PC.walk_reach(A)
        ent['탑 다락 바닥(-13,13,-29) 닿음 전→후'] = [(-13, 13, -29) in WA, (-13, 13, -29) in W]
    for m in list(sys.modules.values()):
        if m is not None and getattr(m, 'passable', None) is fixed:
            m.passable = orig_passable
    m_org = measure(B, key); m_org.pop('_reach')
    ent['검사(보정판)'] = m_fix
    ent['원래 검사기와 다른 항목'] = {k: [m_org.get(k), m_fix.get(k)] for k in m_fix if m_org.get(k) != m_fix.get(k)}
    if before and key in PATCH and key not in ('bt_sp3_p1_powerplant', 'bt_sp_p11_base'):
        o, fixed = fix_light()
        mb = measure(A, key); mb.pop('_reach')
        for m in list(sys.modules.values()):
            if m is not None and getattr(m, 'passable', None) is fixed:
                m.passable = orig_passable
        ent['검사(전, 보정판)'] = mb
    res[key] = ent
    print(key, f'{time.time() - t:.0f}s', json.dumps({k: v for k, v in ent.items() if k not in ('검사(전, 보정판)',)}, ensure_ascii=False, default=str)[:1800], flush=True)
    if '검사(전, 보정판)' in ent:
        print('   전:', json.dumps({k: v for k, v in ent['검사(전, 보정판)'].items() if k in ('문문제', '유리판', '창없는방', '사다리', '오르기(못 닿는 방·사다리·계단)', '어두운층', '반칸틈', '뜬블록')}, ensure_ascii=False, default=str))
outp = os.path.join(HERE, '검사7.json')
old = json.load(open(outp, encoding='utf-8')) if os.path.exists(outp) else {}
old.update(res)
json.dump(old, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)

if 'light' in sys.argv:
    # light 구멍으로 놓친 문 문제가 있었는지: 설계도 전체(4만 칸 이하)에서 문 검사만 원래/보정 비교
    out = {}
    files = {}
    for d in (SCH, os.path.join(ED, '10-1', 'schem'), os.path.join(ED, '10-2', 'schem')):
        for p in glob.glob(os.path.join(d, '*.schem')):
            files.setdefault(os.path.basename(p)[:-6], p)
    n = 0
    for k, p in sorted(files.items()):
        try:
            B = schemlib.read_schem(p)
        except Exception as e:
            out[k] = {'읽기 오류': repr(e)[:80]}; continue
        if len(B) > 40000:
            continue
        if not any(('light' in v) and not any(t in v for t in ('lightning', 'pressure_plate')) for v in B.values()):
            continue
        n += 1
        a = E.door_issues(B, PC.walk_reach(B))
        o, fixed = fix_light()
        c = E.door_issues(B, PC.walk_reach(B))
        j, two, up = work.door_extra(B, max(q[1] for q in B))
        for m in list(sys.modules.values()):
            if m is not None and getattr(m, 'passable', None) is fixed:
                m.passable = orig_passable
        j0, two0, up0 = work.door_extra(B, max(q[1] for q in B))
        if len(a) != len(c) or len(two) != len(two0):
            out[k] = {'문문제 원래→보정': [len(a), len(c)], '보정판 예': [(x[0], x[1], x[3]) for x in c[:3]], '문 앞뒤 둘째 칸 원래→보정': [len(two0), len(two)],
                      '둘째 칸 예': [(t['문'], t['칸'], t['블록']) for t in two[:3]]}
            print('light', k, out[k], flush=True)
    json.dump({'light 블록 있는 건물 수(4만 칸 이하)': n, '차이': out}, open(os.path.join(HERE, 'light구멍.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('light 블록 있는 건물', n, '차이 나는 건물', len(out))
