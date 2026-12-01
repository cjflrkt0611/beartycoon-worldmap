r"""13-1(12/01): 통합35차 = 아래 32차 스크립트 + 바람마을 마야 묶음(Editing/13-1/schem) 구역. 설원 모그윈은 설계도 폴더의 새 판을 읽음.
12-0 건축물 확인용 세계 통합32차 = 11-2(31차) 스크립트 복사 + 구역(바닥 색·이름 표지판·입구·구역 시작 이동) + 레아루카리아(원본 세이브 리전 복사).
뺀 것(12-0 결정 11/27): 바람 수도원(범위 밖), 로비 시가지 5차(C3-A), 쌍둥이 신전(C7-B). 옛 바람 20은 남김(C2-B).
아래는 31차 설명.
`review/claude/07-3_건축시안월드/make_showcase2.py`(통합30차)를 복사해, 구조물을 생성기 대신 **WorldEdit 설계도 폴더 파일**에서 읽는다
(세계 = 설계도). 묶음·순서·제목은 통합30차 배치 기록을 따르고, 10-1 아즈텍·10-2 옛 왕국 묶음을 뒤에 붙인다.
설계도가 없는 lob5_town(5차 확정 시가지, 비교용)만 30차처럼 생성기로 만든다.
python -I -X utf8 11-2_확인세계.py <saves폴더> <세이브이름> <틀 level.dat> <세계 제목> [plan]
"""
import gzip, json, os, struct, sys
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
sys.path.insert(0, os.path.join(ROOT, 'CLI작업장', 'Source'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-1_경유구조물'))
sys.path.insert(0, os.path.join(ROOT, 'review', 'claude', '07-2_마을건축'))
import b31_io as nbt  # noqa: E402
from schemlib import name_of, props_of, DATA_VERSION, sign_text, sign_nbt, read_schem  # noqa: E402

SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
LAY30 = os.path.join(ROOT, 'review', 'claude', '07-3_건축시안월드', '확인맵_배치_통합30차.json')
EXTRA = [('바람마을 아즈텍(10-1)', os.path.join(ROOT, 'CLI작업장', 'Editing', '10-1', 'schem')),
         ('옛 왕국 흔적(10-2)', os.path.join(ROOT, 'CLI작업장', 'Editing', '10-2', 'schem')),
         ('바람마을 마야(13-1)', os.path.join(ROOT, 'CLI작업장', 'Editing', '13-1', 'schem'))]
OUTJ = os.path.join(ROOT, 'CLI작업장', 'Editing', '12-0')
XOFF = -1400   # 전시장을 서쪽으로 밀어 레아루카리아 리전(x 0–1023, z 512–1535)과 겹치지 않게
EXCL = {'wind_monastery_ground': '바람 수도원(범위 밖)', 'wind_monastery': '바람 수도원', 'lob5_town': '로비 시가지 5차(C3-A 폐기)',
        'az_twin_temple': '쌍둥이 신전(C7-B 대사원 대기)'}
RAYA_SRC = os.path.join(ROOT, 'output', '세이브보관', '마술학원_가져오기용')   # 12-0 O1-A(11/27): saves 밖 보관 폴더로 옮김
RAYA_REG = ['r.0.1.mca', 'r.1.1.mca', 'r.0.2.mca', 'r.1.2.mca']
RAYA_TP = (669, 98, 916, -1.6, 0.0)   # 07-0C 스크린샷 자리(세이브 좌표 그대로)
ZONES = [('로비', 'light_gray_concrete'), ('화산', 'red_terracotta'), ('바다', 'light_blue_terracotta'), ('스팀', 'orange_terracotta'),
         ('바람(옛 판·교체 예정)', 'cyan_terracotta'), ('바람(마야)', 'stone_bricks'), ('아즈텍', 'yellow_terracotta'), ('엘프', 'lime_terracotta'), ('사막', 'smooth_sandstone'),
         ('경유 구조물', 'brown_terracotta'), ('옛 왕국', 'purple_terracotta'), ('오브제', 'pink_terracotta'), ('큰 건축물', 'white_terracotta')]


def zone_of(g):
    for kw, z in (('마야', '바람(마야)'), ('큰 건축물', '큰 건축물'), ('스팀', '스팀'), ('아즈텍', '아즈텍'), ('옛 왕국', '옛 왕국'), ('바람마을', '바람(옛 판·교체 예정)'),
                  ('동상', '로비'), ('로비', '로비'), ('마굿간', '로비'), ('화산', '화산'), ('아칼라', '바다'), ('멜레멜레', '바다'), ('엘프', '엘프'),
                  ('사막', '사막'), ('도적', '사막'), ('경유', '경유 구조물'), ('오브제', '오브제')):
        if kw in g:
            return z
    raise SystemExit('구역 모름: ' + g)

SAVES, NAME, LEVEL_TMPL = sys.argv[1], sys.argv[2], sys.argv[3]
TITLE = sys.argv[4]
PLAN = len(sys.argv) > 5 and sys.argv[5] == 'plan'
W = os.path.join(SAVES, NAME)
if os.path.exists(W):
    raise SystemExit(f'이미 있음: {W} (덮어쓰지 않음)')
NS = 'bt_show'
GY = -60

I = lambda v: (3, struct.pack('>i', v))
B = lambda v: (1, struct.pack('>b', v))
D = lambda v: (6, struct.pack('>d', v))
L = lambda v: (4, struct.pack('>q', v))


class SB:
    def __init__(self, b):
        self.b = b

    def bounds(self):
        xs, ys, zs = zip(*self.b)
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def schem_name(path):
    _, r = nbt.parse(gzip.decompress(open(path, 'rb').read()))
    md = r.get('Metadata', (10, {}))[1]
    return md['Name'][1] if 'Name' in md else os.path.basename(path)[3:-6]


def gen_lob5_town():
    import lobby5, rules
    key, title, fn = next(d for d in lobby5.DESIGNS if d[0] == 'lob5_town')
    b = fn()
    rules.apply_rules(b, title, key)
    for k, v in list(b.b.items()):
        if '[' not in v and (v in ('basalt', 'polished_basalt', 'hay_block', 'bone_block') or v.endswith(('_log', '_wood', '_stem'))):
            b.b[k] = v + '[axis=y]'
    b.connect()
    return b.b


src_note = {}


def load(key, folder=SCH):
    p = os.path.join(folder, f'bt_{key}.schem')
    if os.path.exists(p):
        src_note[key] = p
        return SB(read_schem(p))
    if key == 'lob5_town':
        src_note[key] = '생성기 lobby5(설계도 없음, 30차와 같은 방식)'
        return SB(gen_lob5_town())
    raise SystemExit(f'설계도 없음: {p}')


# ---- 묶음: 통합30차 순서(큰 건축물은 원래 묶음을 모르니 '큰 건축물'로 바로) ----
lay = json.load(open(LAY30, encoding='utf-8'))['구조물']
GROUPS, big_keys = [], []
for s in lay:
    if s['묶음'] == '큰 건축물':
        big_keys.append((s['이름'], s['제목'])); continue
    if not GROUPS or GROUPS[-1][0] != s['묶음']:
        GROUPS.append((s['묶음'], []))
    GROUPS[-1][1].append((s['이름'], s['제목'], SCH))
for g, folder in EXTRA:
    ds = []
    for f in sorted(os.listdir(folder)):
        if f.startswith('bt_') and f.endswith('.schem'):
            ds.append((f[3:-6], schem_name(os.path.join(folder, f)), folder))
    GROUPS.append((g, ds))
dropped = []
for gi, (g, ds) in enumerate(GROUPS):
    dropped += [d[0] for d in ds if d[0] in EXCL]
    GROUPS[gi] = (g, [d for d in ds if d[0] not in EXCL])
dropped += [k for k, t in big_keys if k in EXCL]
big_keys = [(k, t) for k, t in big_keys if k not in EXCL]
# 12-7(11/28): 30차 배치 기록에 없는 새 건물을 같은 묶음 끝에 넣는다
ADD = [('aka_h5_beacon', 'aka_h4'), ('vol_v11_stack', 'vol_v10')]   # (새 건물, 같은 묶음에 든 기존 건물 머리)
for key, sib in ADD:
    for g, ds in GROUPS:
        if any(d[0].startswith(sib) for d in ds) and not any(d[0] == key for d in ds):
            ds.append((key, schem_name(os.path.join(SCH, f'bt_{key}.schem')), SCH))
zn = [z for z, _ in ZONES]
GROUPS = sorted([g for g in GROUPS if g[1]], key=lambda g: zn.index(zone_of(g[0])))
GROUPS.append(('__큰', [(k, t, SCH) for k, t in big_keys]))

LARGE = 70
items, large = [], []
z_line = row_w = 0
for gname, ds in GROUPS:
    built = []
    for key, title, folder in ds:
        b = load(key, folder)
        if key == 'wind_monastery':
            lift = -min(p[1] for p in b.b) - 1
            b.b = {(x, y + lift, z): s for (x, y, z), s in b.b.items()}
        b.b = {p: s for p, s in b.b.items() if GY + p[1] >= -64}
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        e = (key, title, b, (x0, y0, z0), (x1, y1, z1))
        big = gname == '__큰' or max(x1 - x0 + 1, z1 - z0 + 1) > LARGE
        (large if big else built).append(e)
    if not built:
        continue
    half = (len(built) + 1) // 2 if len(built) > 4 else len(built)
    for row in (built[:half], built[half:]):
        if not row:
            continue
        depth = max(z1 - z0 + 1 for *_, (x0, y0, z0), (x1, y1, z1) in row)
        x = 0
        for key, title, b, mn, mx in row:
            w = mx[0] - mn[0] + 1
            items.append(dict(group=gname, key=key, title=title, b=b, mn=mn, mx=mx, ox=x - mn[0], oz=z_line + depth - mx[2]))
            x += w + 10
        row_w = max(row_w, x)
        z_line += depth + 16
    z_line += 14
xl = row_w + 40
zc = 0
for key, title, b, mn, mx in large:
    Ld = mx[2] - mn[2] + 1
    items.append(dict(group='큰 건축물', key=key, title=title, b=b, mn=mn, mx=mx, ox=xl - mn[0], oz=zc + Ld - 1 - mx[2]))
    zc += Ld + 30
gorder = [g for g, _ in GROUPS if g != '__큰']
GROUPS = [(g, None) for g in gorder if any(it['group'] == g for it in items)] + [('큰 건축물', None)]
for it in items:
    it['ox'] += 16 + XOFF; it['oz'] += 16

minx = min(it['ox'] + it['mn'][0] for it in items) - 8
maxx = max(it['ox'] + it['mx'][0] for it in items) + 8
minz = min(it['oz'] + it['mn'][2] for it in items) - 8
maxz = max(it['oz'] + it['mx'][2] for it in items) + 8
minx -= 24   # 구역 입구 문·길(서쪽 12칸)이 강제 불러오기 범위에 들게
if PLAN:
    from collections import Counter
    print('구조물', len(items), '범위', (minx, minz, maxx, maxz), '뺀 것', dropped, Counter(zone_of(it['group']) for it in items))
    raise SystemExit

# ---------------- 세이브 폴더 ----------------
os.makedirs(os.path.join(W, 'data', 'minecraft'))
n, r = nbt.parse(gzip.decompress(open(LEVEL_TMPL, 'rb').read()))
d = r['Data'][1]
d['LevelName'] = (8, TITLE)
d['DataPacks'] = (10, {'Enabled': (9, (8, ['vanilla', f'file/{NS}'])), 'Disabled': (9, (8, []))})
d['GameType'] = I(1); d['allowCommands'] = B(1)
d['DayTime'] = L(6000)
d['BorderCenterX'] = D(0.0); d['BorderCenterZ'] = D(0.0); d['BorderSize'] = D(59999968.0)
d['difficulty_settings'] = (10, {'difficulty': (8, 'peaceful'), 'locked': B(0)})
d['spawn'] = (10, {'pos': (11, struct.pack('>3i', minx + 8, GY, minz + 20)), 'dimension': (8, 'minecraft:overworld'),
                   'yaw': (5, struct.pack('>f', 0.0)), 'pitch': (5, struct.pack('>f', 0.0))})
for k in ('LastPlayed', 'Time'):
    d[k] = L(0)
d.pop('Player', None)
open(os.path.join(W, 'level.dat'), 'wb').write(gzip.compress(nbt.serialize(n, r)))

flat = {'type': (8, 'minecraft:flat'), 'settings': (10, {
    'biome': (8, 'minecraft:plains'), 'features': B(0), 'lakes': B(0),
    'structure_overrides': (9, (8, [])),
    'layers': (9, (10, [{'block': (8, 'minecraft:bedrock'), 'height': I(1)},
                        {'block': (8, 'minecraft:stone'), 'height': I(1)},
                        {'block': (8, 'minecraft:dirt'), 'height': I(1)},
                        {'block': (8, 'minecraft:grass_block'), 'height': I(1)}]))})}
seed = (4, struct.pack('>q', 20261117))
wgs = {'data': (10, {
    'generate_structures': B(0), 'seed': seed,
    'dimensions': (10, {
        'minecraft:overworld': (10, {'type': (8, 'minecraft:overworld'), 'generator': (10, flat)}),
        'minecraft:the_nether': (10, {'type': (8, 'minecraft:the_nether'), 'generator': (10, {
            'type': (8, 'minecraft:noise'), 'settings': (8, 'minecraft:nether'), 'seed': seed,
            'biome_source': (10, {'type': (8, 'minecraft:multi_noise'), 'preset': (8, 'minecraft:nether')})})}),
        'minecraft:the_end': (10, {'type': (8, 'minecraft:the_end'), 'generator': (10, {
            'type': (8, 'minecraft:noise'), 'settings': (8, 'minecraft:end'), 'seed': seed,
            'biome_source': (10, {'type': (8, 'minecraft:the_end'), 'seed': seed})})}),
    })}), 'DataVersion': I(DATA_VERSION)}
open(os.path.join(W, 'data', 'minecraft', 'world_gen_settings.dat'), 'wb').write(gzip.compress(nbt.serialize('', wgs)))

import shutil
for sub in ('region', 'entities', 'poi'):
    os.makedirs(os.path.join(W, 'dimensions', 'minecraft', 'overworld', sub), exist_ok=True)
    for rf in RAYA_REG:
        sp = os.path.join(RAYA_SRC, 'dimensions', 'minecraft', 'overworld', sub, rf)
        if os.path.exists(sp):
            shutil.copy2(sp, os.path.join(W, 'dimensions', 'minecraft', 'overworld', sub, rf))
DP = os.path.join(W, 'datapacks', NS)
SD = os.path.join(DP, 'data', NS, 'structure')
FD = os.path.join(DP, 'data', NS, 'function')
os.makedirs(SD); os.makedirs(FD); os.makedirs(os.path.join(DP, 'data', 'minecraft', 'tags', 'function'))
json.dump({'pack': {'description': 'BearTycoon 건축물 확인용', 'min_format': [107, 1], 'max_format': [107, 1]}},
          open(os.path.join(DP, 'pack.mcmeta'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump({'values': [f'{NS}:load']}, open(os.path.join(DP, 'data', 'minecraft', 'tags', 'function', 'load.json'), 'w'))
json.dump({'values': [f'{NS}:tick']}, open(os.path.join(DP, 'data', 'minecraft', 'tags', 'function', 'tick.json'), 'w'))


def write_structure(path, b):
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    pal, blocks = {}, []
    for (x, y, z), s in sorted(b.b.items()):
        base = s.split('{')[0]
        i = pal.setdefault(base, len(pal))
        e = {'pos': (9, (3, [struct.pack('>i', x - x0), struct.pack('>i', y - y0), struct.pack('>i', z - z0)])),
             'state': I(i)}
        t = sign_text(s)
        if t:
            dd = sign_nbt(t)
            dd['id'] = (8, 'minecraft:' + ('hanging_sign' if 'hanging_sign' in s else 'sign'))
            e['nbt'] = (10, dd)
        blocks.append(e)
    palette = []
    for s in sorted(pal, key=pal.get):
        e = {'Name': (8, 'minecraft:' + name_of(s))}
        pr = props_of(s)
        if pr:
            e['Properties'] = (10, {k: (8, v) for k, v in pr.items()})
        palette.append(e)
    root = {'DataVersion': I(DATA_VERSION),
            'size': (9, (3, [struct.pack('>i', x1 - x0 + 1), struct.pack('>i', y1 - y0 + 1), struct.pack('>i', z1 - z0 + 1)])),
            'palette': (9, (10, palette)), 'blocks': (9, (10, blocks)), 'entities': (9, (10, []))}
    open(path, 'wb').write(gzip.compress(nbt.serialize('', root)))


def fn(name, lines):
    p = os.path.join(FD, name + '.mcfunction')
    open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(x for x in lines if x) + '\n')


J = lambda o: json.dumps(o, ensure_ascii=False)
place, labels, tps = [], [], {}
for it in items:
    write_structure(os.path.join(SD, it['key'] + '.nbt'), it['b'])
    px, py, pz = it['ox'] + it['mn'][0], GY + it['mn'][1], it['oz'] + it['mn'][2]
    place.append(f'place template {NS}:{it["key"]} {px} {py} {pz}')
    cx = it['ox']
    front = it['oz'] + it['mx'][2] + 3
    labels.append(f'summon text_display {cx} {GY + 3} {front} {{billboard:"center",tags:["bt_label"],text:{J(it["title"])},'
                  f'background:-1442840576,transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.6f,1.6f,1.6f]}}}}')
    dist = max(it['mx'][1] + 6, (it['mx'][0] - it['mn'][0]) + 4, 12)
    tps[it['key']] = (cx, GY + max(4, it['mx'][1] // 2), it['oz'] + it['mx'][2] + dist, 180.0, 15.0)

# ---- 구역: 바닥 색(지면 한 층), 입구 문(돌기둥 2 + 색 들보), 이름 표지판, 구역 시작 이동 ----
TF = 'transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[%sf,%sf,%sf]}'
zfloor, zgate, zsign, ztp, zinfo = [], [], [], {}, []
for zname, zblock in ZONES:
    zi = [it for it in items if zone_of(it['group']) == zname]
    if not zi:
        continue
    zx0 = min(it['ox'] + it['mn'][0] for it in zi) - 6; zx1 = max(it['ox'] + it['mx'][0] for it in zi) + 6
    zz0 = min(it['oz'] + it['mn'][2] for it in zi) - 6; zz1 = max(it['oz'] + it['mx'][2] for it in zi) + 6
    for xa in range(zx0, zx1 + 1, 128):
        for za in range(zz0, zz1 + 1, 128):
            zfloor.append(f'fill {xa} {GY - 1} {za} {min(xa + 127, zx1)} {GY - 1} {min(za + 127, zz1)} {zblock}')
    gx, gz = zx0 - 2, zz0 + 12
    zgate += [f'fill {gx - 10} {GY - 1} {gz - 2} {zx0} {GY - 1} {gz + 2} smooth_stone',
              f'fill {gx} {GY} {gz - 3} {gx} {GY + 5} {gz - 3} stone_bricks', f'fill {gx} {GY} {gz + 3} {gx} {GY + 5} {gz + 3} stone_bricks',
              f'fill {gx} {GY + 6} {gz - 3} {gx} {GY + 6} {gz + 3} {zblock}',
              f'setblock {gx} {GY + 5} {gz - 2} lantern[hanging=true]', f'setblock {gx} {GY + 5} {gz + 2} lantern[hanging=true]']
    zsign.append(f'summon text_display {gx - 1} {GY + 9} {gz} {{billboard:"center",tags:["bt_label"],text:{J(zname + " 구역 · " + str(len(zi)) + "채")},'
                 f'background:-1442840576,{TF % (5, 5, 5)}}}')
    ztp[zname] = (gx - 9, GY, gz, -90.0, 0.0)
    zinfo.append(dict(구역=zname, 바닥=zblock, 건물수=len(zi), 범위=[zx0, zz0, zx1, zz1], 입구=[gx, GY, gz], 순간이동=list(ztp[zname][:3])))
# 레아루카리아: 원본 세이브 좌표 그대로(리전 복사). 표지판만 세움
zsign.append(f'summon text_display {RAYA_TP[0]} {RAYA_TP[1] + 6} {RAYA_TP[2] + 8} {{billboard:"center",tags:["bt_label"],'
             f'text:{J("레아루카리아(마술학원) 구역 · 원본 세이브 블록 그대로")},background:-1442840576,{TF % (4, 4, 4)}}}')
ztp['레아루카리아'] = RAYA_TP
zinfo.append(dict(구역='레아루카리아', 바닥='(원본 지형 그대로)', 건물수=1, 범위=[0, 512, 1023, 1535], 입구=list(RAYA_TP[:3]), 순간이동=list(RAYA_TP[:3])))

bases = [it for it in items if it['key'] == 'sp_p11_base']
water = []
if bases:
    base = bases[0]
    bx0, bx1 = base['ox'] + base['mn'][0] - 6, base['ox'] + base['mx'][0] + 6
    bz0, bz1 = base['oz'] + base['mn'][2] - 6, base['oz'] + base['mx'][2] + 6
    for xa in range(bx0, bx1 + 1, 30):
        for za in range(bz0, bz1 + 1, 30):
            xb, zb = min(xa + 29, bx1), min(za + 29, bz1)
            water.append(f'fill {xa} {GY - 3} {za} {xb} {GY - 1} {zb} water')

fl_add, fl_rem = [], []
step = 15 * 16
for xa in range(minx, maxx + 1, step):
    for za in range(minz, maxz + 1, step):
        xb, zb = min(xa + step - 1, maxx), min(za + step - 1, maxz)
        fl_add.append(f'forceload add {xa} {za} {xb} {zb}')
        fl_rem.append(f'forceload remove {xa} {za} {xb} {zb}')

fl_add.append(f'forceload add {RAYA_TP[0]} {RAYA_TP[2] + 8}'); fl_rem.append(f'forceload remove {RAYA_TP[0]} {RAYA_TP[2] + 8}')
fn('load', ['scoreboard objectives add bt_show dummy', 'time set noon'])
fn('tick', [f'execute as @a[tag=!bt_hello] run function {NS}:hello'])
SP = {'text': ' '}


def btn(label, cmd, color, hover):
    return {'text': f'[{label}]', 'color': color, 'bold': True,
            'click_event': {'action': 'run_command', 'command': cmd}, 'hover_event': {'action': 'show_text', 'value': hover}}


groups = [g for g, _ in GROUPS]
MENU = J([{'text': '\n━━ 베어타이쿤 건축물 확인용 ━━\n', 'color': 'gold', 'bold': True},
          btn('1. 건축물 세우기', f'/function {NS}:build', 'yellow', '들어오면 자동으로 세웁니다. 안 보이면 누르세요'), SP,
          btn('다시 세우기', f'/function {NS}:rebuild', 'red', '지우고 처음 상태로 다시 세움'), {'text': '\n'},
          *sum([[btn(g, f'/function {NS}:menu_{i}', 'aqua', f'{g} 목록'), SP] for i, g in enumerate(groups)], []),
          {'text': '\n구역 입구: ', 'color': 'gold'},
          *sum([[btn(z, f'/tp @s {p[0]} {p[1]} {p[2]} {p[3]} {p[4]}', 'light_purple', f'{z} 구역 입구로'), SP] for z, p in ztp.items()], []),
          {'text': '\n'}, btn('낮 고정', '/time set noon', 'gray', '낮으로'), SP,
          btn('메뉴 다시', f'/function {NS}:menu', 'gray', '이 메뉴')])
AUTO = f'execute unless score #built bt_show matches 1 run function {NS}:build'
fn('hello', ['tag @s add bt_hello', 'gamemode creative @s', f'tellraw @s {MENU}', AUTO])
fn('menu', [f'tellraw @s {MENU}'])
for i, g in enumerate(groups):
    row = [{'text': f'\n━━ {g} ━━\n', 'color': 'gold', 'bold': True}]
    for it in [x for x in items if x['group'] == g]:
        x, y, z, yaw, pitch = tps[it['key']]
        row += [btn(it['title'].split('(')[0].strip()[:24], f'/tp @s {x} {y} {z} {yaw} {pitch}', 'green', it['title']), {'text': '\n'}]
    row += [btn('처음 메뉴', f'/function {NS}:menu', 'gray', '메뉴')]
    fn(f'menu_{i}', [AUTO, f'tellraw @s {J(row)}'])
fn('build', ['execute if score #built bt_show matches 1 run return run tellraw @s {"text":"이미 세웠습니다. 다시 세우려면 [다시 세우기]","color":"gray"}',
             *fl_add, 'tellraw @s {"text":"청크를 불러오는 중… 3초 뒤 건축물을 세웁니다. 잠시 기다리세요","color":"yellow"}',
             f'schedule function {NS}:build2 60t'])
fn('build2', [*zfloor, *water, *place, *zgate, 'kill @e[type=text_display,tag=bt_label]', *labels, *zsign, *fl_rem,
              'scoreboard players set #built bt_show 1',
              'tellraw @a {"text":"건축물을 모두 세웠습니다. 묶음 버튼으로 이동하세요.","color":"green"}', f'function {NS}:menu'])
fn('rebuild', [*fl_add, 'tellraw @s {"text":"지우는 중…","color":"yellow"}', f'schedule function {NS}:rebuild2 60t'])
clr = []
for xa in range(minx, maxx + 1, 32):
    for za in range(minz, maxz + 1, 32):
        xb, zb = min(xa + 31, maxx), min(za + 31, maxz)
        for ya in range(GY - 3, GY + 161, 16):
            clr.append(f'fill {xa} {ya} {za} {xb} {min(ya + 15, GY + 160)} {zb} air')
        clr.append(f'fill {xa} {GY - 3} {za} {xb} {GY - 3} {zb} stone')
        clr.append(f'fill {xa} {GY - 2} {za} {xb} {GY - 2} {zb} dirt')
        clr.append(f'fill {xa} {GY - 1} {za} {xb} {GY - 1} {zb} grass_block')
fn('rebuild2', [*clr, 'scoreboard players set #built bt_show 0', f'schedule function {NS}:build 20t'])

summary = [dict(묶음=it['group'], 이름=it['key'], 제목=it['title'], 출처=src_note.get(it['key'], ''), 원점=[it['ox'], GY, it['oz']],
                크기=[it['mx'][i] - it['mn'][i] + 1 for i in range(3)], 블록=len(it['b'].b), 순간이동=tps[it['key']][:3]) for it in items]
json.dump(dict(세이브=W, 범위=[minx, minz, maxx, maxz], 강제불러오기명령=len(fl_add), 뺀것={k: EXCL[k] for k in dropped}, 구역=zinfo, 구조물=summary),
          open(os.path.join(OUTJ, f'확인맵_배치_{NAME.split("_")[-1]}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('구조물', len(items), '범위', (minx, minz, maxx, maxz), '강제불러오기', len(fl_add), '청크',
      ((maxx - minx) // 16 + 1) * ((maxz - minz) // 16 + 1))
