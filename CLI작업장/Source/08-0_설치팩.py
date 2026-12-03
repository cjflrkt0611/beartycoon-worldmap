"""08-0 설치 데이터팩(bt_place): WorldEdit 설계도 + 레아루카리아 → 게임 구조물 파일(48×48 조각) + 게임 안 배치 도구.
09-3(11/23): 유령 미리보기(block_display 겉껍질), 둘레 5칸 정리(+비탈, 기존 설치 상자 제외), 짧은 이름, 대화창(G·ESC·지팡이 F/Q),
        겹침 경고·땅 높이 맞추기·좌우 뒤집기·줄지어 놓기·기록에서 이동/되돌리기·즐겨찾기·진행률.
게임 안: 채팅 메뉴에서 건물 고르기 → 바라보는 쪽 2칸 앞에 노란 점 윤곽(바닥)·흰 모서리 기둥(높이)·초록 정면 표시
        → 앞/뒤/왼/오/위/아래·돌리기·내 앞으로 → [설치] → [설치 확정] → /place template 로 조각을 몇 틱씩 나눠 놓음(그 구역 강제 로드)
        → 설치 기록은 세계 저장(data/bt_place/command_storage.dat, log)에 남음 → 지형 다듬기 도구(08-1)가 읽음.
포함 칸: 건물 블록 전부 + 건물 기둥(블록이 하나라도 있는 열)의 기준 높이 위 빈칸(열 꼭대기+2까지, 나무·길·땅을 걷어냄)
        + 기준 높이 아래에서 상자 옆·바닥과 이어지지 않은 빈칸(지하 방·무덤방). 그 밖은 건드리지 않음.
기준점: WorldEdit 붙이기와 같음(설계도 Offset: 앞쪽 가운데, 발 높이). 레아루카리아: 07-0C 맵 자리 시점(1891,67,4699), 정면 남향 → 기본 180° 돌림.
실행: python -I Source/08-0_설치팩.py [세계 폴더 …]"""
import os, sys, gzip, json, re, struct, shutil, pickle, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
OUT = WS/'Editing'/'08-0_설치팩'/'bt_place'
DV = 4903; NS = 'bt_place'; ST = 'bt_place:s'; TILE = 48
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
GROUPS = [('lob', '로비'), ('hero', '로비'), ('vol', '화산'), ('aka', '바다'), ('mel', '바다'), ('sp', '스팀'), ('wind', '바람'), ('elf', '엘프'),
          ('des', '사막'), ('ruin', '유적'), ('way', '경유 구조물'), ('watchtower', '경유 구조물'), ('shrine', '경유 구조물'),
          ('sluice', '경유 구조물'), ('brokenbridge', '경유 구조물'), ('emblem', '오브제'),
          ('az', '아즈텍'), ('kd', '옛 왕국'), ('maya', '바람'), ('raya', '레아루카리아'), ('snow', '설원')]   # 14-1(12/04): 설원 신전·교회 따로(지형 없이)   # 13-1(12/01): 마야·마추픽추 바람마을   # 12-0(11/27 B1-A): 아즈텍·옛 왕국 묶음 추가
CATS = []
for _, g in GROUPS:
    if g not in CATS: CATS.append(g)
def group_of(fn):
    s = fn[3:]
    for p, g in GROUPS:
        if s.startswith(p): return g
    return None
# ---------------------------------------------------------------- NBT 쓰기
P3 = lambda v: struct.pack('>i', int(v))
def nlist_int(vs): return (9, (3, [P3(v) for v in vs]))
def nlist_dbl(vs): return (9, (6, [struct.pack('>d', float(v)) for v in vs]))
def parse_state(k):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', k)
    name = m.group(1) if ':' in m.group(1) else 'minecraft:'+m.group(1)
    props = dict(p.split('=', 1) for p in m.group(2).split(',')) if m.group(2) else {}
    return name, props
PRE = (b'\x09' + struct.pack('>H', 3) + b'pos' + b'\x03' + struct.pack('>i', 3))
MID = (b'\x03' + struct.pack('>H', 5) + b'state')
def blocks_bytes(pos, st):
    """pos (N,3) int, st (N,) 팔레트 번호 → 항목 몸통들(각 36바이트)"""
    N = len(st); a = np.zeros((N, 36), np.uint8)
    a[:, 0:len(PRE)] = np.frombuffer(PRE, np.uint8)
    a[:, 11:23] = np.ascontiguousarray(pos.astype('>i4')).view(np.uint8).reshape(N, 12)
    a[:, 23:31] = np.frombuffer(MID, np.uint8)
    a[:, 31:35] = np.ascontiguousarray(st.astype('>i4')).view(np.uint8).reshape(N, 4)
    a[:, 35] = 0
    return a.tobytes()
def write_structure(path, size, palette, pos, st, bent, ents):
    """bent: {(x,y,z): nbt dict} (조각 기준), ents: [(pos3 float, bpos3 int, nbt dict)]"""
    keep = np.ones(len(st), bool); extra = []
    if bent:
        idx = {tuple(p): i for i, p in enumerate(pos.tolist())}
        for p, nb in bent.items():
            i = idx.get(p)
            if i is None: continue
            keep[i] = False; out = []
            io._wr(out, 10, {'pos': nlist_int(p), 'state': (3, P3(st[i])), 'nbt': (10, nb)}); extra.append(b''.join(out))
    body = blocks_bytes(pos[keep], st[keep])
    n = int(keep.sum())+len(extra)
    out = [b'\x0a', struct.pack('>H', 0)]
    rest = {'DataVersion': (3, P3(DV)), 'size': nlist_int(size),
            'palette': (9, (10, [dict({'Name': (8, nm)}, **({'Properties': (10, {k: (8, v) for k, v in pr.items()})} if pr else {})) for nm, pr in palette])),
            'entities': (9, (10, [{'pos': nlist_dbl(p), 'blockPos': nlist_int(b), 'nbt': (10, nb)} for p, b, nb in ents]))}
    for k, (t, v) in rest.items():
        e = k.encode(); out.append(struct.pack('>bH', t, len(e))); out.append(e); io._wr(out, t, v)
    out.append(b'\x09' + struct.pack('>H', 6) + b'blocks' + b'\x0a' + struct.pack('>i', n)); out.append(body); out += extra
    out.append(b'\x00')
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, 'wb', compresslevel=6) as f: f.write(b''.join(out))
# ---------------------------------------------------------------- 설계도 읽기
def varints(b):
    a = np.frombuffer(b, np.uint8)
    end = (a & 0x80) == 0
    gid = np.r_[0, np.cumsum(end)[:-1]]
    start = np.r_[0, np.nonzero(end)[0][:-1]+1]
    posin = np.arange(len(a))-start[gid]
    v = np.bincount(gid, weights=((a & 0x7f).astype(np.float64)*(2.0**(7*posin))), minlength=int(end.sum()))
    return v.astype(np.int64)
def load_schem(f):
    _, r = io.parse(gzip.decompress(f.read_bytes()))
    if 'Schematic' in r: r = r['Schematic'][1]
    W, H, L = io.gint(r, 'Width'), io.gint(r, 'Height'), io.gint(r, 'Length')
    off = struct.unpack('>3i', r['Offset'][1])
    pal = {io.gint(r['Palette'][1], k): k for k in r['Palette'][1]}
    keys = [pal[i] for i in range(max(pal)+1)]
    V = varints(r['BlockData'][1])[:W*H*L].reshape(H, L, W).astype(np.int32)
    md = r.get('Metadata', (10, {}))[1]
    name = md['Name'][1] if 'Name' in md else f.stem
    a = (-off[0], -off[1], L-1)          # 기준점(발 칸): 가로·높이는 설계도 Offset, 앞뒤는 늘 정면 가장자리(가운데 기준 설계도도 앞에 펼쳐지게)
    return dict(V=V, keys=keys, a=a, label=name, rb=0, bent={}, ents=[])
def load_raya():
    D = np.load(WS/'Editing/07-0C_칸.npz', allow_pickle=True)
    keys = [str(k) for k in D['keys']]
    mx, my, mz, stt = D['mx'], D['my'], D['mz'], D['st']
    x0, y0, z0 = mx.min(), my.min(), mz.min()
    W, H, L = mx.max()-x0+1, my.max()-y0+1, mz.max()-z0+1
    keys = keys+['minecraft:structure_void']; VOID = len(keys)-1
    V = np.full((H, L, W), VOID, np.int32); V[my-y0, mz-z0, mx-x0] = stt
    bent = {}
    for e in pickle.load(open(WS/'Editing/07-0C_블록엔티티.pkl', 'rb')):
        x, y, z = io.gint(e, 'x')-x0, io.gint(e, 'y')-y0, io.gint(e, 'z')-z0
        bent[(x, y, z)] = {k: v for k, v in e.items() if k not in ('x', 'y', 'z', 'keepPacked')}
    ents = []
    for e in pickle.load(open(WS/'Editing/07-0C_엔티티.pkl', 'rb')):
        p = [struct.unpack('>d', v)[0] for v in e['Pos'][1][1]]
        ents.append(([p[0]-x0, p[1]-y0, p[2]-z0], {k: v for k, v in e.items() if k not in ('UUID', 'Pos')}))
    return dict(V=V, keys=keys, a=(1891-x0, 67-y0, 4699-z0), label='레아루카리아(마술학원·수도교·북쪽 마을)', rb=2, bent=bent, ents=ents, explicit=True)
# ---------------------------------------------------------------- 포함 칸
AIRN = ('minecraft:air', 'minecraft:cave_air', 'minecraft:void_air')
def include_mask(B):
    V = B['V']; keys = B['keys']; H, L, W = V.shape; ax, ay, az = B['a']
    isair = np.array([k.split('[')[0] in AIRN for k in keys]); isvoid = np.array([k.startswith('minecraft:structure_void') for k in keys])
    air = isair[V]; void = isvoid[V]; solid = ~air & ~void
    if B.get('explicit'): return ~void, solid
    F = solid.any(0)
    top = np.where(F, H-1-np.argmax(solid[::-1], 0), -1)
    yy = np.arange(H)[:, None, None]
    inc = solid.copy()
    ay_ = int(np.clip(ay, 0, H))
    inc |= air & F[None] & (yy >= ay_) & (yy <= top[None]+2)
    if ay_ > 0:
        below = air[:ay_]
        lab, n = nd.label(below)
        if n:
            bd = set(np.unique(np.r_[lab[:, 0, :].ravel(), lab[:, -1, :].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel(), lab[0].ravel()]).tolist())
            enc = below & ~np.isin(lab, list(bd))
            inc[:ay_] |= enc & F[None]
    return inc, solid
# ---------------------------------------------------------------- 돌림·뒤집기
def rot(x, z, R):
    return [(x, z), (-z, x), (-x, -z), (z, -x)][R % 4]
def T(x, z, R, m):
    return rot(-x if m else x, z, R)
RNAME = ['none', 'clockwise_90', '180', 'counterclockwise_90']
GMS = ['a', 'm']                                       # a = 그대로, m = 좌우 뒤집기(/place template … front_back = x 뒤집기)
DIRW = {(0, 1): '남쪽', (-1, 0): '서쪽', (0, -1): '북쪽', (1, 0): '동쪽'}
def fmt(v):
    v = round(float(v), 3)
    return str(int(v)) if v == int(v) else ('%.3f' % v).rstrip('0').rstrip('.')
def tbox(x1, z1, x2, z2, R, m):
    """국소(기준 칸 기준) 직사각형 → 돌림·뒤집기 뒤 (x1,z1,x2,z2)"""
    a = T(x1, z1, R, m); b = T(x2, z2, R, m)
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])
def rects(M):
    """2D 마스크(L,W) → 겹치지 않는 직사각형 [(x1,z1,x2,z2)] (행마다 구간, 같은 구간이 이어지면 합침)"""
    out = []; open_ = {}
    for z in range(M.shape[0] + 1):
        runs = set()
        if z < M.shape[0]:
            row = np.r_[False, M[z], False].astype(np.int8); d = np.diff(row)
            for s, e in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]): runs.add((int(s), int(e) - 1))
        for k in list(open_):
            if k not in runs: out.append((k[0], open_[k], k[1], z - 1)); del open_[k]
        for k in runs:
            if k not in open_: open_[k] = z
    return out
def split_vol(x1, z1, x2, z2, y1, y2, lim=32768):
    """채우기 한 번 한도(32768칸) 안으로 나눔"""
    out = []
    for qx in range(x1, x2 + 1, 64):
        for qz in range(z1, z2 + 1, 64):
            ax2, az2 = min(qx + 63, x2), min(qz + 63, z2)
            area = (ax2 - qx + 1) * (az2 - qz + 1); dy = max(1, lim // area)
            for qy in range(y1, y2 + 1, dy):
                out.append((qx, qy, qz, ax2, min(qy + dy - 1, y2), az2))
    return out
# ---------------------------------------------------------------- 짧은 이름(11/23, 메뉴·도감·설치 기록 공통)
SHORT = {
    'raya': '레아루카리아',
    'bt_maya_great_temple': '바람신 대신전', 'bt_maya_house_s': '작은 돌집', 'bt_maya_house_m': '중간 돌집', 'bt_maya_house_l': '마당 돌집',
    'bt_maya_terrace': '계단밭 마을', 'bt_maya_shrine': '하늘 사당',
    'bt_maya_sky_temple': '바람 하늘 신전', 'bt_maya_trade': '교역소', 'bt_maya_smithy': '대장간', 'bt_maya_kitchen': '부엌집', 'bt_maya_alchemy': '약초 연구소', 'bt_maya_shop': '상점', 'bt_maya_granary': '곡물 창고', 'bt_maya_gate': '마을 문', 'bt_maya_watchtower': '바람 망루', 'bt_maya_fountain': '물길 샘', 'bt_maya_observatory': '달 관측소', 'bt_maya_inn': '여관', 'bt_maya_hall': '장로 회관', 'bt_maya_weaver': '직조 공방', 'bt_maya_pottery': '도자기 공방', 'bt_maya_llama': '라마 우리', 'bt_maya_library': '바람 서고', 'bt_maya_glider': '활공 발판', 'bt_maya_condor': '콘도르 석상', 'bt_maya_sunplaza': '해 광장', 'bt_maya_belltower': '바람 종탑', 'bt_snow_sanctum': '거대 기둥 성소', 'bt_snow_cathedral': '쌍탑 교회',
    'bt_aka_h1_fisher': '어부의 집', 'bt_aka_h2_netshed': '그물 창고', 'bt_aka_h3_lodge': '낚시 산장', 'bt_aka_h4_smoke': '훈제실',
    'bt_mel_h1_small': '작은 오두막', 'bt_mel_h2_wrap': '두른 마루 오두막', 'bt_mel_h3_l': 'ㄱ자 오두막', 'bt_mel_h4_loft': '다락 오두막',
    'bt_mel_h5_lookout': '망대 오두막', 'bt_mel_h6_long': '긴 오두막',
    'bt_brokenbridge_a': '무너진 다리 1', 'bt_brokenbridge_b': '무너진 다리 2', 'bt_shrine_a': '도로 사당 1', 'bt_shrine_b': '도로 사당 2',
    'bt_sluice_a': '수로 폐허 1', 'bt_sluice_b': '수로 폐허 2', 'bt_watchtower_a': '전망 망루 1', 'bt_watchtower_b': '전망 망루 2',
    'bt_waystone_a': '표석 1', 'bt_waystone_b': '표석 2',
    'bt_des3_c_hideout': '도적 협곡 은신처', 'bt_des3_d10_bath': '목욕탕', 'bt_des3_d11_windcatcher': '바람탑 집', 'bt_des3_d12_inn': '여관',
    'bt_des3_d13_garden': '야자 정원', 'bt_des3_d14_gate': '마을 문', 'bt_des3_d15_shrine': '사당', 'bt_des3_d1_trade': '교역소',
    'bt_des3_d2_shop_fabric': '천 가게', 'bt_des3_d3_shop_spice': '향신료 가게', 'bt_des3_d4_kitchen': '화덕 요리장', 'bt_des3_d5_smithy': '대장간',
    'bt_des3_d6_alchemy': '연금술 공방', 'bt_des3_d7_oasis': '오아시스 정자', 'bt_des3_d8_house_dome': '둥근 지붕 집', 'bt_des3_d9_house_court': '안뜰 집',
    'bt_des4_pyr_great': '큰 피라미드', 'bt_des4_pyr_lesser': '작은 피라미드', 'bt_des_c1_chief_tent': '도적 두목 천막', 'bt_des_c2_tent_row': '도적 천막 숙소',
    'bt_des_c3_palisade_gate': '도적 목책 관문', 'bt_des_c4_lookout': '도적 망루', 'bt_des_c5_loot': '도적 약탈품 창고', 'bt_des_oasis_lake': '오아시스 호수',
    'bt_elf_e1_stump': '그루터기 집', 'bt_elf_e2_stump_big': '큰 그루터기 집', 'bt_elf_e3_twin_stump': '두 그루터기 집', 'bt_elf_e4_treehouse': '나무 위 오두막',
    'bt_elf_e5_twin_treehouse': '쌍둥이 나무집', 'bt_elf_e6_log_burrow': '통나무 집', 'bt_elf_e7_mushroom': '버섯 지붕 집', 'bt_elf_e8_moss_mound': '이끼 언덕 집',
    'bt_elf_e9_creek_stump': '개울가 그루터기', 'bt_elf_e10_lookout': '나무 위 망루',
    'bt_emblem_alchemy': '연금술 큰', 'bt_emblem_alchemy_small': '연금술 작은', 'bt_emblem_kitchen': '요리 큰', 'bt_emblem_kitchen_small': '요리 작은',
    'bt_emblem_shop': '상점 큰', 'bt_emblem_shop_small': '상점 작은', 'bt_emblem_smithy': '대장간 큰', 'bt_emblem_smithy_small': '대장간 작은',
    'bt_emblem_trade': '무역 큰', 'bt_emblem_trade_small': '무역 작은',
    'bt_hero_statue_e': '용사 동상 동', 'bt_hero_statue_n': '용사 동상 북', 'bt_hero_statue_s': '용사 동상 남', 'bt_hero_statue_w': '용사 동상 서',
    'bt_lob10_h1_cottage': '박공집', 'bt_lob10_h2_l_house': 'ㄱ자 집', 'bt_lob10_h3_t_tower': '탑 집', 'bt_lob10_h4_veranda': '베란다 집',
    'bt_lob10_h5_mansard': '망사르드 집', 'bt_lob10_h6_manor': '큰 저택', 'bt_lob10_h7_townhouse': '좁은 집', 'bt_lob10_h8_twin_gable': '쌍둥이 박공집',
    'bt_lob10_s10_market_u': 'ㄷ자 시장 회랑', 'bt_lob10_s11_h_library': 'H자 도서관', 'bt_lob10_s12_kitchen_t': 'ㅗ자 큰 식당', 'bt_lob10_s13_e_workshops': 'E자 공방',
    'bt_lob10_s14_keep': '탑 본채', 'bt_lob10_s15_twin_bridge': '쌍둥이 동', 'bt_lob10_s16_gatehouse': 'ㄴ자 문루', 'bt_lob10_s17_mansion_o': 'ㅁ자 저택',
    'bt_lob10_s18_u_towers': 'ㄷ자 쌍탑 학당', 'bt_lob10_s19_terrace': '계단식 세 동', 'bt_lob10_s1_corner_shop': 'ㄱ자 상점', 'bt_lob10_s20_warehouse_l': 'ㄱ자 창고',
    'bt_lob10_s2_l_inn': 'ㄴ자 여관', 'bt_lob10_s3_trade_u': 'ㄷ자 교역관', 'bt_lob10_s4_guild_o': 'ㅁ자 길드 회관', 'bt_lob10_s5_smithy_t': 'T자 대장간',
    'bt_lob10_s6_cross_hall': '십자 시청', 'bt_lob10_s7_z_row': 'Z자 연립', 'bt_lob10_s8_step_house': '엇갈린 큰 집', 'bt_lob10_s9_alchemy_l': 'ㄱ자 연금술 연구소',
    'bt_lob11_fountain': '광장 분수', 'bt_lob11_town': '시가지', 'bt_lob6_stable': '천막 마굿간', 'bt_lob6_terraced_wheat': '계단식 밀밭',
    'bt_lob7_entry_tower4': '진입로 망루', 'bt_lob7_entry_windmill3': '진입로 풍차',
    'bt_ruin5_hyrule': '평야 성터', 'bt_ruin5_snow_mohgwyn': '설원 모그윈 왕조',
    'bt_sp3_p10_watertower': '급수탑', 'bt_sp3_p12_smithy': '증기 대장간', 'bt_sp3_p13_alchemy': '증류 연구소', 'bt_sp3_p14_kitchen': '선원 식당',
    'bt_sp3_p15_warehouse': '부두 창고', 'bt_sp3_p16_drydock': '수리 도크', 'bt_sp3_p17_observatory': '관측소', 'bt_sp3_p18_telegraph': '무선 전신탑',
    'bt_sp3_p19_engineer': '기술자의 집', 'bt_sp3_p1_powerplant': '발전소', 'bt_sp3_p20_subhangar': '잠수정 격납고', 'bt_sp3_p21_arcade': '시장 아케이드',
    'bt_sp3_p2_trade': '교역소', 'bt_sp3_p3_shop_parts': '부품 상점', 'bt_sp3_p4_shop_tea': '찻집', 'bt_sp3_p5_lighthouse': '등대',
    'bt_sp3_p6_mooring': '비행선 계류탑', 'bt_sp3_p7_clock': '시계탑', 'bt_sp3_p8_foundry': '주조 공방', 'bt_sp3_p9_row': '연립주택', 'bt_sp_p11_base': '부유 기지',
    'bt_vol_s10_winepress': '포도주 압착장', 'bt_vol_s1_house_blast': '폭발 맞은 집', 'bt_vol_s2_house_buried': '재에 묻힌 집', 'bt_vol_s3_colonnade': '열주 잔해',
    'bt_vol_s4_aqueduct': '수도교 잔해', 'bt_vol_s5_tomb': '길가 무덤', 'bt_vol_s6_crater': '화산탄 자리', 'bt_vol_s7_fountain': '길가 분수',
    'bt_vol_s8_tower_stump': '무너진 감시탑', 'bt_vol_s9_horrea': '곡물 창고', 'bt_vol_v10_baths': '목욕탕', 'bt_vol_v1_trade': '교역소',
    'bt_vol_v2_shop_food': '음식 판매대', 'bt_vol_v3_shop_bakery': '빵집', 'bt_vol_v4_temple': '신전', 'bt_vol_v5_domus': '저택', 'bt_vol_v6_gate': '성문',
    'bt_vol_v7_smithy': '대장간', 'bt_vol_v8_alchemy': '연금술 연구소', 'bt_vol_v9_kitchen': '공동 취사장',
    'bt_way2_w10_coach_stop': '마차 정류장', 'bt_way2_w11_pilgrim_altar': '순례자 제단', 'bt_way2_w12_checkpoint': '검문 초소', 'bt_way2_w13_stone_circle': '거석 고리',
    'bt_way2_w14_hut': '여행자 오두막', 'bt_way2_w15_waterwheel': '물레방아', 'bt_way2_w1_signpost': '갈림길 이정표', 'bt_way2_w2_well': '길가 우물',
    'bt_way2_w3_pavilion': '쉼터 정자', 'bt_way2_w4_camp': '여행자 야영지', 'bt_way2_w5_stone_bridge': '돌 아치 다리', 'bt_way2_w6_plank_bridge': '나무 다리',
    'bt_way2_w7_statue': '기사 성상', 'bt_way2_w8_cairn': '돌무덤', 'bt_way2_w9_ruin_arch': '폐허 아치 문',
    'bt_wind3_w10_library': '경전 서고', 'bt_wind3_w11_bell': '종루', 'bt_wind3_w12_gate': '산문', 'bt_wind3_w13_meditation': '명상 정자',
    'bt_wind3_w14_stable': '마구간', 'bt_wind3_w15_wind_tower': '바퀴 탑', 'bt_wind3_w16_wheel_gallery': '마니차 회랑', 'bt_wind3_w17_house': '마을 집',
    'bt_wind3_w18_lookout': '전망대', 'bt_wind3_w19_granary': '곡물 창고', 'bt_wind3_w1_trade': '교역소', 'bt_wind3_w20_glider': '활공 발판',
    'bt_wind3_w2_shop_incense': '향 가게', 'bt_wind3_w3_shop_kite': '연 가게', 'bt_wind3_w4_kitchen': '공양간', 'bt_wind3_w5_smithy': '대장간',
    'bt_wind3_w6_alchemy': '약초 연구소', 'bt_wind3_w7_pagoda': '5층 탑', 'bt_wind3_w8_stupa': '큰 불탑', 'bt_wind3_w9_dorm': '승려 숙소',
    'bt_wind_monastery': '수도원 원본', 'bt_wind_monastery_ground': '수도원 지면형', 'bt_wind_monastery_자작3차': '큰 수도원',
}
# 12-0(11/27): 시가지 10차·수도원 3종은 설계도 폴더에서도 뺌(휴지통, D1-A). 쌍둥이 신전은 대사원 확정 전까지 메뉴에서만 뺌(C7-B, 파일은 남김)
DROP = {'bt_az_twin_temple': '대사원을 기다림(12-0 C7-B, 11/27)'}
def short_name(stem, old):
    if stem in SHORT: return SHORT[stem]
    s = re.sub(r'\s*\(.*?\)', '', old); s = re.sub(r'\s*\d+차', '', s); s = re.sub(r'^[가-힣]+ \d+\. ', '', s)
    return s.strip()[:12]
# ---------------------------------------------------------------- 유령(겉껍질 block_display)
GCAP = 1500
NOVOTE = ('chest', 'sign', 'banner', 'head', 'skull', 'bed', 'water', 'lava', 'decorated_pot', 'conduit', 'shulker_box', 'barrier', 'light', 'structure_void',
          'bubble_column', 'end_gateway', 'end_portal', 'moving_piston', 'fire')
SLOPE = 25        # 둘레 자연 비탈 최대 거리(칸)
YARD = 3          # 11-4 안 A: 마당(바닥 높이로 평평) 거리 5 → 3칸
WMIN, WMAX = 6, SLOPE - YARD   # 방향별 비탈 폭 범위(칸): 높이 차 × 1.6
GCAP1 = 5000      # 1칸 그대로(블록 모양·방향까지) 띄울 겉면 칸 상한(11/25 사용자 "블럭 비율·집 형태가 잘 안 보임")
PARTIAL = ('_stairs', '_slab', '_fence', '_pane', '_wall', '_door', '_trapdoor', '_carpet', '_button', '_pressure_plate', '_sign', 'torch', 'lantern', 'chain', 'bars', 'rod', 'candle')
def mirror_props(props):
    """좌우(x) 뒤집기에 맞춘 블록 상태"""
    sw = {'east': 'west', 'west': 'east'}
    out = {}
    for k, v in props.items():
        if k == 'facing': v = sw.get(v, v)
        elif k == 'rotation': v = str((16 - int(v)) % 16)
        elif k == 'shape':
            v = {'inner_left': 'inner_right', 'inner_right': 'inner_left', 'outer_left': 'outer_right', 'outer_right': 'outer_left',
                 'ascending_east': 'ascending_west', 'ascending_west': 'ascending_east', 'north_east': 'north_west', 'north_west': 'north_east',
                 'south_east': 'south_west', 'south_west': 'south_east'}.get(v, v)
        elif k == 'hinge': v = {'left': 'right', 'right': 'left'}.get(v, v)
        elif k == 'type' and v in ('left', 'right'): v = {'left': 'right', 'right': 'left'}[v]
        if k in ('east', 'west'): k = sw[k]
        out[k] = v
    return out
def bstate(name, props):
    n = name.replace('minecraft:', '')
    return '{Name:"' + n + '"' + (',Properties:{' + ','.join(f'{k}:"{v}"' for k, v in sorted(props.items())) + '}' if props else '') + '}'
def outside_air(occ):
    pad = np.pad(~occ, 1, constant_values=True)
    lab, _ = nd.label(pad)
    o = np.isin(lab, np.unique(np.r_[lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))
    return o[1:-1, 1:-1, 1:-1] & ~occ
def ghost(B, solid):
    """겉면 블록 → [(상태, 뒤집은 상태, lx, ly, lz, 종류 0보통/1묻힘/2문)], 묶음 크기 s, 문 [(lx, ly, lz, 바깥 방향 dx, dz)]"""
    V = B['V']; keys = B['keys']; H, L, W = V.shape; ax, ay, az = B['a']
    base = [k.split('[')[0].replace('minecraft:', '') for k in keys]
    vote_ok = np.array([not any(t in b for t in NOVOTE) for b in base])
    full = np.array([not any(t in b for t in PARTIAL) for b in base])
    isdoor = np.array([('_door' in b) for b in base])
    lower = np.array([('half=lower' in k) for k in keys])
    out1 = outside_air(solid)
    shell1 = solid & nd.binary_dilation(out1, structure=nd.generate_binary_structure(3, 1))
    # 문(아래 칸): 바깥 공기와 맞닿은 쪽을 바깥 방향으로
    doors = []
    for y, z, x in np.argwhere((isdoor & lower)[V]):
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            xx, zz = x + dx, z + dz
            if not (0 <= xx < W and 0 <= zz < L) or out1[y, zz, xx]:
                doors.append((int(x - ax), int(y - ay), int(z - az), dx, dz)); break
    cells = []
    if shell1.sum() <= GCAP1:
        for y, z, x in np.argwhere(shell1):
            k = int(V[y, z, x])
            if not vote_ok[k]: continue
            nm, pr = parse_state(keys[k])
            kind = 2 if isdoor[k] else (1 if y - ay < 0 else 0)
            cells.append((bstate(nm, pr), bstate(nm, mirror_props(pr)), int(x - ax), int(y - ay), int(z - az), kind))
        return 1, cells, doors[:8]
    longest = max(W, L, H)
    s = 2 if longest <= 160 else 4
    while True:
        Hc, Lc, Wc = -(-H // s), -(-L // s), -(-W // s)
        P = np.zeros((Hc * s, Lc * s, Wc * s), np.float32); P[:H, :L, :W] = solid
        occ = P.reshape(Hc, s, Lc, s, Wc, s).mean((1, 3, 5)) >= 0.2
        shell = occ & nd.binary_dilation(outside_air(occ), structure=nd.generate_binary_structure(3, 1))
        if shell.sum() <= GCAP or s >= 32: break
        s *= 2
    for cy, cz, cx in np.argwhere(shell):
        sub = V[cy * s:cy * s + s, cz * s:cz * s + s, cx * s:cx * s + s]; sm = solid[cy * s:cy * s + s, cz * s:cz * s + s, cx * s:cx * s + s]
        ks = sub[sm & vote_ok[sub]]
        if len(ks) == 0: continue
        kf = ks[full[ks]]                      # 묶음 칸은 꽉 찬 블록(계단·반블록 말고) 재질 우선
        b = base[int(np.bincount(kf if len(kf) else ks).argmax())]
        lx, ly, lz = cx * s - ax, cy * s - ay, cz * s - az
        kind = 2 if isdoor[sub[sm]].any() else (1 if ly + s <= 0 else 0)
        st = '{Name:"' + b + '"}'
        cells.append((st, st, int(lx), int(ly), int(lz), kind))
    return s, cells, doors[:8]
# ---------------------------------------------------------------- 지면 블록(11/25 사용자 "낚시터처럼 지면까지 든 건물은 지면이 필요 없음")
# 바닥 높이 아래의 자연 블록 덩어리 가운데 설계도 바닥·가장자리와 이어진 것 + 그 위 풀·꽃 = 지면. 설치 창 [지면: 빼기/넣기]
NATG = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'pale_moss_block', 'sand', 'red_sand', 'gravel', 'clay', 'mud',
        'muddy_mangrove_roots', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'deepslate', 'calcite', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant',
        'snow_block', 'powder_snow', 'suspicious_sand', 'suspicious_gravel'}
GPLANT = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'snow', 'lily_pad',
          'sugar_cane', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower',
          'lily_of_the_valley', 'sunflower', 'lilac', 'rose_bush', 'peony', 'pink_petals', 'wildflowers', 'moss_carpet', 'sweet_berry_bush'}
DEFAULT_GND = {'bt_des_oasis_lake', 'bt_lob6_terraced_wheat', 'bt_lob11_fountain', 'bt_lob11_town', 'bt_ruin5_hyrule', 'bt_ruin5_snow_mohgwyn', 'bt_des3_c_hideout',
               'bt_wind_monastery', 'bt_wind_monastery_ground', 'bt_wind_monastery_자작3차'}   # 지면이 곧 작품인 것은 기본 '넣기'
def ground_mask(B):
    V = B['V']; keys = B['keys']; H, L, W = V.shape; ay = B['a'][1]
    base = np.array([k.split('[')[0].replace('minecraft:', '') for k in keys])
    nat = np.isin(base, list(NATG))[V]; pl = np.isin(base, list(GPLANT))[V]
    yy = np.arange(H)[:, None, None]
    cand = nat & (yy <= ay - 1)
    lab, nl = nd.label(cand)
    if nl == 0: return np.zeros(V.shape, bool)
    ids = set(np.unique(np.r_[lab[0].ravel(), lab[:, 0, :].ravel(), lab[:, -1, :].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]).tolist()) - {0}
    Gm = np.isin(lab, list(ids))
    above = np.zeros_like(Gm); above[1:] = Gm[:-1]
    return Gm | (pl & above)
# ---------------------------------------------------------------- 건물 목록
# 12-0: 새 묶음(아즈텍·옛 왕국)은 번호 뒤쪽에 붙인다(정본 설치 기록이 쓰는 기존 번호 b001–b180이 밀리지 않게)
LATE = ('bt_aka_h5_beacon', 'bt_vol_v11_stack', 'bt_maya_sky_temple', 'bt_snow_sanctum', 'bt_snow_cathedral', 'bt_maya_trade', 'bt_maya_smithy', 'bt_maya_kitchen', 'bt_maya_alchemy', 'bt_maya_shop', 'bt_maya_granary', 'bt_maya_gate', 'bt_maya_watchtower', 'bt_maya_fountain', 'bt_maya_observatory', 'bt_maya_inn', 'bt_maya_hall', 'bt_maya_weaver', 'bt_maya_pottery', 'bt_maya_llama', 'bt_maya_library', 'bt_maya_glider', 'bt_maya_condor', 'bt_maya_sunplaza', 'bt_maya_belltower')   # 12-7(11/28): 뒤에 생긴 건물은 맨 뒤 번호로(기존 번호 유지). 새 건물은 여기에 차례로 추가
# 14-1(12/04 사용자 "이전 바람마을 건축물 폐기"): 옛 바람 부탄 양식·아즈텍·옛 바람신 대신전 설계도는 WorldEdit 폴더에서 빼서 RETIRED 로 옮김.
# 번호(b…)·메뉴 값은 그대로 두려고 팩에는 숨긴 채 넣는다(메뉴·도감에 안 보임, 이미 설치한 기록의 되돌리기·이동은 됨).
RETIRED = WS/'백업'/'14-1'/'설계도_폐기_바람'
files = sorted(list(SCH.glob('bt_*.schem')) + (list(RETIRED.glob('bt_*.schem')) if RETIRED.exists() else []), key=lambda f: (2 + LATE.index(f.stem) if f.stem in LATE else int(f.stem.startswith(('bt_az_', 'bt_kd_'))), f.name))
BL = [('raya', None)] + [(f.stem, f) for f in files if f.stem not in DROP]
if OUT.exists(): shutil.rmtree(OUT)
for _f in OUT.parent.glob('b*_발자국.npz'): _f.unlink()
FN = OUT / 'data' / NS / 'function'; STR = OUT / 'data' / NS / 'structure'; DLG = OUT / 'data' / NS / 'dialog'
NF = [0]
def w(path, lines):
    p = FN / path; p.parent.mkdir(parents=True, exist_ok=True); NF[0] += 1
    p.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
MAN = []
for bi, (stem, f) in enumerate(BL):
    g = '레아루카리아' if stem == 'raya' else group_of(stem)
    if g is None: log('묶음 없음, 뺌', stem); continue
    B = load_raya() if stem == 'raya' else load_schem(f)
    V = B['V']; H, L, W = V.shape; ax, ay, az = B['a']
    inc, solid = include_mask(B)
    keys = B['keys']
    n = f'b{len(MAN):03d}'
    G = ground_mask(B) if stem != 'raya' else np.zeros(V.shape, bool)
    hg = bool(G.sum() >= 30)
    if hg:
        V2 = V.copy(); keys2 = keys + ['minecraft:structure_void']; V2[G] = len(keys2) - 1
        inc_b, solid_b = include_mask(dict(B, V=V2, keys=keys2))
        inc_g = inc & ~inc_b
    else:
        inc_b, solid_b, inc_g = inc, solid, np.zeros(V.shape, bool)
    def make_tiles(mask, tag):
        out = []
        for tz in range(0, L, TILE):
            for tx in range(0, W, TILE):
                sub = mask[:, tz:tz + TILE, tx:tx + TILE]
                if not sub.any(): continue
                ys = np.nonzero(sub.any((1, 2)))[0]; ty0, ty1 = int(ys[0]), int(ys[-1]) + 1
                sub = sub[ty0:ty1]
                yy, zz, xx = np.nonzero(sub)
                sv = V[ty0:ty1, tz:tz + TILE, tx:tx + TILE][yy, zz, xx]
                u, inv = np.unique(sv, return_inverse=True)
                pal = [parse_state(keys[i]) for i in u]
                pos = np.stack([xx, yy, zz], 1)
                bent = {(x - tx, y - ty0, z - tz): nb for (x, y, z), nb in B['bent'].items() if tx <= x < tx + TILE and tz <= z < tz + TILE and ty0 <= y < ty1 and mask[y, z, x]}
                ents = [([p[0] - tx, p[1] - ty0, p[2] - tz], [int(math.floor(p[0])) - tx, int(math.floor(p[1])) - ty0, int(math.floor(p[2])) - tz], nb)
                        for p, nb in B['ents'] if tx <= p[0] < tx + TILE and tz <= p[2] < tz + TILE] if tag == 't' else []
                size = [int(sub.shape[2]), int(sub.shape[0]), int(sub.shape[1])]
                tn = f'{n}_{tag}{len(out):02d}'
                write_structure(STR / f'{tn}.nbt', size, pal, pos, inv.astype(np.int32), bent, ents)
                out.append(dict(t=tn, o=(tx, ty0, tz), size=size, cells=int(len(sv))))
        return out
    tiles = make_tiles(inc_b, 't'); gtiles = make_tiles(inc_g, 'g')
    ncell = sum(t['cells'] for t in tiles)
    Fp_all = solid.any(0)
    solid = solid_b
    Fp = solid.any(0)
    cz_, cx_ = [float(v) for v in nd.center_of_mass(Fp)] if Fp.any() else (L / 2, W / 2)
    # 대칭(좌우 뒤집어도 같은 모양)이면 뒤집기 버튼을 숨김: 기준 축으로 뒤집은 블록 이름이 99% 같을 때
    sym = False
    if 2 * ax == W - 1:
        nm = np.array([k.split('[')[0] for k in keys])[V]
        sym = bool((nm == nm[:, :, ::-1]).mean() >= 0.99)
    # 둘레 정리 범위(11-4 안 A): 바닥 발자국에서 실제(유클리드) 거리 → 둥근 둘레. 1..YARD = 마당, YARD+1..SLOPE = 비탈.
    # 비탈 폭은 방향 8곳(45°)마다 설치 순간 읽은 땅 높이 차로 정하고, 칸마다 두 방향 값을 8단계로 섞음 → 칸 묶음 키 (거리, 방향 s, 섞음 f)
    # 큰 건물은 g칸 묶음 격자에서 계산(마당·비탈 경계가 g칸 단위로 거칠어짐)
    g_ = 1 if max(W, L) <= 64 else 2 if max(W, L) <= 160 else 4
    Lc, Wc = -(-L // g_), -(-W // g_)
    Fc = np.zeros((Lc * g_, Wc * g_), bool); Fc[:L, :W] = Fp
    Fc = Fc.reshape(Lc, g_, Wc, g_).any((1, 3))
    PADW = -(-SLOPE // g_) + 1
    Fpad = np.pad(Fc, PADW)
    De = nd.distance_transform_edt(~Fpad) * g_                       # 칸 단위 실제 거리(묶음 가운데 기준)
    Kd = np.ceil(De - 1e-9).astype(int)
    czf, cxf = (L - 1) / 2, (W - 1) / 2                              # 발자국 상자 가운데(국소 칸)
    jj_, ii_ = np.meshgrid(np.arange(Fpad.shape[1]), np.arange(Fpad.shape[0]))
    fx_, fz_ = (jj_ - PADW) * g_ + (g_ - 1) / 2, (ii_ - PADW) * g_ + (g_ - 1) / 2
    sec = (np.degrees(np.arctan2(fz_ - czf, fx_ - cxf)) % 360) / 45.0
    S0 = np.floor(sec).astype(int) % 8; FQ = np.round((sec - np.floor(sec)) * 8).astype(int)
    S0 = np.where(FQ == 8, (S0 + 1) % 8, S0); FQ = np.where(FQ == 8, 0, FQ)
    # 발자국 위는 늘 비움(clr). 마당 칸은 '비우기만'일 때만 통째로 비우고(clr1), 마당·비탈 정리 때는 칸마다 깎으며 덮개를 옮김(colyard)
    classes = {('clr', 0, 0, 0): Kd == 0, ('clr1', 0, 0, 0): (Kd >= 1) & (Kd <= YARD)}
    for k in range(1, SLOPE + 1):
        ring_k = Kd == k
        if not ring_k.any(): continue
        if k <= YARD:
            classes[('col', k, 0, 0)] = ring_k
            continue
        for s in range(8):
            for fq in range(8):
                Mk = ring_k & (S0 == s) & (FQ == fq)
                if Mk.any(): classes[('col', k, s, fq)] = Mk
    CL = {key: [((x1 - PADW) * g_, (z1 - PADW) * g_, (x2 - PADW) * g_ + g_ - 1, (z2 - PADW) * g_ + g_ - 1) for x1, z1, x2, z2 in rects(Mk)] for key, Mk in classes.items()}
    # 방향 8곳 비탈 폭 표본: 가운데에서 45°마다 광선, 거리 12·18·24칸에 처음 닿는 칸(국소 칸 → 기준점 상대)
    WS8 = []
    for s in range(8):
        th = math.radians(45 * s); pts_s = []
        for dd in (12, 18, 24):
            r_ = 0.0
            while r_ < 400:
                fx, fz = cxf + r_ * math.cos(th), czf + r_ * math.sin(th)
                ci, cj = int(math.floor(fz / g_)) + PADW, int(math.floor(fx / g_)) + PADW
                if not (0 <= ci < De.shape[0] and 0 <= cj < De.shape[1]): break
                if De[ci, cj] >= dd: pts_s.append((int(round(fx)) - ax, int(round(fz)) - az)); break
                r_ += 0.5
        WS8.append(pts_s)
    gs, gcells, gdoors = ghost(B, solid)
    # 땅 높이 표본(바닥 발자국 열, 최대 48곳)
    fz, fx = np.nonzero(Fp)
    edge = Fp & ~nd.binary_erosion(Fp)
    ez, ex = np.nonzero(edge)
    pts = set()
    if len(ez):
        for k in np.linspace(0, len(ez) - 1, min(32, len(ez))).astype(int): pts.add((int(ex[k]), int(ez[k])))
    if len(fz):
        for k in np.linspace(0, len(fz) - 1, min(16, len(fz))).astype(int): pts.add((int(fx[k]), int(fz[k])))
    hs = sorted((x - ax, z - az) for x, z in pts)
    old = B['label']; label = short_name(stem, old)
    MAN.append(dict(n=n, stem=stem, g=g, hide=bool(f is not None and f.parent == RETIRED), label=label, old=old, W=W, H=H, L=L, a=B['a'], rb=B['rb'], tiles=tiles, cells=ncell,
                    top=int(H - ay), bot=int(-ay), center=(cx_ - ax, cz_ - az), sym=sym, gs=gs, gcells=gcells, gdoors=gdoors, CL=CL, hs=hs, gtiles=gtiles, hg=hg, gd=int(stem in DEFAULT_GND), ws8=WS8))
    np.savez_compressed(OUT.parent / f'{n}_발자국.npz', F=Fp_all, a=np.array(B['a']), rb=B['rb'], H=H, solid_bottom=np.where(Fp, np.argmax(solid, 0), -1))
    log(n, stem, label, f'{W}×{L}×{H}', '조각', len(tiles), '지면', int(G.sum()), len(gtiles), '유령', len(gcells), f'×{gs}', '정리 사각형', sum(len(v) for v in CL.values()), '대칭' if sym else '')
# ---------------------------------------------------------------- 데이터팩 바탕
json.dump({'pack': {'description': 'BearTycoon 건축물 게임 안 배치(bt_place)', 'min_format': [107, 1], 'max_format': [107, 1]}},
          open(OUT / 'pack.mcmeta', 'w', encoding='utf-8'), ensure_ascii=False)
tg = OUT / 'data' / 'minecraft' / 'tags' / 'function'; tg.mkdir(parents=True, exist_ok=True)
json.dump({'values': [f'{NS}:load']}, open(tg / 'load.json', 'w')); json.dump({'values': [f'{NS}:tick']}, open(tg / 'tick.json', 'w'))
J = lambda o: json.dumps(o, ensure_ascii=False)
NSLOT = 20                                  # 되돌리기 보관 칸(보관 차원 undo0–19): 최근 20개는 순서 상관없이 되돌림
def btn(label, val, color, hover):
    return {'text': f'[{label}]', 'color': color, 'bold': True, 'click_event': {'action': 'run_command', 'command': f'/trigger bt_p set {val}'},
            'hover_event': {'action': 'show_text', 'value': hover}}
SP = {'text': ' '}
ANCH = '@e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy,limit=1]'
BUSYA = '@e[type=minecraft:marker,tag=bt_busy,limit=1]'
GH = '@e[type=minecraft:block_display,tag=bt_ghost]'
PROBE = '@e[type=minecraft:marker,tag=bt_probe,limit=1]'
CAT_OF = {c: [m for m in MAN if m['g'] == c and not m.get('hide')] for c in CATS}
CATL = [c for c in CATS if CAT_OF[c]]
def snbt(o):
    """파이썬 값 → SNBT(대화창 inline 용)"""
    if isinstance(o, dict): return '{' + ','.join(f'{k}:{snbt(v)}' for k, v in o.items()) + '}'
    if isinstance(o, list): return '[' + ','.join(snbt(v) for v in o) + ']'
    if isinstance(o, bool): return '1b' if o else '0b'
    if isinstance(o, (int, np.integer)): return str(int(o))
    if isinstance(o, float): return fmt(o) + 'f'
    return json.dumps(str(o), ensure_ascii=False)
def dbtn(label, val=None, tip=None, width=120, dialog=None):
    b = {'label': label, 'width': width}
    if tip: b['tooltip'] = tip
    if val is not None: b['action'] = {'type': 'run_command', 'command': f'/trigger bt_p set {val}'}
    if dialog: b['action'] = {'type': 'show_dialog', 'dialog': dialog}
    return b
PAD = lambda width=120: {'label': '', 'width': width}
def padto(lst, cols, width=120):
    while len(lst) % cols: lst.append(PAD(width))
    return lst
def tip_of(m):
    return f"{m['g']} · 동서 {m['W']} × 남북 {m['L']} × 높이 {m['H']} (정면 남쪽 기준) · 옛 이름 {m['old']}"
# ---------------------------------------------------------------- 대화창(26.2 dialog): 묶음 탭 + 건물 격자, ESC 화면·빠른 동작(G) 키에 등록
DLG.mkdir(parents=True, exist_ok=True)
BW = 140; COLS = 3
TABS = [dbtn(f'{c} {len(CAT_OF[c])}', tip=f'{c} 건물 {len(CAT_OF[c])}개', width=BW, dialog=f'{NS}:cat_{ci}') for ci, c in enumerate(CATL)]
UTIL = [dbtn('설치 창 (Q)', 6, '지금 고른 건물: 설치·옮기기·돌리기·뒤집기·둘레 정리', BW), dbtn('설치 기록', 2, '놓은 건물 목록 · 여기로 이동 · 이것 되돌리기', BW),
        dbtn('↶ 마지막 되돌리기', 4, '가장 최근 설치를 설치 전 모습으로. 다른 것은 [설치 기록]에서 골라 되돌림', BW), dbtn('건축 지팡이', 26, '좌클릭 옮기기 · 우클릭 돌리기 · F 건물 고르기 · Q 설치 창', BW),
        dbtn('도움말', 3, '표시 읽는 법·키', BW), dbtn('채팅 메뉴', 1, '예비: 채팅창 버튼 메뉴', BW)]
def dialog(title, body, actions, cols, ext=None):
    d = {'type': 'minecraft:multi_action', 'title': title, 'body': {'type': 'minecraft:plain_message', 'contents': body, 'width': 420},
         'columns': cols, 'pause': False, 'after_action': 'close', 'can_close_with_escape': True, 'exit_action': {'label': '닫기', 'width': 120}, 'actions': actions}
    if ext: d['external_title'] = ext
    return d
STATIC_MAIN = padto(list(TABS), COLS, BW) + padto([dbtn('★ 즐겨찾기 · 최근 고른 건물', 5, '즐겨찾기와 최근 고른 건물 5개가 위에 있는 첫 화면', BW)], COLS, BW) + padto(list(UTIL), COLS, BW)
json.dump(dialog('건축물 설치', '묶음을 고르세요. 건물을 고르면 바라보는 쪽 2칸 앞에 건물 모양(유령)이 뜹니다.\n지팡이를 들고 F = 건물 고르기, Q = 설치 창', STATIC_MAIN, COLS, '건축물 설치'),
          open(DLG / 'main.json', 'w', encoding='utf-8'), ensure_ascii=False)
for ci, c in enumerate(CATL):
    acts = [dbtn(m['label'], 1000 + MAN.index(m), tip_of(m), BW) for m in CAT_OF[c]]
    padto(acts, COLS, BW)
    acts += padto([dbtn('◀ 처음', 5, '즐겨찾기·최근·묶음', BW)] + [t for k, t in enumerate(TABS) if k != ci], COLS, BW)
    json.dump(dialog(f'{c} ({len(CAT_OF[c])})', '건물에 마우스를 올리면 원래 이름과 크기가 보입니다.', acts, COLS), open(DLG / f'cat_{ci}.json', 'w', encoding='utf-8'), ensure_ascii=False)
dtg = OUT / 'data' / 'minecraft' / 'tags' / 'dialog'; dtg.mkdir(parents=True, exist_ok=True)
json.dump({'values': [f'{NS}:main']}, open(dtg / 'pause_screen_additions.json', 'w')); json.dump({'values': [f'{NS}:main']}, open(dtg / 'quick_actions.json', 'w'))
# ---------------------------------------------------------------- 불러오기·틱
w('load.mcfunction', ['scoreboard objectives add bt_p trigger', 'scoreboard objectives add bt_pt dummy', 'scoreboard players set #5 bt_pt 5', 'scoreboard players set #1000 bt_pt 1000', f'scoreboard players set #NS bt_pt {NSLOT}', 'scoreboard players add #n bt_pt 0',
                      'scoreboard players set #2 bt_pt 2', 'scoreboard players set #4 bt_pt 4', 'scoreboard players set #8 bt_pt 8', 'scoreboard players set #3 bt_pt 3', 'scoreboard players set #-1 bt_pt -1',
                      'scoreboard objectives add bt_use minecraft.used:minecraft.carrot_on_a_stick', 'scoreboard objectives add bt_id dummy', 'scoreboard players add #ids bt_pt 0',
                      'scoreboard objectives add bt_left minecraft.custom:minecraft.leave_game',
                      f'execute unless data storage {ST} opt.ym run data modify storage {ST} opt.ym set value 3',
                      f'execute unless data storage {ST} opt.gap run data modify storage {ST} opt.gap set value 4',
                      f'execute unless data storage {ST} fav run data modify storage {ST} fav set value []',
                      f'execute unless data storage {ST} recent run data modify storage {ST} recent set value []',
                      f'data modify storage {ST} d.tabs set value {snbt(padto(list(TABS), COLS, BW))}',
                      f'data modify storage {ST} d.util set value {snbt(padto(list(UTIL), COLS, BW))}',
                      f'data modify storage {ST} d.pad set value {snbt(PAD(BW))}'])
w('tick.mcfunction', ['scoreboard players enable @a bt_p', f'execute as @a[scores={{bt_left=1..}}] run function {NS}:rejoin',
                      f'execute as @a[scores={{bt_p=1..}}] run function {NS}:act',
                      f'execute as @a[tag=!bt_place_seen2] run function {NS}:hello',
                      f'function {NS}:wand/tick',
                      'scoreboard players add #t bt_pt 1', f'execute if score #t bt_pt matches 10.. run function {NS}:show'])
# 접속 끊김 뒤 다시 들어오면 유령·표시를 지움(설치 중이던 것은 그대로)
w('rejoin.mcfunction', ['scoreboard players reset @s bt_left', f'kill {GH}', f'kill @e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy]', f'kill @e[type=minecraft:marker,tag=bt_probe]',
                        f'execute unless entity @e[type=minecraft:marker,tag=bt_busy] run data remove storage {ST} sel'])
HUD = [{'text': '', 'color': 'gold'}, {'nbt': 'sel.label', 'storage': ST, 'color': 'yellow'}, {'text': ' · ', 'color': 'gray'}, {'nbt': 'sel.dir', 'storage': ST, 'color': 'white'},
       {'text': ' · 묻힘 최대 ', 'color': 'gray'}, {'score': {'name': '#dep', 'objective': 'bt_pt'}, 'color': 'white'}, {'text': '칸 / 뜸 최대 ', 'color': 'gray'},
       {'score': {'name': '#flo', 'objective': 'bt_pt'}, 'color': 'white'}, {'text': '칸 · Q 설치 창 · F 건물 고르기', 'color': 'gray'}]
HUDW = [{'text': '⚠ 이미 설치한 건물과 겹침 · ', 'color': 'red', 'bold': True}] + HUD[1:]
w('show.mcfunction', ['scoreboard players set #t bt_pt 0',
                      f'execute unless data storage {ST} sel.n run return run kill {GH}',
                      f'execute if entity @e[type=minecraft:marker,tag=bt_busy] run return 0',
                      f'execute unless entity {ANCH} run return run title @a actionbar ' + J([{'text': '설치 끝 · ', 'color': 'green'}, {'nbt': 'sel.label', 'storage': ST, 'color': 'yellow'},
                                                                                              {'text': ' — 지팡이 좌클릭 = 다음 자리 · [옆에 또 놓기] · F = 다른 건물', 'color': 'gray'}]),
                      f'execute as {ANCH} at @s unless entity {PROBE} run summon minecraft:marker ~ ~ ~ {{Tags:["bt_probe"]}}',
                      f'execute unless entity @e[type=minecraft:block_display,tag=bt_ghost,limit=1] run function {NS}:gspawn',
                      f'execute as {ANCH} at @s run function {NS}:pvm with storage {ST} sel',
                      f'execute as {ANCH} at @s run function {NS}:hsm with storage {ST} sel',
                      f'execute as {ANCH} at @s run function {NS}:ov',
                      'execute if score #ov bt_pt matches 1 run title @a actionbar ' + J(HUDW),
                      'execute unless score #ov bt_pt matches 1 run title @a actionbar ' + J(HUD)])
w('pvm.mcfunction', ['$execute positioned ~0.5 ~ ~0.5 rotated $(yaw) 0 run function ' + NS + ':pv/$(n)_$(gm) {c:1}'])
w('hsm.mcfunction', ['scoreboard players set #hc bt_pt 0', 'scoreboard players set #hsum bt_pt 0', 'scoreboard players set #hmin bt_pt 99999', 'scoreboard players set #hmax bt_pt -99999',
                     '$execute positioned ~0.5 ~ ~0.5 rotated $(yaw) 0 run function ' + NS + ':hs/$(n)_$(gm) {v:0}',
                     'execute store result score #ay bt_pt run data get entity @s Pos[1]',
                     'scoreboard players set #dep bt_pt 0', 'scoreboard players set #flo bt_pt 0',
                     'execute if score #hc bt_pt matches 1.. run scoreboard players operation #dep bt_pt = #hmax bt_pt',
                     'execute if score #hc bt_pt matches 1.. run scoreboard players operation #dep bt_pt -= #ay bt_pt',
                     'execute if score #hc bt_pt matches 1.. run scoreboard players operation #flo bt_pt = #ay bt_pt',
                     'execute if score #hc bt_pt matches 1.. run scoreboard players operation #flo bt_pt -= #hmin bt_pt',
                     'execute if score #dep bt_pt matches ..-1 run scoreboard players set #dep bt_pt 0', 'execute if score #flo bt_pt matches ..-1 run scoreboard players set #flo bt_pt 0'])
# 표본 한 곳: 탐침 표지를 땅 높이(motion_blocking_no_leaves 첫 빈칸)로 옮긴 뒤 읽음. 못 읽으면(-2000) 건너뜀
w('h0.mcfunction', [f'tp {PROBE} ~ -2000 ~'])
w('h1.mcfunction', [f'execute store result score #y bt_pt run data get entity {PROBE} Pos[1]', 'execute if score #y bt_pt matches ..-1000 run return 0',
                    'scoreboard players add #hc bt_pt 1', 'scoreboard players operation #hsum bt_pt += #y bt_pt',
                    'execute if score #y bt_pt <= #cand bt_pt run scoreboard players add #cle bt_pt 1',      # 11-4: 가운데값 찾기용(후보 이하 표본 수)
                    'scoreboard players operation #hmin bt_pt < #y bt_pt', 'scoreboard players operation #hmax bt_pt > #y bt_pt'])
# 11-4 안 A: 방향 표본 한 곳 → #d = |땅 높이 − 표지 발 높이(#ay)| (못 읽으면 0)
w('ws1.mcfunction', ['scoreboard players set #d bt_pt 0', f'execute store result score #y bt_pt run data get entity {PROBE} Pos[1]', 'execute if score #y bt_pt matches ..-1000 run return 0',
                     'scoreboard players operation #d bt_pt = #y bt_pt', 'scoreboard players operation #d bt_pt -= #ay bt_pt',
                     'execute if score #d bt_pt matches ..-1 run scoreboard players operation #d bt_pt *= #-1 bt_pt'])
# 11-4 안 A: 바닥 = 흙 옮김이 가장 적은 높이(발자국 땅 높이 표본의 가운데값). 최저–최고 사이 이분 찾기, 표본 읽기 몇 번
w('gmed.mcfunction', ['scoreboard players operation #mlo bt_pt = #hmin bt_pt', 'scoreboard players operation #mhi bt_pt = #hmax bt_pt', f'function {NS}:gmedl',
                      'scoreboard players operation #gy bt_pt = #mlo bt_pt'])
w('gmedl.mcfunction', ['execute if score #mlo bt_pt >= #mhi bt_pt run return 0',
                       'scoreboard players operation #cand bt_pt = #mhi bt_pt', 'scoreboard players operation #cand bt_pt -= #mlo bt_pt',   # 음수 나눗셈 피함: lo + (hi−lo)/2
                       'scoreboard players operation #cand bt_pt /= #2 bt_pt', 'scoreboard players operation #cand bt_pt += #mlo bt_pt',
                       'scoreboard players set #cle bt_pt 0', f'execute as {ANCH} at @s run function {NS}:hsm with storage {ST} sel',
                       'scoreboard players operation #c2 bt_pt = #cle bt_pt', 'scoreboard players operation #c2 bt_pt *= #2 bt_pt',
                       'execute if score #c2 bt_pt >= #hc bt_pt run scoreboard players operation #mhi bt_pt = #cand bt_pt',
                       'execute if score #c2 bt_pt < #hc bt_pt run scoreboard players operation #mlo bt_pt = #cand bt_pt',
                       'execute if score #c2 bt_pt < #hc bt_pt run scoreboard players add #mlo bt_pt 1', f'function {NS}:gmedl'])
# 자리를 새로 잡을 때(건물 고르기·지팡이 좌클릭) 바닥 기본값을 가운데값으로
w('gdef.mcfunction', [f'execute unless entity {ANCH} run return 0', f'execute as {ANCH} at @s unless entity {PROBE} run summon minecraft:marker ~ ~ ~ {{Tags:["bt_probe"]}}',
                      f'execute as {ANCH} at @s run function {NS}:hsm with storage {ST} sel', 'execute if score #hc bt_pt matches 0 run return 0',
                      f'function {NS}:gmed', f'execute store result storage {ST} gy.y int 1 run scoreboard players get #gy bt_pt',
                      f'execute as {ANCH} at @s run function {NS}:groundm with storage {ST} gy'])
# ---------------------------------------------------------------- 유령 소환·맞추기
GTAGS = '"bt_ghost","bt_gnew"'
GKIND = {0: ('', ''), 1: (',Glowing:1b,glow_color_override:16744448', ',"bt_gb"'), 2: (',Glowing:1b,glow_color_override:5635925', ',"bt_gd"')}   # 1 묻힘 주황, 2 문 연두
for sc in (1, 2, 4, 8, 16, 32):
    e = 0.02 if sc > 1 else 0.005; scl = fmt(sc - 2 * e)
    for kd, (extra, tg) in GKIND.items():
        for gm in GMS:
            xs, bs = ('$(x)', '$(s)') if gm == 'a' else ('$(n)', '$(t)')
            w(f'g/s{sc}b{kd}{gm}.mcfunction', ['$summon minecraft:block_display ~ ~ ~ {Tags:[' + GTAGS + tg + '],block_state:' + bs + ','
                                                'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[' + xs + 'f,$(y)f,$(z)f],scale:[' + scl + 'f,' + scl + 'f,' + scl + 'f]}' + extra + '}'])
w('gspawn.mcfunction', [f'kill {GH}', f'execute as {ANCH} at @s positioned ~0.5 ~ ~0.5 run function {NS}:gh/m with storage {ST} sel',
                        f'tag {GH} remove bt_gnew', 'scoreboard players set #ovp bt_pt 0', f'function {NS}:gsync'])
for mi_, (xa, xb) in enumerate((('a', 'b'), ('p', 'q'))):   # 12-12: 정리 줄 공용 매크로(그대로 0 / 뒤집음 1)
    w(f'cr{mi_}.mcfunction', ['$execute if score #ym bt_pt matches $(g) positioned ^$(' + xa + ') ^ ^$(c) run function ' + NS + ':rr {w:$(w),h:$(h),d:$(d),s:$(s),t:$(t),f:$(f),fa:$(e)}'])
    w(f'cf{mi_}.mcfunction', ['$execute if score #ym bt_pt matches $(g) run fill ^$(' + xa + ') ^0 ^$(c) ^$(' + xb + ') ^$(y) ^$(e) minecraft:air replace #' + NS + ':yard_clear strict'])
w('qrun.mcfunction', [f'function {NS}:qd with storage {ST} qs'])   # 12-12: 설치 단계 q/*를 매크로로 부르는 공용 예약 함수
w('qd.mcfunction', ['$function ' + NS + ':q/$(f)_$(k) {v:0}'])   # 고정 인자: sel이 지워져도 설치가 끝까지 감
w('gh/m.mcfunction', ['$function ' + NS + ':gh/$(n) with storage ' + ST + ' sel'])
w('gsync.mcfunction', [f'execute if data storage {ST} sel.n as {ANCH} at @s run function {NS}:gsyncm with storage {ST} sel'])
w('gsyncm.mcfunction', [f'$tp {GH} ~0.5 ~ ~0.5 $(yaw) 0'])
# 겹침 표시: 유령 전체를 빨간 테두리로 / 풀리면 원래대로(땅에 묻히는 칸은 주황 테두리)
w('gred.mcfunction', [f'execute as {GH} run data merge entity @s {{Glowing:1b,glow_color_override:16711680}}'])
w('gnorm.mcfunction', [f'execute as {GH} run data merge entity @s {{Glowing:0b}}',
                       f'execute as @e[type=minecraft:block_display,tag=bt_gb] run data merge entity @s {{Glowing:1b,glow_color_override:16744448}}',
                       f'execute as @e[type=minecraft:block_display,tag=bt_gd] run data merge entity @s {{Glowing:1b,glow_color_override:5635925}}'])
# ---------------------------------------------------------------- 겹침 검사(설치 기록의 건물 상자와 비교)·둘레 정리가 걸리는 곳 빨간 점
def sc_(name, val): return f'scoreboard players set {name} bt_pt {val}'
w('boxw.mcfunction', ['execute store result score #ax bt_pt run data get entity @s Pos[0]', 'execute store result score #ay bt_pt run data get entity @s Pos[1]',
                      'execute store result score #az bt_pt run data get entity @s Pos[2]'] +
  [f'scoreboard players operation #w{v} bt_pt = #b{v} bt_pt' for v in ('x1', 'x2', 'z1', 'z2', 'y1', 'y2')] +
  [f'scoreboard players operation #w{v} bt_pt += #a{v[0]} bt_pt' for v in ('x1', 'x2', 'z1', 'z2', 'y1', 'y2')] +
  [f'scoreboard players operation #f{v} bt_pt = #e{v} bt_pt' for v in ('x1', 'x2', 'z1', 'z2', 'y1', 'y2')] +
  [f'scoreboard players operation #f{v} bt_pt += #a{v[0]} bt_pt' for v in ('x1', 'x2', 'z1', 'z2', 'y1', 'y2')] +
  ['scoreboard players operation #wpx bt_pt = #bpx bt_pt', 'scoreboard players operation #wpx bt_pt += #ax bt_pt',
   'scoreboard players operation #wpz bt_pt = #bpz bt_pt', 'scoreboard players operation #wpz bt_pt += #az bt_pt'])
w('bxm.mcfunction', ['$function ' + NS + ':bx/$(n)_r$(r)_$(gm)', f'function {NS}:boxw'])
w('ov.mcfunction', [f'function {NS}:bxm with storage {ST} sel', 'scoreboard players set #ov bt_pt 0',
                    f'data remove storage {ST} it', f'data modify storage {ST} it set from storage {ST} log', f'function {NS}:ovl',
                    f'execute if score #ov bt_pt matches 1 unless score #ovp bt_pt matches 1 run function {NS}:gred',
                    f'execute unless score #ov bt_pt matches 1 if score #ovp bt_pt matches 1 run function {NS}:gnorm',
                    'scoreboard players operation #ovp bt_pt = #ov bt_pt'])
w('ovl.mcfunction', [f'execute unless data storage {ST} it[0] run return 0', f'execute if data storage {ST} it[0].box run function {NS}:ovc',
                     f'data remove storage {ST} it[0]', f'function {NS}:ovl'])
RB = lambda k: f'execute store result score #o{k} bt_pt run data get storage {ST} it[0].box.{k}'
w('ovc.mcfunction', [RB(k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  ['execute if score #wx1 bt_pt <= #ox2 bt_pt if score #ox1 bt_pt <= #wx2 bt_pt if score #wz1 bt_pt <= #oz2 bt_pt if score #oz1 bt_pt <= #wz2 bt_pt '
   'if score #wy1 bt_pt <= #oy2 bt_pt if score #oy1 bt_pt <= #wy2 bt_pt run scoreboard players set #ov bt_pt 1',
   'execute if score #fx1 bt_pt <= #ox2 bt_pt if score #ox1 bt_pt <= #fx2 bt_pt if score #fz1 bt_pt <= #oz2 bt_pt if score #oz1 bt_pt <= #fz2 bt_pt '
   f'if score #fy1 bt_pt <= #oy2 bt_pt if score #oy1 bt_pt <= #fy2 bt_pt run function {NS}:ovr'])
# 둘레 정리 범위(±12)와 기존 건물 상자의 겹친 직사각형 테두리를 빨간 점으로(이 칸은 정리에서 건너뜀)
w('ovr.mcfunction', ['scoreboard players operation #rx1 bt_pt = #fx1 bt_pt', 'scoreboard players operation #rx1 bt_pt > #ox1 bt_pt',
                     'scoreboard players operation #rx2 bt_pt = #fx2 bt_pt', 'scoreboard players operation #rx2 bt_pt < #ox2 bt_pt',
                     'scoreboard players operation #rz1 bt_pt = #fz1 bt_pt', 'scoreboard players operation #rz1 bt_pt > #oz1 bt_pt',
                     'scoreboard players operation #rz2 bt_pt = #fz2 bt_pt', 'scoreboard players operation #rz2 bt_pt < #oz2 bt_pt',
                     f'execute store result storage {ST} rr.y int 1 run scoreboard players get #ay bt_pt',
                     f'execute store result storage {ST} rr.z1 int 1 run scoreboard players get #rz1 bt_pt', f'execute store result storage {ST} rr.z2 int 1 run scoreboard players get #rz2 bt_pt',
                     f'execute store result storage {ST} rr.x1 int 1 run scoreboard players get #rx1 bt_pt', f'execute store result storage {ST} rr.x2 int 1 run scoreboard players get #rx2 bt_pt',
                     'scoreboard players operation #i bt_pt = #rx1 bt_pt', f'function {NS}:ovrx',
                     'scoreboard players operation #i bt_pt = #rz1 bt_pt', f'function {NS}:ovrz'])
RED = 'minecraft:dust{color:[1.0,0.1,0.1],scale:2.0}'
w('ovrx.mcfunction', [f'execute store result storage {ST} rr.i int 1 run scoreboard players get #i bt_pt', f'function {NS}:ovrxm with storage {ST} rr',
                      'scoreboard players add #i bt_pt 2', f'execute if score #i bt_pt <= #rx2 bt_pt run function {NS}:ovrx'])
w('ovrxm.mcfunction', [f'$particle {RED} $(i).5 $(y).3 $(z1).5 0 0 0 0 1 force', f'$particle {RED} $(i).5 $(y).3 $(z2).5 0 0 0 0 1 force'])
w('ovrz.mcfunction', [f'execute store result storage {ST} rr.i int 1 run scoreboard players get #i bt_pt', f'function {NS}:ovrzm with storage {ST} rr',
                      'scoreboard players add #i bt_pt 2', f'execute if score #i bt_pt <= #rz2 bt_pt run function {NS}:ovrz'])
w('ovrzm.mcfunction', [f'$particle {RED} $(x1).5 $(y).3 $(i).5 0 0 0 0 1 force', f'$particle {RED} $(x2).5 $(y).3 $(i).5 0 0 0 0 1 force'])
# ---------------------------------------------------------------- 인사·메뉴·도움말
MENU = [{'text': '\n━━ 건축물 설치 (bt_place) ━━\n', 'color': 'gold', 'bold': True},
        {'text': '창으로 고르기: G 키(빠른 동작) 또는 ESC 화면의 [건축물 설치], 지팡이를 들고 F. 아래는 예비 채팅 메뉴입니다.\n', 'color': 'gray'}]
for ci, c in enumerate(CATL):
    MENU += [btn(f'{c} {len(CAT_OF[c])}', 100 + ci, 'aqua', f'{c} 건물 목록'), SP]
MENU += [{'text': '\n'}, btn('설치 기록', 8, 'gray', '이 세계에서 설치한 건물 목록'), SP, btn('↶ 마지막 설치 되돌리기', 4, 'light_purple', '가장 최근 설치를 설치 전 모습으로. 다른 것은 [설치 기록]에서'), SP,
         btn('건축 지팡이', 26, 'gold', '좌클릭 옮기기 · 우클릭 돌리기 · F 건물 고르기 · Q 설치 창'), SP, btn('창 열기', 5, 'green', '건물 고르기 창'), SP, btn('도움말', 3, 'gray', '표시 읽는 법')]
HELP = [{'text': '\n표시 읽는 법\n', 'color': 'gold', 'bold': True},
        {'text': '유령 = 건물 겉모습(먼 건물은 2·4칸 묶음으로 성기게). 주황 테두리 = 땅에 묻히는 부분, 빨간 테두리 = 이미 설치한 건물과 겹침\n'
                 '흰 점 = 건물 상자 12모서리, 초록 화살표 = 정면(입구), 하늘색 점 = 둘레 3칸 마당, 옅은 점 = 비탈 끝(26칸), 빨간 점 = 둘레 정리가 기존 건물에 걸려 건너뛰는 곳\n', 'color': 'white'},
        {'text': '키(지팡이를 든 채): F = 건물 고르기 창, Q = 설치 창, 좌클릭 = 바라보는 곳으로 옮기기, 우클릭 = 돌리기, 웅크리고 좌/우클릭 = 1칸 위/아래. G(빠른 동작)·ESC 화면에서도 창을 엽니다.\n', 'color': 'aqua'},
        {'text': '설치하면 둘레를 정리합니다(설치 창에서 고름): 마당+비탈(기본) = 둘레 3칸(둥글게)을 바닥 높이로 + 그 밖 최대 25칸까지 방향마다 땅 기울기에 맞춘 비탈(깎은 자리는 원래 겉흙을 옮겨 덮음), 마당만, 비우기만(바닥보다 높은 것만 걷음), 안 함. '
                 '바닥 높이는 자리를 잡을 때 흙 옮김이 가장 적은 높이로 맞춰지고, [바닥: 낮은 곳/가운데/높은 곳]·위/아래 1로 바꿀 수 있습니다. '
                 '물은 메우지 않고, 이미 설치한 건물 상자는 건드리지 않습니다. 마무리 다듬기는 게임을 닫고 검토 세션에 "설치 끝"이라고 알려 주세요.\n'
                 '[↶ 되돌리기]: 설치 전 모습(둘레 정리 포함)으로. [설치 기록]에서 최근 20개 중 아무것이나 골라 되돌릴 수 있고, 뒤에 놓은 건물은 그대로 남습니다.\n', 'color': 'gray'}]
w('hello.mcfunction', ['tag @s add bt_place_seen', 'tag @s add bt_place_seen2',
                       'tellraw @s ' + J([{'text': '\n건축물 설치 도구가 바뀌었습니다: ', 'color': 'gold', 'bold': True},
                                          {'text': 'G 키(빠른 동작)나 ESC 화면의 [건축물 설치]로 창을 열고, 건물 모양이 유령으로 뜹니다. 지팡이를 든 채 F = 건물 고르기, Q = 설치 창. ', 'color': 'white'},
                                          btn('창 열기', 5, 'green', '건물 고르기 창'), SP, btn('도움말', 3, 'gray', '키·표시')])])
w('menu.mcfunction', ['tellraw @s ' + J(MENU)])
w('help.mcfunction', ['tellraw @s ' + J(HELP)])
BUSY = f'execute if entity @e[type=minecraft:marker,tag=bt_busy] run return run tellraw @s ' + J({'text': '설치(또는 되돌리기) 중입니다. 끝나면 다시 눌러 주세요.', 'color': 'red'})
NOSEL = f'execute unless data storage {ST} sel.n run return run tellraw @s ' + J({'text': '먼저 건물을 고르세요 (G 키 또는 지팡이 F).', 'color': 'red'})
# 버튼 번호: 1 채팅 메뉴, 2 기록 창, 3 도움말, 4 마지막 되돌리기, 5 첫 창, 6 설치 창, 8 채팅 기록, 11–22 옮기기·돌리기, 23 설치(겹치면 다시 묻기), 24 설치 확정, 25 취소,
# 26 지팡이, 27 뒤집기, 28 즐겨찾기, 29 옆에 또 놓기, 30/31 간격 −/+, 32–34 바닥 맞추기, 35–38 둘레 모드, 39 다른 건물, 40 채팅 설치 묻기,
# 100+ 채팅 묶음, 1000+ 건물 고르기, 20000+i 기록 i로 이동, 30000+i 기록 i 되돌리기. 설치 창에서 누른 조정 버튼은 +500(누른 뒤 설치 창을 다시 엶)
w('act.mcfunction', ['scoreboard players set #reo bt_pt 0',
                     'execute if score @s bt_p matches 511..549 run scoreboard players set #reo bt_pt 1', 'execute if score @s bt_p matches 511..549 run scoreboard players remove @s bt_p 500',
                     f'execute if score @s bt_p matches 1 run function {NS}:menu', f'execute if score @s bt_p matches 2 run function {NS}:logd',
                     f'execute if score @s bt_p matches 3 run function {NS}:help', f'execute if score @s bt_p matches 4 run function {NS}:undo',
                     f'execute if score @s bt_p matches 5 run function {NS}:dmain', f'execute if score @s bt_p matches 6 run function {NS}:dctl',
                     f'execute if score @s bt_p matches 8 run function {NS}:logc',
                     f'execute if score @s bt_p matches 11..22 run function {NS}:ctl', f'execute if score @s bt_p matches 23 run function {NS}:ask',
                     f'execute if score @s bt_p matches 24 run function {NS}:install', f'execute if score @s bt_p matches 25 run function {NS}:cancel',
                     f'execute if score @s bt_p matches 26 run function {NS}:wand/give', f'execute if score @s bt_p matches 27 run function {NS}:mirror',
                     f'execute if score @s bt_p matches 28 run function {NS}:favt', f'execute if score @s bt_p matches 29 run function {NS}:next',
                     f'execute if score @s bt_p matches 30..31 run function {NS}:gap', f'execute if score @s bt_p matches 32..34 run function {NS}:ground',
                     f'execute if score @s bt_p matches 35..38 run function {NS}:ymode', f'execute if score @s bt_p matches 39 run function {NS}:dmain',
                     f'execute if score @s bt_p matches 40 run function {NS}:askc', f'execute if score @s bt_p matches 41 run function {NS}:gnd',
                     f'execute if score @s bt_p matches 100..999 run function {NS}:catq', f'execute if score @s bt_p matches 1000..19999 run function {NS}:selq',
                     f'execute if score @s bt_p matches 20000..29999 run function {NS}:logtp', f'execute if score @s bt_p matches 30000..39999 run function {NS}:undoi',
                     f'execute if score #reo bt_pt matches 1 run function {NS}:dctl',
                     'scoreboard players set @s bt_p 0'])
w('catq.mcfunction', [f'execute store result storage {ST} req.i int 1 run scoreboard players get @s bt_p', f'function {NS}:catm with storage {ST} req'])
w('catm.mcfunction', ['$function ' + NS + ':cat/$(i)'])
w('selq.mcfunction', [BUSY, f'execute store result storage {ST} req.i int 1 run scoreboard players get @s bt_p', f'function {NS}:selm with storage {ST} req'])
w('selm.mcfunction', ['$function ' + NS + ':sel/$(i)'])
CTLS = {11: 'f1', 12: 'b1', 13: 'l1', 14: 'r1', 15: 'f5', 16: 'b5', 17: 'l5', 18: 'r5', 19: 'u1', 20: 'd1'}
w('ctl.mcfunction', [BUSY, NOSEL] + [f'execute if score @s bt_p matches {k} as {ANCH} at @s run function {NS}:mvm/{v} with storage {ST} sel' for k, v in CTLS.items()] +
  [f'execute if score @s bt_p matches 21 as {ANCH} at @s run function {NS}:rotm with storage {ST} sel',
   f'execute if score @s bt_p matches 22 run function {NS}:refm with storage {ST} sel',
   f'execute if score @s bt_p matches 11..21 run function {NS}:moved'])
w('refm.mcfunction', ['$function ' + NS + ':sel/$(i)'])
w('moved.mcfunction', [f'function {NS}:gsync', 'scoreboard players set #t bt_pt 10'])
w('pos.mcfunction', ['tellraw @s ' + J([{'text': '표시 자리: ', 'color': 'gray'}, {'nbt': 'Pos', 'entity': ANCH, 'color': 'white'}, {'text': '  ', 'color': 'gray'},
                                        {'nbt': 'sel.dir', 'storage': ST, 'color': 'white'}])])
for v in CTLS.values():
    w(f'mvm/{v}.mcfunction', ['$function ' + NS + f':mv/{v}_r$(r)'])
    for r in range(4):
        k = int(v[1:]); d = v[0]
        if d in 'ud': line = f'tp @s ~ ~{k if d == "u" else -k} ~'
        else:
            lx, lz = {'f': (0, -k), 'b': (0, k), 'l': (-k, 0), 'r': (k, 0)}[d]
            dx, dz = rot(lx, lz, r); line = f'tp @s ~{dx} ~ ~{dz}'
        w(f'mv/{v}_r{r}.mcfunction', [line])
w('rotm.mcfunction', ['$function ' + NS + ':rot/$(n)_r$(r)_$(gm)'])
w('mirror.mcfunction', [BUSY, NOSEL, f'execute if data storage {ST} sel{{sym:1b}} run return run tellraw @s ' + J({'text': '좌우가 같은 건물이라 뒤집을 필요가 없습니다.', 'color': 'gray'}),
                        f'execute as {ANCH} at @s run function {NS}:mirm with storage {ST} sel', f'function {NS}:gspawn', 'scoreboard players set #t bt_pt 10',
                        'title @s actionbar ' + J([{'text': '좌우 뒤집기: ', 'color': 'gold'}, {'nbt': 'sel.mtxt', 'storage': ST, 'color': 'white'}])])
w('mirm.mcfunction', ['$function ' + NS + ':mir/$(n)_r$(r)_$(gm)'])
# 즐겨찾기(★, 최대 12) · 최근 고른 건물(5)
w('favt.mcfunction', [NOSEL, f'function {NS}:favm with storage {ST} sel'])
w('favm.mcfunction', ['$execute if data storage ' + ST + ' fav[{action:{command:"/trigger bt_p set $(i)"}}] run return run function ' + NS + ':favdel with storage ' + ST + ' sel',
                      f'execute store result score #c bt_pt run data get storage {ST} fav',
                      'execute if score #c bt_pt matches 12.. run return run tellraw @s ' + J({'text': '즐겨찾기는 12개까지입니다. 하나를 빼고 다시 눌러 주세요.', 'color': 'red'}),
                      f'data modify storage {ST} fav append from storage {ST} sel.fb',
                      'tellraw @s ' + J([{'text': '★ 즐겨찾기에 넣음: ', 'color': 'gold'}, {'nbt': 'sel.label', 'storage': ST, 'color': 'yellow'}])])
w('favdel.mcfunction', ['$data remove storage ' + ST + ' fav[{action:{command:"/trigger bt_p set $(i)"}}]',
                        'tellraw @s ' + J([{'text': '☆ 즐겨찾기에서 뺌: ', 'color': 'gray'}, {'nbt': 'sel.label', 'storage': ST, 'color': 'white'}])])
w('recent.mcfunction', ['$data remove storage ' + ST + ' recent[{action:{command:"/trigger bt_p set $(i)"}}]',
                        f'data modify storage {ST} recent prepend from storage {ST} sel.rbt', f'data remove storage {ST} recent[5]'])
# 옆에 또 놓기: 건물 폭 + 간격 만큼 (건물 기준) 오른쪽으로
w('next.mcfunction', [BUSY, NOSEL, f'execute unless entity {ANCH} unless data storage {ST} last.x run return run tellraw @s ' + J({'text': '먼저 지팡이 좌클릭으로 자리를 정하세요.', 'color': 'red'}),
                      f'execute unless entity {ANCH} run function {NS}:lastm with storage {ST} last',
                      f'execute store result score #d bt_pt run data get storage {ST} sel.W', f'execute store result score #g bt_pt run data get storage {ST} opt.gap',
                      'scoreboard players operation #d bt_pt += #g bt_pt', f'execute store result storage {ST} nx.d int 1 run scoreboard players get #d bt_pt',
                      'scoreboard players operation #d bt_pt *= #-1 bt_pt', f'execute store result storage {ST} nx.nd int 1 run scoreboard players get #d bt_pt',
                      f'data modify storage {ST} nx.R set from storage {ST} sel.R',
                      f'execute as {ANCH} at @s run function {NS}:nxm with storage {ST} nx', f'function {NS}:moved',
                      'title @s actionbar ' + J([{'text': '옆에 또 놓기: 간격 ', 'color': 'gold'}, {'nbt': 'opt.gap', 'storage': ST, 'color': 'white'}, {'text': '칸', 'color': 'gold'}])])
# 설치 끝(11/23 사용자 "설치한 건물 자리에 남아 불편"): 유령·표시를 바로 지우고 마지막 자리만 기억 → 지팡이 좌클릭으로 다음 자리, [옆에 또 놓기]는 기억한 자리 옆
w('after.mcfunction', [f'execute as {ANCH} store result storage {ST} last.x int 1 run data get entity @s Pos[0]',
                       f'execute as {ANCH} store result storage {ST} last.y int 1 run data get entity @s Pos[1]',
                       f'execute as {ANCH} store result storage {ST} last.z int 1 run data get entity @s Pos[2]',
                       f'kill @e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy]', f'kill {GH}', f'kill @e[type=minecraft:marker,tag=bt_probe]'])
w('lastm.mcfunction', ['$summon minecraft:marker $(x).0 $(y).0 $(z).0 {Tags:["bt_anchor"]}'])
w('nxm.mcfunction', ['$function ' + NS + ':nx/r$(R) with storage ' + ST + ' nx'])
for R in range(4):
    w(f'nx/r{R}.mcfunction', [['$tp @s ~$(d) ~ ~', '$tp @s ~ ~ ~$(d)', '$tp @s ~$(nd) ~ ~', '$tp @s ~ ~ ~$(nd)'][R]])
w('gnd.mcfunction', [BUSY, NOSEL, f'execute unless data storage {ST} sel{{hg:1b}} run return run title @s actionbar ' + J({'text': '이 건물은 지면 블록이 없습니다.', 'color': 'gray'}),
                     f'execute store result score #g bt_pt run data get storage {ST} sel.gd', 'scoreboard players operation #g bt_pt *= #-1 bt_pt', 'scoreboard players add #g bt_pt 1',
                     f'execute store result storage {ST} sel.gd int 1 run scoreboard players get #g bt_pt',
                     'execute if score #g bt_pt matches 1 run title @s actionbar ' + J({'text': '지면: 넣기 — 설계도의 땅·물까지 놓음', 'color': 'gold'}),
                     'execute if score #g bt_pt matches 0 run title @s actionbar ' + J({'text': '지면: 빼기 — 건물만 놓고 그 자리 땅·물은 그대로', 'color': 'gold'})])
w('gap.mcfunction', [f'execute store result score #g bt_pt run data get storage {ST} opt.gap', 'execute if score @s bt_p matches 30 run scoreboard players remove #g bt_pt 1',
                     'execute if score @s bt_p matches 31 run scoreboard players add #g bt_pt 1', 'execute if score #g bt_pt matches ..-1 run scoreboard players set #g bt_pt 0',
                     'execute if score #g bt_pt matches 33.. run scoreboard players set #g bt_pt 32', f'execute store result storage {ST} opt.gap int 1 run scoreboard players get #g bt_pt',
                     'title @s actionbar ' + J([{'text': '줄지어 놓기 간격 ', 'color': 'gold'}, {'nbt': 'opt.gap', 'storage': ST, 'color': 'white'}, {'text': '칸', 'color': 'gold'}])])
# 땅 높이 맞추기: 바닥 발자국 아래 땅 높이(가장 낮은 곳 / 가운데값(11-4) / 가장 높은 곳)에 바닥을 맞춤
w('ground.mcfunction', [BUSY, NOSEL, f'execute unless entity {ANCH} run return 0',
                        f'execute as {ANCH} at @s unless entity {PROBE} run summon minecraft:marker ~ ~ ~ {{Tags:["bt_probe"]}}',
                        f'execute as {ANCH} at @s run function {NS}:hsm with storage {ST} sel',
                        'execute if score #hc bt_pt matches 0 run return run tellraw @s ' + J({'text': '땅 높이를 읽지 못했습니다(그 자리가 아직 불러와지지 않음).', 'color': 'red'}),
                        'scoreboard players operation #gy bt_pt = #hsum bt_pt', 'scoreboard players operation #gy bt_pt /= #hc bt_pt',
                        f'execute if score @s bt_p matches 33 run function {NS}:gmed',
                        'execute if score @s bt_p matches 32 run scoreboard players operation #gy bt_pt = #hmin bt_pt',
                        'execute if score @s bt_p matches 34 run scoreboard players operation #gy bt_pt = #hmax bt_pt',
                        f'execute store result storage {ST} gy.y int 1 run scoreboard players get #gy bt_pt',
                        f'execute as {ANCH} at @s run function {NS}:groundm with storage {ST} gy',
                        f'execute as {ANCH} at @s run function {NS}:hsm with storage {ST} sel', f'function {NS}:moved',
                        'tellraw @s ' + J([{'text': '바닥을 Y ', 'color': 'gold'}, {'score': {'name': '#gy', 'objective': 'bt_pt'}, 'color': 'white'},
                                           {'text': '에 맞춤 — 땅에 묻히는 깊이 최대 ', 'color': 'gold'}, {'score': {'name': '#dep', 'objective': 'bt_pt'}, 'color': 'white'},
                                           {'text': '칸 / 뜨는 높이 최대 ', 'color': 'gold'}, {'score': {'name': '#flo', 'objective': 'bt_pt'}, 'color': 'white'}, {'text': '칸', 'color': 'gold'}])])
w('groundm.mcfunction', ['$tp @s ~ $(y) ~'])
YM = ['안 함', '비우기만', '마당만', '마당+비탈']
w('ymode.mcfunction', [f'execute if score @s bt_p matches {35 + k} run data modify storage {ST} opt.ym set value {k}' for k in range(4)] +
  [f'execute if score @s bt_p matches {35 + k} run title @s actionbar ' + J([{'text': '둘레 정리: ', 'color': 'gold'}, {'text': YM[k], 'color': 'white'}]) for k in range(4)])
# ---------------------------------------------------------------- 대화창(동적): 첫 창(묶음·★·최근·도구), 설치 창, 설치 기록
w('dmain.mcfunction', [f'data modify storage {ST} d.a set from storage {ST} d.tabs',
                       f'data modify storage {ST} d.a append from storage {ST} fav[]', f'execute store result score #c bt_pt run data get storage {ST} fav', f'function {NS}:dpad',
                       f'data modify storage {ST} d.a append from storage {ST} recent[]', f'execute store result score #c bt_pt run data get storage {ST} recent', f'function {NS}:dpad',
                       f'data modify storage {ST} d.a append from storage {ST} d.util[]', f'function {NS}:dmainm with storage {ST} d'])
w('dpad.mcfunction', [f'scoreboard players operation #c bt_pt %= #{COLS} bt_pt', 'execute if score #c bt_pt matches 0 run return 0',
                      f'data modify storage {ST} d.a append from storage {ST} d.pad', 'scoreboard players add #c bt_pt 1', f'function {NS}:dpad'])
w('dmainm.mcfunction', ['$dialog show @s ' + snbt(dialog('건축물 설치', '위부터: 묶음 · ★ 즐겨찾기 · ↺ 최근 고른 건물 · 도구', [], COLS)).replace('actions:[]', 'actions:$(a)')])
# 설치 창(Q): 지금 상태를 본문에, 조정 버튼은 누른 뒤 창이 다시 열림(+500)
CW = 110
def cb(label, val, tip, adj=True): return dbtn(label, val + (500 if adj else 0), tip, CW)
CTL_ROWS = [cb('설치', 23, '지금 자리에 설치(겹치면 한 번 더 물음)', False), cb('취소', 25, '유령·표시 지우기', False), cb('↶ 되돌리기', 4, '마지막 설치를 설치 전으로', False), cb('다른 건물', 39, '건물 고르기 창', False),
            cb('↻ 돌리기', 21, '가운데를 축으로 시계 방향 90°'), '$(mir)', '$(fav)', cb('내 앞으로', 22, '지금 바라보는 쪽 2칸 앞으로 다시', False),
            cb('바닥: 낮은 곳', 32, '바닥을 발자국 아래 가장 낮은 땅에(뜨는 곳 없음)'), cb('바닥: 가운데', 33, '바닥을 흙 옮김이 가장 적은 높이에(발자국 아래 땅 높이의 가운데값, 자리 잡을 때 기본값)'), cb('바닥: 높은 곳', 34, '바닥을 가장 높은 땅에(묻히는 곳 없음)'), '$(gnd)',
            cb('앞 1', 11, '건물 쪽으로 1칸'), cb('뒤 1', 12, '내 쪽으로 1칸'), cb('왼 1', 13, '왼쪽 1칸'), cb('오 1', 14, '오른쪽 1칸'),
            cb('앞 5', 15, '앞 5칸'), cb('뒤 5', 16, '뒤 5칸'), cb('위 1', 19, '1칸 위'), cb('아래 1', 20, '1칸 아래'),
            '$(y3)', '$(y2)', '$(y1)', '$(y0)',
            cb('옆에 또 놓기', 29, '같은 건물을 건물 폭 + 간격만큼 옆에 다시 표시'), cb('간격 −1', 30, '줄지어 놓기 간격 줄이기'), cb('간격 +1', 31, '줄지어 놓기 간격 늘리기'), cb('설치 기록', 2, '놓은 건물 목록', False)]
def ctl_snbt():
    parts = []
    for b in CTL_ROWS: parts.append(b if isinstance(b, str) else snbt(b))
    d = dialog('$(title)', '$(info)', [], 4)
    return snbt(d).replace('actions:[]', 'actions:[' + ','.join(parts) + ']')
w('dctl.mcfunction', [f'execute unless data storage {ST} sel.n run return run function {NS}:dmain',
                      f'execute if entity @e[type=minecraft:marker,tag=bt_busy] run return run tellraw @s ' + J({'text': '설치(또는 되돌리기) 중입니다.', 'color': 'red'}),
                      f'execute as {ANCH} at @s run function {NS}:hsm with storage {ST} sel', f'execute as {ANCH} at @s run function {NS}:ov',
                      f'data modify storage {ST} c set value {{}}', f'data modify storage {ST} c.title set from storage {ST} sel.label',
                      f'execute store result storage {ST} c.dep int 1 run scoreboard players get #dep bt_pt', f'execute store result storage {ST} c.flo int 1 run scoreboard players get #flo bt_pt',
                      f'execute store result storage {ST} c.ay int 1 run scoreboard players get #ay bt_pt',
                      f'data modify storage {ST} c.dir set from storage {ST} sel.dir', f'data modify storage {ST} c.mt set from storage {ST} sel.mtxt',
                      f'data modify storage {ST} c.gap set from storage {ST} opt.gap',
                      f'data modify storage {ST} c.ov set value ""', f'execute if score #ov bt_pt matches 1 run data modify storage {ST} c.ov set value "⚠ 이미 설치한 건물과 겹칩니다(유령이 빨강). "'] +
  [f'data modify storage {ST} c.y{k} set value {snbt(cb(YM[k], 35 + k, "설치할 때 둘레 정리 방식"))}' for k in range(4)] +
  [f'execute if data storage {ST} opt{{ym:{k}}} run data modify storage {ST} c.y{k}.label set value "✔ {YM[k]}"' for k in range(4)] +
  [f'execute if data storage {ST} opt{{ym:{k}}} run data modify storage {ST} c.ym set value "{YM[k]}"' for k in range(4)] +
  [f'data modify storage {ST} c.mir set value {snbt(cb("⇋ 좌우 뒤집기", 27, "거울 모양으로(계단·문 방향은 게임이 맞춤)"))}',
   f'execute if data storage {ST} sel{{sym:1b}} run data modify storage {ST} c.mir set value {snbt(dbtn("좌우 같음", None, "대칭 건물이라 뒤집기 없음", CW))}',
   f'data modify storage {ST} c.fav set value {snbt(cb("☆ 즐겨찾기", 28, "첫 창 맨 위 줄에 모음"))}',
   f'data modify storage {ST} c.gnd set value {snbt(dbtn("지면 없음", None, "설계도에 땅 블록이 없는 건물", CW))}',
   f'execute if data storage {ST} sel{{hg:1b,gd:0}} run data modify storage {ST} c.gnd set value {snbt(cb("지면: 빼기", 41, "지금: 건물만 놓고 그 자리 땅·물은 그대로. 누르면 설계도의 땅까지 넣기"))}',
   f'execute if data storage {ST} sel{{hg:1b,gd:1}} run data modify storage {ST} c.gnd set value {snbt(cb("지면: 넣기", 41, "지금: 설계도의 땅·물까지 놓음. 누르면 건물만(빼기)"))}',
   f'function {NS}:dctlf with storage {ST} sel',
   f'function {NS}:dctli with storage {ST} c', f'function {NS}:dctlm with storage {ST} c'])
w('dctlf.mcfunction', ['$execute if data storage ' + ST + ' fav[{action:{command:"/trigger bt_p set $(i)"}}] run data modify storage ' + ST + ' c.fav.label set value "★ 즐겨찾기 빼기"'])
w('dctli.mcfunction', ['$data modify storage ' + ST + ' c.info set value "$(ov)$(dir) · $(mt) · 바닥 Y $(ay) · 땅에 묻히는 깊이 최대 $(dep)칸 / 뜨는 높이 최대 $(flo)칸 · 둘레 정리: $(ym) · 줄지어 놓기 간격 $(gap)칸"'])
w('dctlm.mcfunction', ['$dialog show @s ' + ctl_snbt()])
# 겹침이면 한 번 더 묻기
CONF = {'type': 'minecraft:confirmation', 'title': '겹칩니다', 'body': {'type': 'minecraft:plain_message', 'contents': '이미 설치한 건물과 겹칩니다. 그래도 설치할까요?\n(겹친 칸은 새 건물로 덮입니다. 둘레 정리는 기존 건물 상자를 건너뜁니다.)', 'width': 360},
        'pause': False, 'after_action': 'close', 'yes': dbtn('그래도 설치', 24, None, 140), 'no': dbtn('아니요', 6, None, 140)}
w('ask.mcfunction', [BUSY, NOSEL, f'execute unless entity {ANCH} run return run tellraw @s ' + J({'text': '표시가 없습니다. 지팡이 좌클릭으로 자리를 정하세요.', 'color': 'red'}),
                     f'execute as {ANCH} at @s run function {NS}:ov',
                     'execute if score #ov bt_pt matches 1 run return run dialog show @s ' + snbt(CONF), f'function {NS}:install'])
w('askc.mcfunction', [BUSY, NOSEL, f'execute as {ANCH} at @s run function {NS}:ov',
                      'tellraw @s ' + J([{'text': '\n정말 설치할까요? ', 'color': 'gold', 'bold': True}, {'nbt': 'sel.label', 'storage': ST, 'color': 'yellow'},
                                         {'text': '\n둘레 정리: 설치 창에서 고른 방식. 잘못 놓으면 [↶ 되돌리기](최근 20개, 순서 상관없음).\n', 'color': 'gray'}]),
                      'execute if score #ov bt_pt matches 1 run tellraw @s ' + J({'text': '⚠ 이미 설치한 건물과 겹칩니다(겹친 칸은 새 건물로 덮임).', 'color': 'red'}),
                      'tellraw @s ' + J([btn('설치 확정', 24, 'red', '지금 설치'), SP, btn('아니요', 0, 'gray', '계속 옮기기')])])
w('cancel.mcfunction', [BUSY, 'kill @e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy]', f'kill {GH}', f'kill @e[type=minecraft:marker,tag=bt_probe]', f'data remove storage {ST} sel', 'title @s actionbar ""',
                        'tellraw @s ' + J({'text': '표시를 지웠습니다.', 'color': 'gray'})])
# 설치: 겹침 검사 없이 바로(23·40에서 이미 물음)
w('install.mcfunction', [BUSY, NOSEL, f'execute unless entity {ANCH} run return run tellraw @s ' + J({'text': '표시가 없습니다. 지팡이 좌클릭으로 자리를 정하세요.', 'color': 'red'}),
                         'scoreboard players add #n bt_pt 1', 'scoreboard players operation #s bt_pt = #n bt_pt', 'scoreboard players operation #s bt_pt %= #NS bt_pt',
                         f'execute store result storage {ST} sel.slot int 1 run scoreboard players get #s bt_pt', f'execute store result storage {ST} sel.u int 1 run scoreboard players get #n bt_pt', f'function {NS}:slotfree with storage {ST} sel',
                         f'data modify storage {ST} sel.ym set from storage {ST} opt.ym', f'execute store result score #ym bt_pt run data get storage {ST} opt.ym',
                         f'kill {GH}', f'function {NS}:insm with storage {ST} sel'])
# 칸별 자연 비탈: rr(사각형 w×h, 거리 d) → 줄마다 rx → 칸마다 col
w('rr.mcfunction', ['$scoreboard players set #rw bt_pt $(w)', '$scoreboard players set #rh bt_pt $(h)', '$scoreboard players set #cd bt_pt $(d)',
                    # 11-4 안 A: 이 칸 묶음의 비탈 폭 #aw = (W[s]·(8−f) + W[t]·f) / 8
                    '$scoreboard players operation #aw bt_pt = #W$(s) bt_pt', '$scoreboard players operation #aw2 bt_pt = #W$(t) bt_pt',
                    '$scoreboard players set #fa bt_pt $(fa)', '$scoreboard players set #fb bt_pt $(f)',
                    'scoreboard players operation #aw bt_pt *= #fa bt_pt', 'scoreboard players operation #aw2 bt_pt *= #fb bt_pt',
                    'scoreboard players operation #aw bt_pt += #aw2 bt_pt', 'scoreboard players operation #aw bt_pt /= #8 bt_pt',
                    'execute if score #aw bt_pt matches ..0 run scoreboard players set #aw bt_pt 1',
                    'scoreboard players set #rj bt_pt 0', f'function {NS}:rz'])
w('rz.mcfunction', ['scoreboard players set #ri bt_pt 0', f'function {NS}:rx', 'scoreboard players add #rj bt_pt 1',
                    f'execute if score #rj bt_pt < #rh bt_pt positioned ^ ^ ^1 run function {NS}:rz'])
w('rx.mcfunction', [f'function {NS}:col', 'scoreboard players add #ri bt_pt 1', f'execute if score #ri bt_pt < #rw bt_pt positioned ^1 ^ ^ run function {NS}:rx'])
# 09-3c: 나무 줄기·잎 꼭대기를 땅으로 읽으면 그 칸만 덜 깎여 급경사가 생김 → 줄기·잎을 지나 땅까지 내려가 읽고(#h), 깎을 때는 원래 꼭대기(#ht)+6까지 걷음
w('col.mcfunction', [f'tp {PROBE} ~ -2000 ~', f'execute positioned over motion_blocking_no_leaves run tp {PROBE} ~ ~ ~',
                     f'execute store result score #h bt_pt run data get entity {PROBE} Pos[1]', 'execute if score #h bt_pt matches ..-1000 run return 0',
                     'scoreboard players operation #ht bt_pt = #h bt_pt', 'scoreboard players set #sk bt_pt 0', f'execute as {PROBE} at @s run function {NS}:colsink',
                     f'execute store result score #h bt_pt run data get entity {PROBE} Pos[1]',
                     'execute if score #ht bt_pt > #h bt_pt run scoreboard players add #ht bt_pt 6',
                     f'execute at {PROBE} if block ~ ~-1 ~ #{NS}:liquid run return 0', 'scoreboard players remove #h bt_pt 1', 'scoreboard players remove #ht bt_pt 1',
                     'scoreboard players operation #df bt_pt = #h bt_pt', 'scoreboard players operation #df bt_pt -= #G bt_pt',
                     f'execute if score #cd bt_pt matches ..{YARD} run return run function {NS}:colyard',
                     'execute unless score #ym bt_pt matches 3 run return 0',
                     # 11-4 안 A: 비탈 폭 = 이 칸 방향의 #aw(rr에서 방향 8곳 값을 섞음) + 마당 YARD칸
                     'scoreboard players operation #u bt_pt = #cd bt_pt', f'scoreboard players remove #u bt_pt {YARD}', 'scoreboard players operation #u bt_pt *= #1000 bt_pt',
                     'scoreboard players operation #u bt_pt /= #aw bt_pt', 'execute if score #u bt_pt matches 1000.. run return 0',
                     # 부드러운 곡선 s = 3u² − 2u³ (천분율)
                     'scoreboard players operation #u2 bt_pt = #u bt_pt', 'scoreboard players operation #u2 bt_pt *= #u bt_pt',
                     'scoreboard players operation #sa bt_pt = #u2 bt_pt', 'scoreboard players operation #sa bt_pt *= #3 bt_pt',
                     'scoreboard players operation #sb bt_pt = #u2 bt_pt', 'scoreboard players operation #sb bt_pt /= #1000 bt_pt', 'scoreboard players operation #sb bt_pt *= #u bt_pt',
                     'scoreboard players operation #sb bt_pt *= #2 bt_pt', 'scoreboard players operation #sa bt_pt -= #sb bt_pt', 'scoreboard players operation #sa bt_pt /= #1000 bt_pt',
                     # 09-3c: 곡선 = (직선 + smoothstep)/2 — smoothstep만 쓰면 가운데 기울기가 1.5배라 원래 가파른 비탈에서 3칸 단이 생김
                     'scoreboard players operation #sa bt_pt += #u bt_pt', 'scoreboard players operation #sa bt_pt /= #2 bt_pt',
                     'scoreboard players operation #t bt_pt = #df bt_pt', 'scoreboard players operation #t bt_pt *= #sa bt_pt', 'scoreboard players add #t bt_pt 500',
                     'scoreboard players operation #t bt_pt /= #1000 bt_pt', 'scoreboard players operation #t bt_pt += #G bt_pt',
                     f'execute if score #t bt_pt < #h bt_pt run function {NS}:colcut', f'execute if score #t bt_pt > #h bt_pt run function {NS}:colraise'])
w('colsink.mcfunction', ['scoreboard players add #sk bt_pt 1', 'execute if score #sk bt_pt matches 64.. run return 0',
                         f'execute if block ~ ~-1 ~ #{NS}:tree run return run function {NS}:colsink1'])
w('colsink1.mcfunction', ['tp @s ~ ~-1 ~', f'execute at @s run function {NS}:colsink'])
w('colyard.mcfunction', ['scoreboard players operation #t bt_pt = #G bt_pt', f'execute if score #t bt_pt > #h bt_pt run function {NS}:colraise',
                         f'execute if score #t bt_pt < #h bt_pt run function {NS}:colcut',      # 11-4: 마당 깎기도 칸마다(덮개 옮김)
                         f'execute if score #t bt_pt >= #h bt_pt if score #ht bt_pt > #h bt_pt run function {NS}:colcut'])   # 마당의 나무는 걷음
# 깎기: 맨 위에서 목표 높이까지 자연 블록 걷기(드러난 면은 그대로)
w('colcut.mcfunction', ['execute if score #ht bt_pt > #Yhi bt_pt run scoreboard players operation #ht bt_pt = #Yhi bt_pt',
                        'scoreboard players operation #a bt_pt = #t bt_pt', 'scoreboard players add #a bt_pt 1', 'execute if score #a bt_pt > #ht bt_pt run return 0',
                        f'execute store result storage {ST} cc.a int 1 run scoreboard players get #a bt_pt', f'execute store result storage {ST} cc.b int 1 run scoreboard players get #ht bt_pt',
                        # 12-16: 깎은 칸 위에 남아 공중에 뜨던 풀·꽃·눈층(땅 위 1–2칸)도 같이 걷음
                        'scoreboard players operation #a bt_pt = #ht bt_pt', 'scoreboard players add #a bt_pt 1', f'execute store result storage {ST} cc.c int 1 run scoreboard players get #a bt_pt',
                        'scoreboard players add #a bt_pt 1', f'execute store result storage {ST} cc.d int 1 run scoreboard players get #a bt_pt',
                        # 11-4 안 A: 깎기 전 원래 맨 위 땅 블록(#h)을 새 맨 위(#t)로 옮김 → 깎은 면에 흙·돌이 드러나지 않음
                        f'execute store result storage {ST} cc.h int 1 run scoreboard players get #h bt_pt', f'execute store result storage {ST} cc.t int 1 run scoreboard players get #t bt_pt',
                        f'execute if score #h bt_pt > #t bt_pt if score #t bt_pt >= #Ylo bt_pt run function {NS}:colcov with storage {ST} cc',
                        f'function {NS}:colcutm with storage {ST} cc',
                        # 09-3c: 깎은 밑이 빈 굴이면 땅이 목표보다 낮아짐 → 다시 읽어 낮으면 높이기(그 칸 맨 위 블록 복사, 6칸까지)
                        f'tp {PROBE} ~ -2000 ~', f'execute positioned over motion_blocking_no_leaves run tp {PROBE} ~ ~ ~',
                        f'execute store result score #h bt_pt run data get entity {PROBE} Pos[1]', 'execute if score #h bt_pt matches ..-1000 run return 0',
                        f'execute at {PROBE} if block ~ ~-1 ~ #{NS}:liquid run return 0', 'scoreboard players remove #h bt_pt 1',
                        f'execute if score #t bt_pt > #h bt_pt run function {NS}:colraise'])
w('colcutm.mcfunction', [f'$fill ~ $(a) ~ ~ $(b) ~ minecraft:air replace #{NS}:yard_clear strict', f'$fill ~ $(c) ~ ~ $(d) ~ minecraft:air replace #{NS}:plants strict'])
w('colcov.mcfunction', ['$clone from minecraft:overworld ~ $(h) ~ ~ $(h) ~ to minecraft:overworld ~ $(t) ~ strict'])
# 높이기: 그 칸 맨 위 블록을 위로 이어 붙임(6칸 넘게 낮으면 절벽으로 보고 그대로)
w('colraise.mcfunction', ['scoreboard players operation #k bt_pt = #t bt_pt', 'scoreboard players operation #k bt_pt -= #h bt_pt', 'execute if score #k bt_pt matches 7.. run return 0',
                          'execute if score #h bt_pt < #Ylo bt_pt run return 0', 'execute if score #t bt_pt > #Yhi bt_pt run return 0',
                          f'execute store result storage {ST} cc.h int 1 run scoreboard players get #h bt_pt', 'scoreboard players operation #y bt_pt = #h bt_pt', f'function {NS}:colr'])
w('colr.mcfunction', ['scoreboard players add #y bt_pt 1', 'execute if score #y bt_pt > #t bt_pt run return 0',
                      f'execute store result storage {ST} cc.y int 1 run scoreboard players get #y bt_pt', f'function {NS}:colrm with storage {ST} cc', f'function {NS}:colr'])
w('colrm.mcfunction', ['$clone from minecraft:overworld ~ $(h) ~ ~ $(h) ~ to minecraft:overworld ~ $(y) ~ strict'])
w('wlud.mcfunction', ['$return run execute in ' + NS + ':undo$(slot) run function ' + NS + ':wlu/$(wf) {v:0}'])
w('slotfree.mcfunction', ['$data remove storage ' + ST + ' log[{slot:$(slot)}].slot'])
w('insm.mcfunction', ['$function ' + NS + ':ins/$(n)_r$(r)_$(gm) with storage ' + ST + ' sel'])
# ---------------------------------------------------------------- 둘레 정리 재질(설치 순간 둘레 4곳의 땅을 읽음)
MATS = [('grass_block', 'grass_block', 'dirt'), ('dirt', 'grass_block', 'dirt'), ('rooted_dirt', 'grass_block', 'dirt'), ('coarse_dirt', 'coarse_dirt', 'dirt'),
        ('podzol', 'podzol', 'dirt'), ('mycelium', 'mycelium', 'dirt'), ('moss_block', 'moss_block', 'dirt'), ('pale_moss_block', 'pale_moss_block', 'dirt'),
        ('mud', 'mud', 'mud'), ('muddy_mangrove_roots', 'mud', 'mud'), ('packed_mud', 'packed_mud', 'packed_mud'), ('clay', 'clay', 'dirt'),
        ('sand', 'sand', 'sandstone'), ('red_sand', 'red_sand', 'red_sandstone'), ('sandstone', 'sandstone', 'sandstone'), ('red_sandstone', 'red_sandstone', 'red_sandstone'),
        ('gravel', 'gravel', 'stone'), ('stone', 'stone', 'stone'), ('andesite', 'andesite', 'andesite'), ('diorite', 'diorite', 'diorite'), ('granite', 'granite', 'granite'),
        ('tuff', 'tuff', 'tuff'), ('calcite', 'calcite', 'calcite'), ('deepslate', 'deepslate', 'deepslate'), ('basalt', 'basalt', 'basalt'), ('blackstone', 'blackstone', 'blackstone'),
        ('terracotta', 'terracotta', 'terracotta')] + [(f'{c}_terracotta', f'{c}_terracotta', f'{c}_terracotta') for c in
        ('white', 'orange', 'yellow', 'brown', 'red', 'light_gray', 'gray', 'black', 'magenta', 'light_blue', 'lime', 'pink', 'cyan', 'purple', 'blue', 'green')]
w('matp.mcfunction', ['execute if block ~ ~-1 ~ minecraft:snow run scoreboard players set #snow bt_pt 1',
                      'execute if block ~ ~ ~ minecraft:snow run scoreboard players set #snow bt_pt 1', 'execute if block ~ ~-1 ~ minecraft:snow_block run scoreboard players set #snow bt_pt 1',
                      'execute if block ~ ~-1 ~ minecraft:powder_snow run scoreboard players set #snow bt_pt 1', 'execute if block ~ ~-1 ~ minecraft:grass_block[snowy=true] run scoreboard players set #snow bt_pt 1',
                      f'execute if score #snow bt_pt matches 1 run data modify storage {ST} sel.T set value "grass_block[snowy=true]"',
                      f'execute if score #snow bt_pt matches 1 run data modify storage {ST} sel.F set value "dirt"',
                      'execute if score #snow bt_pt matches 1 run return run scoreboard players set #mf bt_pt 1',
                      'execute if block ~ ~-1 ~ #minecraft:replaceable run return 0'] +
  [f'execute if block ~ ~-1 ~ minecraft:{b} run return run function {NS}:mat/{i}' for i, (b, _, _) in enumerate(MATS)])
for i, (b, t_, f_) in enumerate(MATS):
    w(f'mat/{i}.mcfunction', [f'data modify storage {ST} sel.T set value "{t_}"', f'data modify storage {ST} sel.F set value "{f_}"', 'scoreboard players set #mf bt_pt 1'])
# ---------------------------------------------------------------- 블록 태그: 지팡이 통과 / 둘레 비울 것 / 둘레 메울 자리
btag = OUT / 'data' / NS / 'tags' / 'block'; btag.mkdir(parents=True, exist_ok=True)
opt_ = lambda ids: [{'id': i if i.startswith('#') else f'minecraft:{i}', 'required': False} for i in ids]
PLANTS = ['short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'snow', 'vine', 'glow_lichen',
          'sweet_berry_bush', 'cobweb', 'hanging_roots', 'pale_hanging_moss', 'resin_clump', 'moss_carpet', 'pale_moss_carpet', 'sugar_cane', 'cactus', 'cactus_flower', 'bamboo',
          'brown_mushroom', 'red_mushroom', 'azalea', 'flowering_azalea', 'big_dripleaf', 'big_dripleaf_stem', 'small_dripleaf', 'spore_blossom', 'cocoa', 'pink_petals', 'wildflowers',
          'pumpkin', 'melon', 'bee_nest', 'mangrove_propagule', 'twisting_vines', 'weeping_vines']
json.dump({'values': ['#minecraft:air'] + opt_(['#minecraft:leaves', '#minecraft:flowers', '#minecraft:saplings', 'light', 'structure_void', 'barrier'] + PLANTS)}, open(btag / 'wand_pass.json', 'w'))
json.dump({'values': opt_(['#minecraft:dirt', '#minecraft:substrate_overworld', '#minecraft:grass_blocks', '#minecraft:mud', '#minecraft:moss_blocks', 'grass_block', 'podzol', 'mycelium', 'moss_block', 'pale_moss_block', '#minecraft:sand', '#minecraft:base_stone_overworld', '#minecraft:logs', '#minecraft:leaves', '#minecraft:flowers', '#minecraft:saplings',
                           '#minecraft:snow', '#minecraft:terracotta', '#minecraft:ice', '#minecraft:coal_ores', '#minecraft:iron_ores', '#minecraft:copper_ores', '#minecraft:gold_ores',
                           '#minecraft:redstone_ores', '#minecraft:lapis_ores', '#minecraft:emerald_ores', '#minecraft:diamond_ores',
                           'gravel', 'clay', 'sandstone', 'red_sandstone', 'cobblestone', 'mossy_cobblestone', 'packed_mud', 'magma_block', 'obsidian', 'basalt', 'smooth_basalt',
                           'blackstone', 'dripstone_block', 'pointed_dripstone', 'amethyst_block', 'dirt_path', 'farmland', 'mangrove_roots', 'muddy_mangrove_roots',
                           'brown_mushroom_block', 'red_mushroom_block', 'mushroom_stem', 'suspicious_sand', 'suspicious_gravel'] + PLANTS)}, open(btag / 'yard_clear.json', 'w'))
json.dump({'values': ['#minecraft:air'] + opt_(['#minecraft:leaves', '#minecraft:flowers', '#minecraft:saplings'] + PLANTS)}, open(btag / 'yard_fill.json', 'w'))
json.dump({'values': opt_(['#minecraft:flowers', '#minecraft:saplings'] + PLANTS)}, open(btag / 'plants.json', 'w'))   # 12-16: 깎은 칸 위에 뜨는 것
json.dump({'values': opt_(['water', 'lava', 'bubble_column'])}, open(btag / 'liquid.json', 'w'))
# 09-3c: 칸별 비탈에서 땅 높이를 읽을 때 지나칠 나무 블록
json.dump({'values': opt_(['#minecraft:logs', '#minecraft:leaves', 'brown_mushroom_block', 'red_mushroom_block', 'mushroom_stem', 'bamboo', 'bee_nest', 'cocoa', 'vine',
                           'mangrove_roots', 'moss_carpet', 'pale_moss_carpet', 'pale_hanging_moss', 'snow'])}, open(btag / 'tree.json', 'w'))
# ---------------------------------------------------------------- 건축 지팡이(11/21) + F = 건물 고르기, Q = 설치 창(11/23)
WITEM = 'minecraft:carrot_on_a_stick[minecraft:custom_data~{bt_wand:1b}]'
WGIVE = ('give @s minecraft:carrot_on_a_stick[minecraft:custom_data={bt_wand:1b},minecraft:item_name={text:"건축 지팡이",color:"gold"},'
         'minecraft:lore=[{text:"좌클릭: 바라보는 블록 위로 옮기기",color:"gray",italic:false},{text:"우클릭: 시계 방향 90° 돌리기",color:"gray",italic:false},'
         '{text:"웅크리고 좌클릭 / 우클릭: 1칸 위 / 아래",color:"gray",italic:false},{text:"F: 건물 고르기 창 · Q: 설치 창",color:"yellow",italic:false}],'
         'minecraft:item_model="minecraft:breeze_rod",minecraft:enchantment_glint_override=true,minecraft:unbreakable={},'
         'minecraft:tool={rules:[],can_destroy_blocks_in_creative:false}] 1')
HAS = f'items entity @s container.* {WITEM}'
w('wand/give.mcfunction', [f'execute if {HAS} run return run tellraw @s ' + J({'text': '건축 지팡이가 이미 가방에 있습니다.', 'color': 'gray'}),
                           WGIVE, 'tellraw @s ' + J({'text': '건축 지팡이를 받았습니다. 좌클릭 옮기기 · 우클릭 돌리기 · F 건물 고르기 · Q 설치 창', 'color': 'gold'})])
w('wand/givem.mcfunction', [f'execute if {HAS} run return 0', f'execute if items entity @s weapon.offhand {WITEM} run return 0', WGIVE])
pdir = OUT / 'data' / NS / 'predicate'; pdir.mkdir(parents=True, exist_ok=True)
json.dump({'condition': 'minecraft:entity_properties', 'entity': 'this', 'predicate': {'flags': {'is_sneaking': True}}}, open(pdir / 'sneak.json', 'w'))
ME = '@a[tag=bt_me,limit=1]'
IA = 'minecraft:interaction'
w('wand/tick.mcfunction', ['scoreboard players add #wa bt_pt 1', 'execute if score #wa bt_pt matches 2.. run scoreboard players set #wa bt_pt 0',
                           f'execute as @a if items entity @s weapon.offhand {WITEM} run function {NS}:wand/swapf',
                           f'execute as @e[type=minecraft:item] if items entity @s contents {WITEM} run function {NS}:wand/drop',
                           f'execute as @a at @s run function {NS}:wand/player',
                           f'kill @e[type={IA},tag=bt_click,tag=!bt_seen]', f'tag @e[type={IA},tag=bt_click] remove bt_seen'])
# F(손 바꾸기)로 지팡이가 왼손에 가면: 원래 손 물건과 다시 바꿔 놓고 건물 고르기 창
TMP = '@e[type=minecraft:item_display,tag=bt_tmp,limit=1]'
w('wand/swapf.mcfunction', [f'execute unless items entity @s weapon.mainhand * run item replace entity @s weapon.mainhand from entity @s weapon.offhand',
                            f'execute if items entity @s weapon.mainhand {WITEM} run return run function {NS}:wand/swapf2',
                            f'summon minecraft:item_display ~ ~-5 ~ {{Tags:["bt_tmp"]}}', f'item replace entity {TMP} contents from entity @s weapon.mainhand',
                            'item replace entity @s weapon.mainhand from entity @s weapon.offhand', f'item replace entity @s weapon.offhand from entity {TMP} contents',
                            f'kill @e[type=minecraft:item_display,tag=bt_tmp]', f'function {NS}:wand/fopen'])
w('wand/swapf2.mcfunction', ['execute if items entity @s weapon.offhand ' + WITEM + ' run item replace entity @s weapon.offhand with minecraft:air', f'function {NS}:wand/fopen'])
w('wand/fopen.mcfunction', [f'function {NS}:dmain'])
# Q(버리기)로 지팡이를 던지면: 던진 사람 손에 되돌리고 설치 창
w('wand/drop.mcfunction', ['tag @s add bt_drop', f'execute on origin run function {NS}:wand/dropb', 'tag @s remove bt_drop'])
w('wand/dropb.mcfunction', [f'execute unless items entity @s weapon.mainhand * run item replace entity @s weapon.mainhand from entity @e[type=minecraft:item,tag=bt_drop,limit=1] contents',
                            f'execute unless items entity @s weapon.mainhand {WITEM} run function {NS}:wand/givem',
                            f'kill @e[type=minecraft:item,tag=bt_drop]', f'function {NS}:dctl'])
w('wand/player.mcfunction', [f'execute unless items entity @s weapon.mainhand {WITEM} run return run scoreboard players reset @s bt_use',
                             f'execute unless score @s bt_id matches 1.. run function {NS}:wand/newid',
                             'scoreboard players operation #id bt_pt = @s bt_id', 'tag @s add bt_me',
                             'scoreboard players set #found bt_pt 0', 'scoreboard players set #rc bt_pt 0',
                             f'execute as @e[type={IA},tag=bt_click] if score @s bt_id = #id bt_pt run function {NS}:wand/own',
                             f'execute if score #found bt_pt matches 0 run function {NS}:wand/spawn',
                             f'execute if score #rc bt_pt matches 0 if score @s bt_use matches 1.. run function {NS}:wand/right',
                             'scoreboard players reset @s bt_use',
                             f'execute if score #wa bt_pt matches 0 if data storage {ST} sel.n unless entity @e[type=minecraft:marker,tag=bt_busy] run function {NS}:wand/aim',
                             'tag @s remove bt_me'])
w('wand/newid.mcfunction', ['scoreboard players add #ids bt_pt 1', 'scoreboard players operation @s bt_id = #ids bt_pt'])
w('wand/spawn.mcfunction', [f'execute anchored eyes positioned ^ ^ ^ run summon {IA} ~ ~-1.25 ~ {{Tags:["bt_click","bt_new","bt_seen"],width:2.5f,height:2.5f,response:0b}}',
                            f'scoreboard players operation @e[type={IA},tag=bt_new] bt_id = #id bt_pt', f'tag @e[type={IA},tag=bt_new] remove bt_new'])
w('wand/own.mcfunction', ['scoreboard players set #found bt_pt 1', 'tag @s add bt_seen',
                          f'execute at {ME} anchored eyes positioned ^ ^ ^ run tp @s ~ ~-1.25 ~',
                          f'execute if data entity @s attack on attacker if entity @s[tag=bt_me] at @s run function {NS}:wand/left',
                          f'execute if data entity @s interaction on target if entity @s[tag=bt_me] at @s run function {NS}:wand/right',
                          f'execute if data entity @s interaction run scoreboard players set #rc bt_pt 1',
                          'data remove entity @s attack', 'data remove entity @s interaction'])
WNO = lambda msg: 'return run title @s actionbar ' + J({'text': msg, 'color': 'red'})
WCHK = [f'execute if entity @e[type=minecraft:marker,tag=bt_busy] run ' + WNO('설치(또는 되돌리기) 중입니다.'),
        f'execute unless data storage {ST} sel.n run ' + WNO('먼저 건물을 고르세요 (지팡이를 든 채 F, 또는 G 키)')]
w('wand/left.mcfunction', WCHK + [f'execute if predicate {NS}:sneak as {ANCH} at @s run tp @s ~ ~1 ~',
                                  f'execute unless predicate {NS}:sneak run function {NS}:wand/move', f'function {NS}:moved'])
w('wand/right.mcfunction', WCHK + [f'execute unless entity {ANCH} run ' + WNO('표시가 없습니다. 좌클릭으로 자리를 정하세요.'),
                                   f'execute if predicate {NS}:sneak as {ANCH} at @s run tp @s ~ ~-1 ~',
                                   f'execute unless predicate {NS}:sneak as {ANCH} at @s run function {NS}:rotm with storage {ST} sel', f'function {NS}:moved'])
w('wand/move.mcfunction', ['scoreboard players set #mode bt_pt 1', 'scoreboard players set #hit bt_pt 0', 'scoreboard players set #r bt_pt 0',
                           f'execute anchored eyes positioned ^ ^ ^ anchored feet run function {NS}:wand/ray',
                           'execute if score #hit bt_pt matches 0 run ' + WNO('바라보는 곳에 땅이 없습니다(120칸 안).')])
w('wand/aim.mcfunction', ['scoreboard players set #mode bt_pt 0', 'scoreboard players set #hit bt_pt 0', 'scoreboard players set #r bt_pt 0',
                          f'execute anchored eyes positioned ^ ^ ^ anchored feet run function {NS}:wand/ray'])
w('wand/ray.mcfunction', [f'execute unless block ~ ~ ~ #{NS}:wand_pass run return run function {NS}:wand/hit',
                          'scoreboard players add #r bt_pt 1', f'execute if score #r bt_pt matches ..479 positioned ^ ^ ^0.25 run function {NS}:wand/ray'])
w('wand/hit.mcfunction', ['scoreboard players set #hit bt_pt 1',
                          'execute if score #mode bt_pt matches 0 align xyz run return run particle minecraft:dust{color:[0.2,0.75,1.0],scale:1.3} ~0.5 ~1.1 ~0.5 0.2 0 0.2 0 4 force @s',
                          f'execute unless entity {ANCH} align xyz run summon minecraft:marker ~ ~1 ~ {{Tags:["bt_anchor"]}}',
                          f'execute align xyz run tp {ANCH} ~ ~1 ~', f'function {NS}:gdef'])   # 11-4: 바닥 기본값 = 흙 옮김이 가장 적은 높이
# ---------------------------------------------------------------- 설치 기록: 창(이동·되돌리기) / 채팅(예비)
# 11/26 B(09-3d) 판 가드: 기록(rec)에 설치 도구 판 번호 v를 넣음. 되돌리기 범위(보관 상자)를 바꾸는 판에서는 BT_VER를 올린다 →
#   판 번호가 다른(없는) 예전 기록은 되돌리기를 거부하고(창에는 "예전 판 — 되돌리기 없음"), 순서 상관없는 되돌리기도 그 보관본을 고치지 않음.
BT_VER = 3          # 11-4(11/27): 둘레 정리 안 A(둥근 마당 3칸·방향별 비탈 폭·덮개 옮김) — 되돌리기 범위는 같지만 정리 방식이 달라 판을 올림
VOLD = '예전 판 설치 도구로 놓은 건물이라 게임 안에서 되돌릴 수 없습니다. 필요하면 직접 지워 주세요.'
w('logd.mcfunction', [f'data modify storage {ST} d.a set value []', f'data remove storage {ST} it', f'data modify storage {ST} it set from storage {ST} log', 'scoreboard players set #li bt_pt 0',
                      f'function {NS}:logdl',
                      f'data modify storage {ST} d.a append value {snbt(dbtn("◀ 처음", 5, None, 250))}', f'data modify storage {ST} d.a append value {snbt(dbtn("↶ 마지막 되돌리기", 4, None, 250))}',
                      f'execute store result storage {ST} d.cnt int 1 run data get storage {ST} log', f'function {NS}:logdm with storage {ST} d'])
w('logdm.mcfunction', ['$dialog show @s ' + snbt(dialog('설치 기록 ($(cnt))', '이름을 누르면 그 건물 앞으로 이동합니다. [↶ 이것 되돌리기]: 최근 20개는 순서 상관없이 설치 전 모습으로(뒤에 놓은 건물은 그대로 남김).', [], 2)).replace('actions:[]', 'actions:$(a)')])
w('logdl.mcfunction', [f'execute unless data storage {ST} it[0] run return 0', f'data modify storage {ST} t set from storage {ST} it[0]',
                       'scoreboard players operation #k bt_pt = #li bt_pt', 'scoreboard players add #k bt_pt 20000', f'execute store result storage {ST} t.k int 1 run scoreboard players get #k bt_pt',
                       'scoreboard players add #k bt_pt 10000', f'execute store result storage {ST} t.k2 int 1 run scoreboard players get #k bt_pt',
                       f'execute unless data storage {ST} t.px run data modify storage {ST} t.px set from storage {ST} t.x', f'execute unless data storage {ST} t.pz run data modify storage {ST} t.pz set from storage {ST} t.z',
                       f'function {NS}:logde with storage {ST} t',
                       f'execute store result score #lu bt_pt run data get storage {ST} t.u', 'scoreboard players operation #d bt_pt = #n bt_pt', 'scoreboard players operation #d bt_pt -= #lu bt_pt',
                       f'execute if data storage {ST} t{{v:{BT_VER}}} if data storage {ST} t.slot unless data storage {ST} t.blended run function {NS}:logdu with storage {ST} t',
                       f'execute unless data storage {ST} t{{v:{BT_VER}}} run data modify storage {ST} d.a append value {snbt(dbtn("예전 판 — 되돌리기 없음", None, VOLD, 250))}',
                       f'execute if data storage {ST} t{{v:{BT_VER}}} unless data storage {ST} t.slot run data modify storage {ST} d.a append value {snbt(dbtn("", None, None, 250))}',
                       f'execute if data storage {ST} t{{v:{BT_VER}}} if data storage {ST} t.slot if data storage {ST} t.blended run data modify storage {ST} d.a append value {snbt(dbtn("", None, None, 250))}',
                       f'data remove storage {ST} it[0]', 'scoreboard players add #li bt_pt 1', f'function {NS}:logdl'])
w('logde.mcfunction', ['$data modify storage ' + ST + ' d.a append value {label:"$(label)  ($(x), $(y), $(z))",tooltip:"여기로 이동",width:250,action:{type:"run_command",command:"/trigger bt_p set $(k)"}}'])
w('logdu.mcfunction', ['$data modify storage ' + ST + ' d.a append value {label:"↶ 이것 되돌리기",tooltip:"$(label)을 설치 전 모습으로",width:250,action:{type:"run_command",command:"/trigger bt_p set $(k2)"}}'])
w('logc.mcfunction', ['tellraw @s ' + J({'text': '\n── 설치 기록 (이름 = 이동, ↶ = 되돌리기) ──', 'color': 'gold'}), f'data remove storage {ST} it', f'data modify storage {ST} it set from storage {ST} log',
                      'scoreboard players set #li bt_pt 0', f'function {NS}:logcl'])
w('logcl.mcfunction', [f'execute unless data storage {ST} it[0] run return 0', f'data modify storage {ST} t set from storage {ST} it[0]',
                       'scoreboard players operation #k bt_pt = #li bt_pt', 'scoreboard players add #k bt_pt 20000', f'execute store result storage {ST} t.k int 1 run scoreboard players get #k bt_pt',
                       'scoreboard players add #k bt_pt 10000', f'execute store result storage {ST} t.k2 int 1 run scoreboard players get #k bt_pt', f'function {NS}:logce with storage {ST} t',
                       f'data remove storage {ST} it[0]', 'scoreboard players add #li bt_pt 1', f'function {NS}:logcl'])
w('logce.mcfunction', ['$tellraw @s [{"text":"[$(label)]","color":"white","click_event":{"action":"run_command","command":"/trigger bt_p set $(k)"},"hover_event":{"action":"show_text","value":"여기로 이동"}},'
                       '{"text":" ($(x) $(y) $(z)) "},{"text":"[↶]","color":"light_purple","click_event":{"action":"run_command","command":"/trigger bt_p set $(k2)"},"hover_event":{"action":"show_text","value":"이것 되돌리기(최근 20개, 순서 상관없음)"}}]'])
w('logtp.mcfunction', ['scoreboard players operation #k bt_pt = @s bt_p', 'scoreboard players remove #k bt_pt 20000', f'execute store result storage {ST} req.i int 1 run scoreboard players get #k bt_pt',
                       f'function {NS}:logtpm with storage {ST} req'])
w('logtpm.mcfunction', ['$execute unless data storage ' + ST + ' log[$(i)] run return run tellraw @s ' + J({'text': '그 기록이 없습니다(창을 다시 여세요).', 'color': 'red'}),
                        '$data modify storage ' + ST + ' t set from storage ' + ST + ' log[$(i)]',
                        f'execute unless data storage {ST} t.px run data modify storage {ST} t.px set from storage {ST} t.x', f'execute unless data storage {ST} t.pz run data modify storage {ST} t.pz set from storage {ST} t.z',
                        f'function {NS}:logtpm2 with storage {ST} t'])
w('logtpm2.mcfunction', ['$tp @s $(px) $(y) $(pz) facing $(x) $(y) $(z)', '$tellraw @s {"text":"이동: $(label)","color":"gray"}'])
# 설치 기록 남기기(설치 끝)
w('rec.mcfunction', [f'data modify storage {ST} cur set value {{}}', f'data modify storage {ST} cur.v set value {BT_VER}'] + [f'data modify storage {ST} cur.{k} set from storage {ST} sel.{k}' for k in ('n', 'r', 'gm', 'm', 'label', 'slot', 'u', 'ym', 'gd')] +
  [f'execute store result storage {ST} cur.x int 1 run data get entity @s Pos[0]', f'execute store result storage {ST} cur.y int 1 run data get entity @s Pos[1]',
   f'execute store result storage {ST} cur.z int 1 run data get entity @s Pos[2]', f'execute store result storage {ST} cur.t int 1 run time query gametime',
   f'function {NS}:bxm with storage {ST} sel'] +
  [f'execute store result storage {ST} cur.box.{k} int 1 run scoreboard players get #w{k} bt_pt' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  [f'execute store result storage {ST} cur.ex.{k} int 1 run scoreboard players get #f{k} bt_pt' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  [f'execute store result storage {ST} cur.px int 1 run scoreboard players get #wpx bt_pt', f'execute store result storage {ST} cur.pz int 1 run scoreboard players get #wpz bt_pt',
   f'data modify storage {ST} log append from storage {ST} cur',
   'tellraw @a ' + J([{'text': '설치 끝: ', 'color': 'green', 'bold': True}, {'nbt': 'cur.label', 'storage': ST, 'color': 'yellow'},
                      {'text': '  (', 'color': 'gray'}, {'nbt': 'cur.x', 'storage': ST}, {'text': ' '}, {'nbt': 'cur.y', 'storage': ST}, {'text': ' '},
                      {'nbt': 'cur.z', 'storage': ST}, {'text': ')  ', 'color': 'gray'}, btn('옆에 또 놓기', 29, 'aqua', '같은 건물을 건물 폭 + 간격만큼 옆에'), SP,
                      btn('다른 건물', 5, 'green', '건물 고르기 창'), SP, btn('↶ 되돌리기', 4, 'light_purple', '방금 설치를 설치 전 모습으로'),
                      {'text': '  BTPLACE ', 'color': 'gray'}, {'nbt': 'cur', 'storage': ST, 'color': 'dark_gray'}])])
# ---------------------------------------------------------------- 되돌리기: 마지막(4) / 기록 i(30000+i). 최근 5개만, 뒤에 놓은 건물과 범위가 겹치면 거절
UNDO_NO = lambda msg: 'return run tellraw @s ' + J({'text': msg, 'color': 'red'})
w('undo.mcfunction', [BUSY, f'execute unless data storage {ST} log[-1] run ' + UNDO_NO('되돌릴 설치가 없습니다.'),
                      f'execute store result score #k bt_pt run data get storage {ST} log', 'scoreboard players remove #k bt_pt 1', f'function {NS}:undok'])
w('undoi.mcfunction', [BUSY, 'scoreboard players operation #k bt_pt = @s bt_p', 'scoreboard players remove #k bt_pt 30000', f'function {NS}:undok'])
w('undok.mcfunction', [f'execute store result storage {ST} req.i int 1 run scoreboard players get #k bt_pt', f'function {NS}:undokm with storage {ST} req'])
w('undokm.mcfunction', ['$execute unless data storage ' + ST + ' log[$(i)] run ' + UNDO_NO('그 기록이 없습니다(창을 다시 여세요).'),
                        '$data modify storage ' + ST + ' ucur set from storage ' + ST + ' log[$(i)]', '$data modify storage ' + ST + ' ucur.idx set value $(i)',
                        f'execute unless data storage {ST} ucur{{v:{BT_VER}}} run ' + UNDO_NO(VOLD),
                        f'execute unless data storage {ST} ucur.slot run ' + UNDO_NO('보관본이 없어 게임 안에서 못 되돌립니다(최근 20개만 보관). 검토 세션에 알려 주세요.'),
                        f'execute if data storage {ST} ucur.blended run ' + UNDO_NO('지형 다듬기를 한 설치라 게임 안에서 못 되돌립니다. 검토 세션에 알려 주세요.'),
                        f'execute store result score #lu bt_pt run data get storage {ST} ucur.u', 'scoreboard players operation #d bt_pt = #n bt_pt', 'scoreboard players operation #d bt_pt -= #lu bt_pt',
                        f'function {NS}:undom with storage {ST} ucur'])
# 뒤에 놓은 기록(i+1…)의 보관 범위가 이 기록의 보관 범위와 겹치는지
w('undolater.mcfunction', ['scoreboard players set #late bt_pt 0'] + [f'execute store result score #u{k} bt_pt run data get storage {ST} ucur.ex.{k}' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  [f'data remove storage {ST} it', f'data modify storage {ST} it set from storage {ST} log', f'execute store result score #j bt_pt run data get storage {ST} ucur.idx', f'function {NS}:undolsk'])
w('undolsk.mcfunction', ['execute if score #j bt_pt matches ..-1 run return run function ' + NS + ':undoll', f'data remove storage {ST} it[0]', 'scoreboard players remove #j bt_pt 1', f'function {NS}:undolsk'])
w('undoll.mcfunction', [f'execute unless data storage {ST} it[0] run return 0', f'execute if data storage {ST} it[0].ex run function {NS}:undolc', f'data remove storage {ST} it[0]', f'function {NS}:undoll'])
w('undolc.mcfunction', [f'execute store result score #o{k} bt_pt run data get storage {ST} it[0].ex.{k}' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  ['execute if score #ux1 bt_pt <= #ox2 bt_pt if score #ox1 bt_pt <= #ux2 bt_pt if score #uz1 bt_pt <= #oz2 bt_pt if score #oz1 bt_pt <= #uz2 bt_pt '
   'if score #uy1 bt_pt <= #oy2 bt_pt if score #oy1 bt_pt <= #uy2 bt_pt run scoreboard players set #late bt_pt 1'])
# 09-3c: 멀리 있는(불러와지지 않은) 기록을 되돌리면 표지가 안 보이는 칸에 생겨 되돌리기가 헛돎 → 표지 자리 청크를 먼저 강제 로드하고 불러와진 뒤 표지
w('undom.mcfunction', [f'data modify storage {ST} uwait set value 1b', '$execute in minecraft:overworld run forceload add $(x) $(z)', f'schedule function {NS}:undow 2t replace'])
w('undow.mcfunction', [f'execute store result score #ok bt_pt run function {NS}:undold with storage {ST} ucur',
                       'execute if score #ok bt_pt matches 0 run title @a actionbar ' + J({'text': '되돌리기 준비: 그 자리 땅을 불러오는 중…', 'color': 'gray'}),
                       f'execute if score #ok bt_pt matches 0 run return run schedule function {NS}:undow 5t replace',
                       f'function {NS}:undos with storage {ST} ucur'])
w('undold.mcfunction', ['$execute in minecraft:overworld if loaded $(x) $(y) $(z) run return 1', 'return 0'])
w('undos.mcfunction', [f'data remove storage {ST} uwait', '$summon minecraft:marker $(x) $(y) $(z) {Tags:["bt_busy","bt_undo"]}', '$function ' + NS + ':und/$(n)_r$(r) with storage ' + ST + ' ucur'])
# ---------------------------------------------------------------- 기존 건물 상자 지키기: 둘레 정리 뒤 (기존 상자 ∩ 이번 보관 범위)를 보관본에서 다시 복사
w('protsrc.mcfunction', ['$data modify storage ' + ST + ' cqsrc set value "' + NS + ':undo$(slot)"'])
w('prot.mcfunction', [f'function {NS}:protsrc with storage {ST} sel', f'data remove storage {ST} pit', f'data modify storage {ST} pit set from storage {ST} log', f'data modify storage {ST} cq set value []', f'function {NS}:protl', f'function {NS}:cql'])
w('protl.mcfunction', [f'execute unless data storage {ST} pit[0] run return 0', f'execute if data storage {ST} pit[0].box run function {NS}:protc', f'data remove storage {ST} pit[0]', f'function {NS}:protl'])
w('protc.mcfunction', [f'execute store result score #o{k} bt_pt run data get storage {ST} pit[0].box.{k}' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  ['execute unless score #fx1 bt_pt <= #ox2 bt_pt run return 0', 'execute unless score #ox1 bt_pt <= #fx2 bt_pt run return 0', 'execute unless score #fz1 bt_pt <= #oz2 bt_pt run return 0',
   'execute unless score #oz1 bt_pt <= #fz2 bt_pt run return 0', 'execute unless score #fy1 bt_pt <= #oy2 bt_pt run return 0', 'execute unless score #oy1 bt_pt <= #fy2 bt_pt run return 0'] +
  [f'scoreboard players operation #o{k}1 bt_pt > #f{k}1 bt_pt' for k in 'xyz'] + [f'scoreboard players operation #o{k}2 bt_pt < #f{k}2 bt_pt' for k in 'xyz'] +
  [f'data modify storage {ST} cb set value {{}}'] + [f'execute store result storage {ST} cb.{k} int 1 run scoreboard players get #o{k} bt_pt' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  [f'data modify storage {ST} cb.src set from storage {ST} cqsrc', f'data modify storage {ST} cb.dst set value "minecraft:overworld"', f'data modify storage {ST} cq append from storage {ST} cb'])
# 복사 대기열: 32768칸보다 크면 가장 긴 축을 반으로 나눠 다시 넣음
w('cql.mcfunction', [f'execute unless data storage {ST} cq[0] run return 0', f'data modify storage {ST} cb set from storage {ST} cq[0]', f'data remove storage {ST} cq[0]',
                     f'function {NS}:cqb', f'function {NS}:cql'])
w('cqb.mcfunction', [f'execute store result score #c{k} bt_pt run data get storage {ST} cb.{k}' for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')] +
  [f'scoreboard players operation #d{k} bt_pt = #c{k}2 bt_pt' for k in 'xyz'] + [f'scoreboard players operation #d{k} bt_pt -= #c{k}1 bt_pt' for k in 'xyz'] +
  [f'scoreboard players add #d{k} bt_pt 1' for k in 'xyz'] +
  ['scoreboard players operation #v bt_pt = #dx bt_pt', 'scoreboard players operation #v bt_pt *= #dy bt_pt', 'scoreboard players operation #v bt_pt *= #dz bt_pt',
   f'execute if score #v bt_pt matches ..32768 run return run function {NS}:cqc with storage {ST} cb',
   'scoreboard players set #ax_ bt_pt 0', 'execute if score #dy bt_pt > #dx bt_pt run scoreboard players set #ax_ bt_pt 1',
   'execute if score #ax_ bt_pt matches 0 if score #dz bt_pt > #dx bt_pt run scoreboard players set #ax_ bt_pt 2',
   'execute if score #ax_ bt_pt matches 1 if score #dz bt_pt > #dy bt_pt run scoreboard players set #ax_ bt_pt 2'] +
  [f'execute if score #ax_ bt_pt matches {i} run function {NS}:cqs{k}' for i, k in enumerate('xyz')])
for k in 'xyz':
    w(f'cqs{k}.mcfunction', [f'scoreboard players operation #m bt_pt = #d{k} bt_pt', 'scoreboard players operation #m bt_pt /= #2 bt_pt', f'scoreboard players operation #m bt_pt += #c{k}1 bt_pt',
                             'scoreboard players remove #m bt_pt 1',
                             f'data modify storage {ST} cq append from storage {ST} cb', f'execute store result storage {ST} cq[-1].{k}2 int 1 run scoreboard players get #m bt_pt',
                             'scoreboard players add #m bt_pt 1',
                             f'data modify storage {ST} cq append from storage {ST} cb', f'execute store result storage {ST} cq[-1].{k}1 int 1 run scoreboard players get #m bt_pt'])
w('cqc.mcfunction', ['$clone from $(src) $(x1) $(y1) $(z1) $(x2) $(y2) $(z2) to $(dst) $(x1) $(y1) $(z1) strict'])
# ---------------------------------------------------------------- 묶음(채팅 예비)
for ci, c in enumerate(CATL):
    items = CAT_OF[c]
    line = [{'text': f'\n━━ {c} ({len(items)}) ━━\n', 'color': 'gold', 'bold': True}]
    for m in items:
        line += [btn(m['label'], 1000 + MAN.index(m), 'white', tip_of(m)), SP]
    line += [{'text': '\n'}, btn('◀ 묶음 목록', 1, 'gray', '')]
    w(f'cat/{100 + ci}.mcfunction', ['tellraw @s ' + J(line)])
CTRL = [{'text': '\n'}, btn('앞 1', 11, 'aqua', '건물을 앞(건물 쪽)으로 1칸'), btn('뒤 1', 12, 'aqua', '내 쪽으로 1칸'), btn('왼 1', 13, 'aqua', '왼쪽 1칸'), btn('오 1', 14, 'aqua', '오른쪽 1칸'), SP,
        btn('앞 5', 15, 'dark_aqua', '앞 5칸'), btn('뒤 5', 16, 'dark_aqua', '뒤 5칸'), btn('위 1', 19, 'green', '1칸 위로'), btn('아래 1', 20, 'green', '1칸 아래로'), {'text': '\n'},
        btn('↻ 돌리기', 21, 'yellow', '가운데를 축으로 시계 방향 90°'), btn('⇋ 뒤집기', 27, 'yellow', '좌우 거울 모양'), btn('바닥 맞추기', 33, 'yellow', '바닥을 흙 옮김이 가장 적은 높이에(땅 높이 가운데값)'), SP,
        btn('설치', 40, 'red', '설치 확인을 묻습니다'), SP, btn('취소', 25, 'gray', '표시 지우기'), SP, btn('설치 창', 6, 'green', '모든 버튼이 있는 창(Q)')]
# ---------------------------------------------------------------- 건물마다
FACE = [(0, 'y_rotation=135..180'), (0, 'y_rotation=-180..-135'), (1, 'y_rotation=-135..-45'), (2, 'y_rotation=-45..45'), (3, 'y_rotation=45..135')]
def dust(c, s): return f'minecraft:dust{{color:[{c}],scale:{s}}}'
WHITE, GREEN, BLUE, FAINT = dust('1.0,1.0,1.0', 1.3), dust('0.1,1.0,0.2', 2.0), dust('0.3,0.8,1.0', 1.2), dust('0.75,0.85,0.95', 0.8)
DOOR = dust('0.35,1.0,0.35', 2.4)
def edge_pts(a, b, step):
    n_ = max(1, int(math.ceil(abs(b - a) / step)))
    return [a + (b - a) * i / n_ for i in range(n_ + 1)]
def ring(x1, x2, z1, z2, step):
    pts = []
    for x in edge_pts(x1, x2, step): pts += [(x, z1), (x, z2)]
    for z in edge_pts(z1, z2, step)[1:-1]: pts += [(x1, z), (x2, z)]
    return pts
def DF(lines, v):
    """12-12 가볍게: 줄을 매크로 줄로 바꿔 세계를 열 때 해석하지 않게 한다(부를 때 해석). 매크로 줄에는 변수가 있어야 해서 늘 참인 검사에 변수 $(v)를 넣는다."""
    g = f'unless data storage {ST} _{{a:$({v})}}'
    out = []
    for l in lines:
        if l.startswith('$'): out.append(l); continue
        assert '$(' not in l, l
        out.append(f'$execute {g} ' + l[8:] if l.startswith('execute ') else f'$execute {g} run ' + l)
    return out
EXT = SLOPE + 1                             # 보관·강제 로드 범위: 건물 상자 ±26
for mi, m in enumerate(MAN):
    n = m['n']; ax, ay, az = m['a']; rb = m['rb']; W, H, L = m['W'], m['H'], m['L']
    top, bot = m['top'], m['bot']
    cx, cz = m['center']
    lab = m['label'].replace('"', "'")
    ey1, ey2 = min(bot, -16), max(top + 4, 36)            # 보관·정리 높이 범위(기준 발 높이 기준). 09-3c: 비탈 끝 높은 땅도 보관되게 위로 36칸 이상
    NCL = {}
    # 고르기
    w(f'sel/{1000 + mi}.mcfunction', [f'kill @e[type=minecraft:marker,tag=bt_anchor,tag=!bt_busy]', f'kill {GH}'] +
      [f'execute if entity @s[{sel}] run return run function {NS}:s/{n}_r{r} {{v:0}}' for r, sel in FACE])
    fb = dbtn('★ ' + m['label'], 1000 + mi, tip_of(m), BW); rbt = dbtn('↺ ' + m['label'], 1000 + mi, '최근 고른 건물 · ' + tip_of(m), BW)
    for r in range(4):
        R = (r + rb) % 4
        fx, fz = rot(0, -2, r)
        dv = DIRW[rot(0, 1, R)]
        selv = {'n': n, 'r': r, 'R': R, 'gm': 'a', 'm': 0, 'i': 1000 + mi, 'label': lab, 'dir': f'정면 {dv}', 'mtxt': '그대로', 'yaw': 90 * R, 'sym': m['sym'], 'W': W, 'fb': fb, 'rbt': rbt, 'hg': m['hg'], 'gd': m['gd']}
        w(f's/{n}_r{r}.mcfunction', DF([f'execute at @s align xyz positioned ~{fx} ~ ~{fz} run summon minecraft:marker ~ ~ ~ {{Tags:["bt_anchor"]}}', f'data remove storage {ST} last',
                                     f'data modify storage {ST} sel set value {snbt(selv)}',
                                     f'function {NS}:recent with storage {ST} sel', f'function {NS}:gdef', f'function {NS}:gspawn', 'scoreboard players set #t bt_pt 10',
                                     f'function {NS}:wand/givem', 'title @s times 5 40 10', 'title @s title ' + J({'text': m['label'], 'color': 'gold'}),
                                     'title @s subtitle ' + J({'text': f"{W}×{L}, 높이 {H} · 지팡이 Q = 설치 창", 'color': 'gray'}),
                                     'tellraw @s ' + J([{'text': f"\n▶ {m['label']}", 'color': 'gold', 'bold': True},
                                                        {'text': f"  {W}×{L}×{H}  유령 = 건물 모양, 초록 화살표 = 정면, 하늘색 = 둘레 3칸 마당", 'color': 'gray'}] + CTRL)], 'v'))
    for gi, gm in enumerate(GMS):
        mm = gi == 1
        sx = -1 if mm else 1
        # 유령 소환(기준 칸 가운데 기준 국소 좌표; 돌림은 개체 방향(yaw)으로)
        s_ = m['gs']; e = 0.02 if s_ > 1 else 0.005
        if gi == 0:
            gl = []
            for (st, stm, lx, ly, lz, kd) in m['gcells']:
                gl.append(f'$function {NS}:g/s{s_}b{kd}$(gm) {{s:{st},t:{stm},x:{fmt(lx - 0.5 + e)},n:{fmt(-(lx + s_ - 1) - 0.5 + e)},y:{fmt(ly + e)},z:{fmt(lz - 0.5 + e)}}}')
            vr = max(0.6, min(4.0, max(W, L, H) / 64 * 1.5))
            gl.append(f'execute as @e[type=minecraft:block_display,tag=bt_gnew] run data merge entity @s {{view_range:{fmt(vr)}f}}')
            w(f'gh/{n}.mcfunction', gl or ['$say $(n)'])
        # 미리보기 점(12모서리·정면 화살표·둘레 5칸·비탈 끝), 국소 ^좌 ^위 ^앞
        x1, x2 = -ax - 0.5, W - ax - 0.5
        if mm: x1, x2 = -x2, -x1
        z1, z2 = -az - 0.5, L - az - 0.5
        per = 2 * (W + L) + 4 * H
        st_ = max(1.0, per / 420)
        pv = []
        for (px, pz) in ring(x1, x2, z1, z2, st_):
            pv.append((WHITE, px, bot, pz)); pv.append((WHITE, px, top, pz))
        for (px, pz) in [(x1, z1), (x1, z2), (x2, z1), (x2, z2)]:
            for y in edge_pts(bot, top, st_)[1:-1]: pv.append((WHITE, px, y, pz))
        for (px, pz) in ring(x1 - YARD, x2 + YARD, z1 - YARD, z2 + YARD, max(1.0, st_)): pv.append((BLUE, px, 0.15, pz))
        for (px, pz) in ring(x1 - EXT, x2 + EXT, z1 - EXT, z2 + EXT, max(2.0, st_ * 2)): pv.append((FAINT, px, 0.15, pz))
        for k in range(1, 5): pv.append((GREEN, 0, 0.4, k))
        for d_ in (0.5, 1.0): pv += [(GREEN, -d_, 0.4, 4 - d_), (GREEN, d_, 0.4, 4 - d_)]
        for (dlx, dly, dlz, ddx, ddz) in m['gdoors']:          # 입구: 문마다 바깥으로 연두 화살표 + 문 위 표시
            if mm: dlx, ddx = -dlx, -ddx
            for k in (1.0, 1.7, 2.4, 3.1): pv.append((DOOR, dlx + ddx * k, dly + 0.6, dlz + ddz * k))
            hx, hz = dlx + ddx * 3.1, dlz + ddz * 3.1
            for d_ in (0.5, 0.9): pv += [(DOOR, hx - ddx * d_ + ddz * d_, dly + 0.6, hz - ddz * d_ + ddx * d_), (DOOR, hx - ddx * d_ - ddz * d_, dly + 0.6, hz - ddz * d_ - ddx * d_)]
            pv.append((DOOR, dlx, dly + 2.6, dlz))
        w(f'pv/{n}_{gm}.mcfunction', [f'$particle {c} ^{fmt(px)} ^{fmt(y)} ^{fmt(pz)} 0 0 0 0 $(c) force' for c, px, y, pz in pv])
        # 땅 높이 표본
        hl = []
        for (hx, hz) in m['hs']:
            hl += [f'function {NS}:h0', f'execute positioned ^{fmt(sx * hx)} ^ ^{fmt(hz)} positioned over motion_blocking_no_leaves run tp {PROBE} ~ ~ ~', f'function {NS}:h1']
        w(f'hs/{n}_{gm}.mcfunction', DF(hl or ['return 0'], 'v'))
        # 11-4 안 A: 방향 8곳 비탈 폭(설치 순간, 둘레 정리 첫 단계 전). #W{s} = 표본 땅 높이 차 최대 × 1.6, WMIN–WMAX
        wl8 = []
        for s8, pts_s in enumerate(m['ws8']):
            wl8.append(f'scoreboard players set #W{s8} bt_pt 0')
            for (hx, hz) in pts_s:
                wl8 += [f'function {NS}:h0', f'execute positioned ^{fmt(sx * hx)} ^ ^{fmt(hz)} positioned over motion_blocking_no_leaves run tp {PROBE} ~ ~ ~',
                        f'function {NS}:ws1', f'scoreboard players operation #W{s8} bt_pt > #d bt_pt']
            wl8 += [f'scoreboard players operation #W{s8} bt_pt *= #8 bt_pt', f'scoreboard players operation #W{s8} bt_pt /= #5 bt_pt',
                    f'execute if score #W{s8} bt_pt matches ..{WMIN - 1} run scoreboard players set #W{s8} bt_pt {WMIN}',
                    f'execute if score #W{s8} bt_pt matches {WMAX + 1}.. run scoreboard players set #W{s8} bt_pt {WMAX}']
        w(f'wsm/{n}_{gm}.mcfunction', DF(wl8 or ['return 0'], 'v'))
        # 둘레 재질 표본 4곳(정면·뒤·왼·오, 상자 밖 3칸)
        mx_ = (W - 1) / 2 - ax
        msp = [(0, 3), (sx * mx_, -(L - 1) - 3), (sx * (-ax - 3), -(L - 1) / 2), (sx * (W - ax + 2), -(L - 1) / 2)]
        w(f'mt/{n}_{gm}.mcfunction', [f'execute if score #mf bt_pt matches 0 positioned ^{fmt(px)} ^ ^{fmt(pz)} positioned over motion_blocking_no_leaves run function {NS}:matp' for px, pz in msp])
        # 둘레 정리(11/25 다시 만듦). 1 비우기만 = 마당·발자국 위 자연 블록 걷기(지붕+5칸까지), 2 마당만 = + 마당(1–5칸) 낮은 칸을 그 칸 맨 위 블록으로 바닥 높이까지 높임,
        # 3 마당+비탈 = + 6–25칸 칸마다 원래 땅 높이를 읽어 바닥 높이와 부드럽게 섞음(높이 차에 따라 비탈 폭). 새 흙·잔디를 깔지 않음. 국소 좌표 ^좌 ^위 ^앞
        # 12-12 가볍게: 정리 줄은 두 뒤집기가 한 파일을 같이 쓴다(cl/<n>_<단계>). 줄마다 짧은 매크로 호출 cr$(m)/cf$(m), 그대로=a·b, 뒤집음=p·q
        if gi == 1:
            NCL[gm] = NCL[GMS[0]]; continue
        clines = []
        for (kind, k, s8, fq), rl in sorted(m['CL'].items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2], kv[0][3])):
            for (x1_, z1_, x2_, z2_) in rl:
                a1, a2 = x1_ - ax, x2_ - ax
                c1, c2 = z1_ - az, z2_ - az
                wdt, dep = a2 - a1 + 1, c2 - c1 + 1
                if kind in ('clr', 'clr1'):
                    clines.append((f'$function {NS}:cf$(m) {{a:{a1},b:{a2},p:{-a2},q:{-a1},c:{c1},e:{c2},y:{ey2},g:"{"1.." if kind == "clr" else "1"}"}}', wdt * dep * (ey2 + 1) // 60))
                else:
                    guard = '2..' if k <= YARD else '3'
                    rows = max(1, 1000 // wdt)
                    for r0 in range(0, dep, rows):
                        hh = min(rows, dep - r0)
                        clines.append((f'$function {NS}:cr$(m) {{a:{a1},p:{-a2},c:{c1 + r0},w:{wdt},h:{hh},d:{k},s:{s8},t:{(s8 + 1) % 8},f:{fq},e:{8 - fq},g:"{guard}"}}', wdt * hh * 32))
        clsteps = []; cur2 = []; bud = 0
        for line, vol in clines:
            cur2.append(line); bud += vol
            if bud > 36000 or len(cur2) >= 200: clsteps.append(cur2); cur2 = []; bud = 0
        if cur2: clsteps.append(cur2)
        NCL[gm] = len(clsteps)
        for ci_, cl in enumerate(clsteps):
            w(f'cl/{n}_{ci_}.mcfunction', cl)   # m만 받음(재질 T는 부르는 쪽이 sel.T에서 옮김 → 해석 결과가 파일당 2벌까지만)
    for r in range(4):
        R = (r + rb) % 4
        # 보관 범위: 두 뒤집기 상자의 합 ±12 (되돌리기·지키기 공통)
        bxs = [tbox(-ax, -az, W - 1 - ax, L - 1 - az, R, mm) for mm in (0, 1)]
        ux1, uz1 = min(b[0] for b in bxs) - EXT, min(b[1] for b in bxs) - EXT
        ux2, uz2 = max(b[2] for b in bxs) + EXT, max(b[3] for b in bxs) + EXT
        fl = []
        for qx in range(ux1, ux2 + 1, 240):
            for qz in range(uz1, uz2 + 1, 240):
                fl.append((qx, qz, min(qx + 239, ux2), min(qz + 239, uz2)))
        boxes = []
        for qx in range(ux1, ux2 + 1, 48):
            for qz in range(uz1, uz2 + 1, 48):
                for qy in range(ey1, ey2 + 1, 96):
                    boxes.append((qx, qy, qz, min(48, ux2 - qx + 1), min(96, ey2 - qy + 1), min(48, uz2 - qz + 1)))
        UD = NS + ':undo$(slot)'
        def clo(src, dst, A, bx):
            X_, Y_, Z_, wx, wy, wz = bx
            return f'$execute at {A} run clone from {src} ~{X_} ~{Y_} ~{Z_} ~{X_ + wx - 1} ~{Y_ + wy - 1} ~{Z_ + wz - 1} to {dst} ~{X_} ~{Y_} ~{Z_} strict'
        svsteps = [boxes[i:i + 4] for i in range(0, len(boxes), 4)]
        for si, bs in enumerate(svsteps):
            w(f'svm/{n}_r{r}_{si}.mcfunction', [clo('minecraft:overworld', UD, BUSYA, bx) for bx in bs])
        # 강제 로드한 청크(오버월드·보관 차원)가 모두 불러와졌는지: 아니면 0
        pxs = sorted(set(list(range(ux1, ux2 + 1, 16)) + [ux2])); pzs = sorted(set(list(range(uz1, uz2 + 1, 16)) + [uz2]))
        wl = []
        for qx in pxs:
            for qz in pzs:
                wl.append(f'execute at {BUSYA} unless loaded ~{qx} ~ ~{qz} run return 0')
        # 12-12: 보관 칸($(slot))마다 파일 전체가 다시 해석돼 쌓이지 않게, 보관 차원 검사는 wlu(고정 인자)로 빼고 차원만 wlud가 넘긴다
        w(f'wl/{n}_r{r}.mcfunction', DF([f'execute unless entity {BUSYA} run return 0'] + wl + ['return 1'], 'v'))
        w(f'wlu/{n}_r{r}.mcfunction', DF([f'execute positioned as {BUSYA} unless loaded ~{qx} ~ ~{qz} run return 0' for qx in pxs for qz in pzs] + ['return 1'], 'v'))   # 표지가 아직 안 보이면(불러오는 중) 기다림
        w(f'wlt/{n}_r{r}.mcfunction', DF([f'execute unless entity {BUSYA} run return 0'] + [f'execute at {BUSYA} in {NS}:utmp unless loaded ~{qx} ~ ~{qz} run return 0' for qx in pxs for qz in pzs] + ['return 1'], 'v'))
        w(f'finm/{n}_r{r}.mcfunction', [f'$execute at {BUSYA} in {UD} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl])
        for gi, gm in enumerate(GMS):
            mm = gi == 1
            b0 = tbox(-ax, -az, W - 1 - ax, L - 1 - az, R, mm)
            fpx, fpz = T(0, 4, R, mm)
            w(f'bx/{n}_r{r}_{gm}.mcfunction', [sc_('#bx1', b0[0]), sc_('#bz1', b0[1]), sc_('#bx2', b0[2]), sc_('#bz2', b0[3]), sc_('#by1', bot), sc_('#by2', top - 1),
                                                sc_('#ex1', ux1), sc_('#ez1', uz1), sc_('#ex2', ux2), sc_('#ez2', uz2), sc_('#ey1', ey1), sc_('#ey2', ey2), sc_('#bpx', fpx), sc_('#bpz', fpz)])
            # 돌리기(가운데 고정) / 뒤집기(가운데 고정)
            R2 = (R + 1) % 4
            d1 = T(cx, cz, R, mm); d2 = T(cx, cz, R2, mm)
            dv2 = DIRW[rot(0, 1, R2)]
            w(f'rot/{n}_r{r}_{gm}.mcfunction', [f'tp @s ~{int(round(d1[0] - d2[0]))} ~ ~{int(round(d1[1] - d2[1]))}', f'data modify storage {ST} sel.r set value {(r + 1) % 4}',
                                                 f'data modify storage {ST} sel.R set value {R2}', f'data modify storage {ST} sel.yaw set value {90 * R2}',
                                                 f'data modify storage {ST} sel.dir set value "정면 {dv2}"'])
            d3 = T(cx, cz, R, not mm)
            w(f'mir/{n}_r{r}_{gm}.mcfunction', [f'tp @s ~{int(round(d1[0] - d3[0]))} ~ ~{int(round(d1[1] - d3[1]))}', f'data modify storage {ST} sel.gm set value "{GMS[1 - gi]}"',
                                                 f'data modify storage {ST} sel.m set value {1 - gi}', f'data modify storage {ST} sel.mtxt set value "{"좌우 뒤집음" if gi == 0 else "그대로"}"'])
            # 설치 조각
            steps = []; cur = []; budget = 0
            for t in m['tiles']:
                ox, oy, oz = t['o']
                dx, dz = T(ox - ax, oz - az, R, mm)
                cur.append(f'execute at {BUSYA} run place template {NS}:{t["t"]} ~{dx} ~{oy - ay} ~{dz} {RNAME[R]} {"front_back" if mm else "none"}'); budget += t['cells']
                if budget > 400000: steps.append(cur); cur = []; budget = 0
            if cur: steps.append(cur)
            cur = []; budget = 0
            for t in m['gtiles']:                       # 지면 조각: [지면: 넣기]일 때만
                ox, oy, oz = t['o']
                dx, dz = T(ox - ax, oz - az, R, mm)
                cur.append(f'execute if score #gnd bt_pt matches 1 at {BUSYA} run place template {NS}:{t["t"]} ~{dx} ~{oy - ay} ~{dz} {RNAME[R]} {"front_back" if mm else "none"}'); budget += t['cells']
                if budget > 400000: steps.append(cur); cur = []; budget = 0
            if cur: steps.append(cur)
            allsteps = [('sv', si) for si in range(len(svsteps))] + [('cl', si) for si in range(NCL[gm])] + [('st', si) for si in range(len(steps))]
            NT = len(allsteps)
            ins = [f'tag {ANCH} add bt_busy', f'kill {GH}', f'function {NS}:grup', f'execute store result score #gnd bt_pt run data get storage {ST} sel.gd',
                   f'execute at {ANCH if False else BUSYA} unless entity {PROBE} run summon minecraft:marker ~ ~ ~ {{Tags:["bt_probe"]}}', 'scoreboard players set #mf bt_pt 0', 'scoreboard players set #snow bt_pt 0',
                   f'data modify storage {ST} sel.T set value "grass_block"', f'data modify storage {ST} sel.F set value "dirt"',
                   f'execute at {BUSYA} positioned ~0.5 ~ ~0.5 rotated {90 * R} 0 run function {NS}:mt/{n}_{gm}',
                   f'execute as {BUSYA} run function {NS}:bxm with storage {ST} sel'] + \
                  [f'execute at {BUSYA} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] + \
                  [f'$execute at {BUSYA} in {UD} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] + \
                  ['tellraw @a ' + J({'text': f"설치 시작: {m['label']} (단계 {NT}개, 잠시 멈출 수 있음)", 'color': 'gold'}),
                   f'schedule function {NS}:qw/{n}_r{r}_{gm} 20t replace']
            w(f'qw/{n}_r{r}_{gm}.mcfunction', [f'execute store result score #ok bt_pt run function {NS}:wl/{n}_r{r} {{v:0}}',
            f'data modify storage {ST} sel.wf set value "{n}_r{r}"',
            f'execute if score #ok bt_pt matches 1 store result score #ok bt_pt run function {NS}:wlud with storage {ST} sel',
                                               'execute if score #ok bt_pt matches 0 run title @a actionbar ' + J({'text': '설치 준비: 그 자리 땅을 불러오는 중…', 'color': 'gray'}),
                                               f'execute if score #ok bt_pt matches 0 run return run schedule function {NS}:qw/{n}_r{r}_{gm} 10t replace',
                                               f'data modify storage {ST} qs set value {{f:"{n}_r{r}_{gm}",k:0}}', f'schedule function {NS}:qrun 1t replace'])
            w(f'ins/{n}_r{r}_{gm}.mcfunction', ins)
            KD = int(max(W, L, H) + EXT + 8)            # 설치 때 떨어진 꽃 등 새 아이템 지우기 범위
            for k_, (kind, si) in enumerate(allsteps):
                nxt = [f'data modify storage {ST} qs set value {{f:"{n}_r{r}_{gm}",k:{k_ + 1}}}', f'schedule function {NS}:qrun 3t replace'] if k_ + 1 < NT else [f'schedule function {NS}:fin/{n}_r{r}_{gm} 5t replace']
                pct = int(round(100 * (k_ + 1) / NT))
                if kind == 'sv':
                    body = [f'function {NS}:svm/{n}_r{r}_{si} with storage {ST} sel', 'title @a actionbar ' + J({'text': f"설치 중 {pct}% (설치 전 자리 보관)", 'color': 'gray'})]
                elif kind == 'cl':
                    body = [f'execute store result score #G bt_pt run data get entity {BUSYA} Pos[1]',
                            # 09-3c: 깎기·높이기는 보관 높이 범위(#Ylo..#Yhi) 안에서만(밖을 바꾸면 되돌리기로 못 돌림)
                            'scoreboard players operation #Ylo bt_pt = #G bt_pt', f'scoreboard players remove #Ylo bt_pt {-ey1}',
                            'scoreboard players operation #Yhi bt_pt = #G bt_pt', f'scoreboard players add #Yhi bt_pt {ey2}',
                            'scoreboard players remove #G bt_pt 1'] + \
                           ([f'execute store result score #ay bt_pt run data get entity {BUSYA} Pos[1]',          # 11-4: 첫 정리 단계 전에 방향 8곳 비탈 폭
                             f'execute at {BUSYA} positioned ~0.5 ~ ~0.5 rotated {90 * R} 0 run function {NS}:wsm/{n}_{gm} {{v:0}}'] if si == 0 else []) + \
                           [f'execute at {BUSYA} positioned ~0.5 ~ ~0.5 rotated {90 * R} 0 run function {NS}:cl/{n}_{si} {{m:{gi}}}', f'data modify storage {ST} mat set from storage {ST} sel.T', f'execute as {BUSYA} run function {NS}:prot',
                            'title @a actionbar ' + J({'text': f"설치 중 {pct}% (둘레 정리)", 'color': 'gold'})]
                else:
                    body = steps[si] + [f'execute at {BUSYA} run kill @e[type=minecraft:item,distance=..{KD},nbt={{Age:0s}}]', 'title @a actionbar ' + J({'text': f"설치 중 {pct}%", 'color': 'gold'})]
                w(f'q/{n}_r{r}_{gm}_{k_}.mcfunction', DF(body + nxt, 'v'))
            # 끝: 기록, 강제 로드 풀기, 같은 건물 선택 유지(표지는 다시 보통 표시로)
            w(f'fin/{n}_r{r}_{gm}.mcfunction', [f'execute as {BUSYA} run function {NS}:rec'] + [f'execute at {BUSYA} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
              [f'function {NS}:finm/{n}_r{r} with storage {ST} sel', f'tag @e[type=minecraft:marker,tag=bt_busy] remove bt_busy', f'function {NS}:after',
               f'data remove storage {ST} sel.slot', f'data remove storage {ST} sel.u', f'function {NS}:grdown', 'scoreboard players set #ovp bt_pt 0', 'scoreboard players set #t bt_pt 10'])
        UNDA = '@e[type=minecraft:marker,tag=bt_undo,limit=1]'
        usteps = [boxes[i:i + 4] for i in range(0, len(boxes), 4)]
        w(f'und/{n}_r{r}.mcfunction', [f'execute at {UNDA} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'$execute at {UNDA} in {UD} run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'execute at {UNDA} in {NS}:utmp run forceload add ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'function {NS}:grup', 'tellraw @a ' + J([{'text': '되돌리기 시작: ', 'color': 'light_purple'}, {'nbt': 'ucur.label', 'storage': ST, 'color': 'yellow'}]),
           f'schedule function {NS}:uw/{n}_r{r} 20t replace'])
        w(f'uw/{n}_r{r}.mcfunction', [f'execute store result score #ok bt_pt run function {NS}:wl/{n}_r{r} {{v:0}}',
            f'data modify storage {ST} ucur.wf set value "{n}_r{r}"',
            f'execute if score #ok bt_pt matches 1 store result score #ok bt_pt run function {NS}:wlud with storage {ST} ucur',
                                      'execute if score #ok bt_pt matches 0 run title @a actionbar ' + J({'text': '되돌리기 준비: 그 자리 땅을 불러오는 중…', 'color': 'gray'}),
                                      f'execute if score #ok bt_pt matches 0 run return run schedule function {NS}:uw/{n}_r{r} 10t replace',
                                      f'execute store result score #ok bt_pt run function {NS}:wlt/{n}_r{r} {{v:0}}',
                                      f'execute if score #ok bt_pt matches 0 run return run schedule function {NS}:uw/{n}_r{r} 10t replace',
                                      f'function {NS}:uprep', f'schedule function {NS}:uq/{n}_r{r}_0 1t replace'])
        for k_, bs in enumerate(usteps):
            nxt = f'schedule function {NS}:uq/{n}_r{r}_{k_ + 1} 3t replace' if k_ + 1 < len(usteps) else f'schedule function {NS}:ufin/{n}_r{r} 5t replace'
            w(f'uq/{n}_r{r}_{k_}.mcfunction', [f'function {NS}:uqm/{n}_r{r}_{k_} with storage {ST} ucur', 'title @a actionbar ' + J({'text': f"되돌리는 중 {int(round(100 * (k_ + 1) / len(usteps)))}%", 'color': 'light_purple'}), nxt])
            w(f'uqm/{n}_r{r}_{k_}.mcfunction', [clo(UD, 'minecraft:overworld', UNDA, bx) for bx in bs])
        w(f'ufin/{n}_r{r}.mcfunction', [f'function {NS}:ukback', f'execute if data storage {ST} ufix[0] run return run function {NS}:ufixstart', f'function {NS}:ufz/{n}_r{r}'])
        w(f'ufz/{n}_r{r}.mcfunction', [f'execute at {UNDA} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'execute at {UNDA} in {NS}:utmp run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl] +
          [f'function {NS}:ufinm/{n}_r{r} with storage {ST} ucur', 'kill @e[type=minecraft:marker,tag=bt_undo]', f'function {NS}:grdown', f'function {NS}:ufindel with storage {ST} ucur',
           'scoreboard players set #ovp bt_pt 0',
           'tellraw @a ' + J([{'text': '되돌리기 끝: ', 'color': 'light_purple', 'bold': True}, {'nbt': 'ucur.label', 'storage': ST, 'color': 'yellow'},
                              {'text': ' — 설치 전 모습(둘레 포함)으로 돌아갔습니다.', 'color': 'gray'}])])
        w(f'ufinm/{n}_r{r}.mcfunction', [f'$execute at {UNDA} in {UD} run forceload remove ~{a} ~{b} ~{c} ~{d}' for a, b, c, d in fl])
# 설치·되돌리기 동안만 한 명령 블록 한도(max_block_modifications)를 올림, 끝나면 원래 값으로
# + 보관 차원에 둔 잔디가 빛이 없어 흙으로 시들지 않게 무작위 틱도 잠시 멈춤(random_tick_speed 0)
w('grup.mcfunction', [f'execute unless data storage {ST} gr.v store result storage {ST} gr.v int 1 run gamerule max_block_modifications',
                      f'execute unless data storage {ST} gr.t store result storage {ST} gr.t int 1 run gamerule random_tick_speed',
                      f'execute unless data storage {ST} gr.q store result storage {ST} gr.q int 1 run gamerule max_command_sequence_length',
                      'gamerule max_block_modifications 20000000', 'gamerule random_tick_speed 0', 'gamerule max_command_sequence_length 10000000'])
w('grdown.mcfunction', [f'execute if data storage {ST} gr.v if data storage {ST} gr.t if data storage {ST} gr.q run function {NS}:grdownm with storage {ST} gr', f'data remove storage {ST} gr'])
w('grdownm.mcfunction', ['$gamerule max_block_modifications $(v)', '$gamerule random_tick_speed $(t)', '$gamerule max_command_sequence_length $(q)'])

# ---------------------------------------------------------------- 순서 상관없는 되돌리기(11/25 사용자)
# 되돌릴 기록 i 뒤에 놓은 기록 j들: ① j 상자 ∩ i 보관 범위 → 임시 차원(utmp)에 옮겨 두고 i 범위를 되돌린 뒤 다시 가져옴(j 건물 그대로)
#                                  ② j 보관 범위 ∩ i 보관 범위 → i 보관본(설치 전)을 j 보관본에 덮어씀(나중에 j를 되돌려도 i 건물이 되살아나지 않게)
B6 = ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')
w('isu.mcfunction', ['execute unless score #ux1 bt_pt <= #ox2 bt_pt run return 0', 'execute unless score #ox1 bt_pt <= #ux2 bt_pt run return 0',
                     'execute unless score #uz1 bt_pt <= #oz2 bt_pt run return 0', 'execute unless score #oz1 bt_pt <= #uz2 bt_pt run return 0',
                     'execute unless score #uy1 bt_pt <= #oy2 bt_pt run return 0', 'execute unless score #oy1 bt_pt <= #uy2 bt_pt run return 0'] +
  [f'scoreboard players operation #o{k}1 bt_pt > #u{k}1 bt_pt' for k in 'xyz'] + [f'scoreboard players operation #o{k}2 bt_pt < #u{k}2 bt_pt' for k in 'xyz'] +
  [f'data modify storage {ST} cb set value {{}}'] + [f'execute store result storage {ST} cb.{k} int 1 run scoreboard players get #o{k} bt_pt' for k in B6] + ['return 1'])
w('uprep.mcfunction', [f'execute store result score #u{k} bt_pt run data get storage {ST} ucur.ex.{k}' for k in B6] +
  [f'data modify storage {ST} ukeep set value []', f'data modify storage {ST} ukeepb set value []', f'data modify storage {ST} ufix set value []',
   f'function {NS}:uprepm with storage {ST} ucur', f'data remove storage {ST} it', f'data modify storage {ST} it set from storage {ST} log',
   f'execute store result score #j bt_pt run data get storage {ST} ucur.idx', f'function {NS}:uprsk',
   f'data modify storage {ST} cq set from storage {ST} ukeep', f'function {NS}:cql'])
w('uprepm.mcfunction', ['$data modify storage ' + ST + ' usrc set value "' + NS + ':undo$(slot)"'])
w('uprsk.mcfunction', [f'execute if score #j bt_pt matches ..-1 run return run function {NS}:uprl', f'data remove storage {ST} it[0]', 'scoreboard players remove #j bt_pt 1', f'function {NS}:uprsk'])
w('uprl.mcfunction', [f'execute unless data storage {ST} it[0] run return 0', f'execute if data storage {ST} it[0].box run function {NS}:uprb',
                      # 판 가드: 목록 원소 뒤 {..} 거르기는 26.2에서 잘못된 경로(it[0]{v:2}) → 점수로 비교
                      'scoreboard players set #iv bt_pt 0', f'execute store result score #iv bt_pt run data get storage {ST} it[0].v',
                      f'execute if score #iv bt_pt matches {BT_VER} if data storage {ST} it[0].ex if data storage {ST} it[0].slot run function {NS}:uprx', f'data remove storage {ST} it[0]', f'function {NS}:uprl'])
w('uprb.mcfunction', [f'execute store result score #o{k} bt_pt run data get storage {ST} it[0].box.{k}' for k in B6] +
  [f'execute unless function {NS}:isu run return 0',
   f'data modify storage {ST} cb.src set value "minecraft:overworld"', f'data modify storage {ST} cb.dst set value "{NS}:utmp"', f'data modify storage {ST} ukeep append from storage {ST} cb',
   f'data modify storage {ST} cb.src set value "{NS}:utmp"', f'data modify storage {ST} cb.dst set value "minecraft:overworld"', f'data modify storage {ST} ukeepb append from storage {ST} cb'])
w('uprx.mcfunction', [f'execute store result score #o{k} bt_pt run data get storage {ST} it[0].ex.{k}' for k in B6] +
  [f'execute unless function {NS}:isu run return 0', f'data modify storage {ST} cb.src set from storage {ST} usrc',
   f'function {NS}:uprxd with storage {ST} it[0]', f'data modify storage {ST} ufix append from storage {ST} cb'])
w('uprxd.mcfunction', ['$data modify storage ' + ST + ' cb.dst set value "' + NS + ':undo$(slot)"'])
w('ukback.mcfunction', [f'data modify storage {ST} cq set from storage {ST} ukeepb', f'function {NS}:cql'])
# ② 고칠 보관본 자리를 강제 로드(240칸 단위로 나눠) → 다 불러와지면 복사 → 로드 풀고 마무리
w('ufixstart.mcfunction', [f'data modify storage {ST} fq set from storage {ST} ufix', f'data modify storage {ST} flist set value []', f'function {NS}:fql',
                           f'data modify storage {ST} fl2 set from storage {ST} flist', f'function {NS}:fladd', f'schedule function {NS}:ufw 10t replace'])
w('fql.mcfunction', [f'execute unless data storage {ST} fq[0] run return 0', f'data modify storage {ST} fb set from storage {ST} fq[0]', f'data remove storage {ST} fq[0]',
                     f'function {NS}:fqb', f'function {NS}:fql'])
w('fqb.mcfunction', [f'execute store result score #c{k} bt_pt run data get storage {ST} fb.{k}' for k in ('x1', 'z1', 'x2', 'z2')] +
  ['scoreboard players operation #dx bt_pt = #cx2 bt_pt', 'scoreboard players operation #dx bt_pt -= #cx1 bt_pt',
   'scoreboard players operation #dz bt_pt = #cz2 bt_pt', 'scoreboard players operation #dz bt_pt -= #cz1 bt_pt',
   f'execute if score #dx bt_pt matches 240.. run return run function {NS}:fqsx', f'execute if score #dz bt_pt matches 240.. run return run function {NS}:fqsz',
   f'data modify storage {ST} flist append from storage {ST} fb'])
for k in 'xz':
    w(f'fqs{k}.mcfunction', [f'scoreboard players operation #m bt_pt = #d{k} bt_pt', 'scoreboard players operation #m bt_pt /= #2 bt_pt', f'scoreboard players operation #m bt_pt += #c{k}1 bt_pt',
                             f'data modify storage {ST} fq append from storage {ST} fb', f'execute store result storage {ST} fq[-1].{k}2 int 1 run scoreboard players get #m bt_pt',
                             'scoreboard players add #m bt_pt 1',
                             f'data modify storage {ST} fq append from storage {ST} fb', f'execute store result storage {ST} fq[-1].{k}1 int 1 run scoreboard players get #m bt_pt'])
w('fladd.mcfunction', [f'execute unless data storage {ST} fl2[0] run return 0', f'function {NS}:fladdm with storage {ST} fl2[0]', f'data remove storage {ST} fl2[0]', f'function {NS}:fladd'])
w('fladdm.mcfunction', ['$execute in $(dst) run forceload add $(x1) $(z1) $(x2) $(z2)'])
w('flrem.mcfunction', [f'execute unless data storage {ST} fl2[0] run return 0', f'function {NS}:flremm with storage {ST} fl2[0]', f'data remove storage {ST} fl2[0]', f'function {NS}:flrem'])
w('flremm.mcfunction', ['$execute in $(dst) run forceload remove $(x1) $(z1) $(x2) $(z2)'])
w('ufw.mcfunction', ['scoreboard players set #nl bt_pt 0', f'data modify storage {ST} fl2 set from storage {ST} flist', f'function {NS}:ckl',
                     'execute if score #nl bt_pt matches 1 run title @a actionbar ' + J({'text': '되돌리기 마무리: 뒤에 놓은 건물 보관본 불러오는 중…', 'color': 'gray'}),
                     f'execute if score #nl bt_pt matches 1 run return run schedule function {NS}:ufw 10t replace',
                     f'data modify storage {ST} cq set from storage {ST} ufix', f'function {NS}:cql',
                     f'data modify storage {ST} fl2 set from storage {ST} flist', f'function {NS}:flrem', f'function {NS}:ufzm with storage {ST} ucur'])
w('ufzm.mcfunction', ['$function ' + NS + ':ufz/$(n)_r$(r)'])
# 청크 불러옴 검사: 상자마다 16칸 간격 + 끝점
w('ckl.mcfunction', [f'execute unless data storage {ST} fl2[0] run return 0', f'data modify storage {ST} ck set from storage {ST} fl2[0]',
                     f'execute store result score #cx bt_pt run data get storage {ST} ck.x1', f'execute store result score #ex bt_pt run data get storage {ST} ck.x2', f'function {NS}:ckx',
                     f'data remove storage {ST} fl2[0]', f'function {NS}:ckl'])
w('ckx.mcfunction', ['execute if score #cx bt_pt > #ex bt_pt run scoreboard players operation #cx bt_pt = #ex bt_pt',
                     f'execute store result storage {ST} ck.x int 1 run scoreboard players get #cx bt_pt',
                     f'execute store result score #cz bt_pt run data get storage {ST} ck.z1', f'execute store result score #ez bt_pt run data get storage {ST} ck.z2', f'function {NS}:ckz',
                     f'execute if score #cx bt_pt = #ex bt_pt run return 0', 'scoreboard players add #cx bt_pt 16', f'function {NS}:ckx'])
w('ckz.mcfunction', ['execute if score #cz bt_pt > #ez bt_pt run scoreboard players operation #cz bt_pt = #ez bt_pt',
                     f'execute store result storage {ST} ck.z int 1 run scoreboard players get #cz bt_pt', f'function {NS}:ckm with storage {ST} ck',
                     f'execute if score #cz bt_pt = #ez bt_pt run return 0', 'scoreboard players add #cz bt_pt 16', f'function {NS}:ckz'])
w('ckm.mcfunction', ['$execute in $(dst) unless loaded $(x) 0 $(z) run scoreboard players set #nl bt_pt 1'])
w('ufindel.mcfunction', ['$data remove storage ' + ST + ' log[$(idx)]'])
# 보관용 차원 5개(빈 공간, 높이는 오버월드와 같음)
for k in list(range(NSLOT)) + ['tmp']:
    dd = OUT / 'data' / NS / 'dimension'; dd.mkdir(parents=True, exist_ok=True)
    json.dump({'type': 'minecraft:overworld', 'generator': {'type': 'minecraft:flat', 'settings': {'biome': 'minecraft:the_void', 'layers': [], 'lakes': False, 'features': False, 'structure_overrides': []}}},
              open(dd / (f'undo{k}.json' if k != 'tmp' else 'utmp.json'), 'w'))
json.dump([{k: v for k, v in m.items() if k not in ('gcells', 'CL', 'hs', 'gdoors', 'gtiles')} | {'ghost': len(m['gcells']), 'doors': len(m['gdoors'])} for m in MAN],
          open(OUT.parent / '목록.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=int)
json.dump([{'stem': m['stem'], 'g': m['g'], 'old': m['old'], 'new': m['label']} for m in MAN] + [{'stem': s, 'g': '', 'old': r_, 'new': '(메뉴에서 뺌)'} for s, r_ in DROP.items()],
          open(OUT.parent / '이름표.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
sz = sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())
log('건물', len(MAN), '구조물 조각', sum(len(m['tiles']) for m in MAN), '함수 파일', NF[0], '용량 MB', round(sz / 1e6, 1))
for wd in sys.argv[1:]:
    dst = Path(wd) / 'datapacks' / NS
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(OUT, dst); log('넣음', dst)
