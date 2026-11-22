"""건축물 확인용 평지 세계 만들기.

- 새 세이브 폴더(평지 생성) + 데이터팩 bt_show:
  - 구조물 37개를 마인크래프트 구조물 파일(data/bt_show/structure/*.nbt)로 넣음(공기 칸은 빼서 WorldEdit -a 와 같음)
  - 처음 들어가면 채팅 메뉴: [건축물 세우기] → 게임이 /place template 로 줄지어 세움 + 이름표(글자 표시)
  - 묶음별 순간이동 버튼
- 사용: python -I make_showcase.py <saves폴더> <세이브이름> <틀로 쓸 level.dat>
"""
import gzip, json, os, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'CLI작업장', 'Source'))
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import b31_io as nbt  # noqa: E402
from schemlib import name_of, props_of, DATA_VERSION, sign_text, sign_nbt  # noqa: E402
import make as waymake  # noqa: E402  (07-1 경유 구조물)
import volcano2, steampunk2, lobby, lobby5, lobby6, waystone2  # noqa: E402
import rules  # noqa: E402
import desert_pyr4, wind_ground, hero_statue, island_houses, lobby11  # noqa: E402
import lobby8, lobby9, lobby10, wind3, desert_pyr3, ruins8, desert_camp3, steam3, lobby_entry3, lobby_entry4, camps4  # noqa: E402
import emblem_set  # noqa: E402
import elf  # noqa: E402  (09-1 엘프마을 10종)
import wind2, desert2, desert3, desert_pyr, lobby_entry2, wind_original, ruins6, ruins7  # noqa: E402

SAVES, NAME, LEVEL_TMPL = sys.argv[1], sys.argv[2], sys.argv[3]
TITLE = sys.argv[4] if len(sys.argv) > 4 else 'W07 건축물 확인용 2차'
W = os.path.join(SAVES, NAME)
if os.path.exists(W):
    raise SystemExit(f'이미 있음: {W} (덮어쓰지 않음)')
NS = 'bt_show'
GY = -60  # 평지 발 칸(풀 윗면 -61)

I = lambda v: (3, struct.pack('>i', v))
B = lambda v: (1, struct.pack('>b', v))
D = lambda v: (6, struct.pack('>d', v))
L = lambda v: (4, struct.pack('>q', v))


def norm(b):
    for k, v in list(b.b.items()):
        if '[' not in v and (v in ('basalt', 'polished_basalt', 'hay_block', 'bone_block') or v.endswith(('_log', '_wood', '_stem'))):
            b.b[k] = v + '[axis=y]'
    b.connect()
    return b


GROUPS = [
    ('경유 구조물', [(k, t, f) for k, t, f in waymake.DESIGNS] + list(waystone2.DESIGNS)),
    ('화산 폐마을', volcano2.DESIGNS),
    ('스팀펑크', [d for d in steampunk2.DESIGNS if d[0] != 'sp_p11_base']),
    ('부유 기지', [d for d in steampunk2.DESIGNS if d[0] == 'sp_p11_base']),
    ('로비 모양 건물', [d for d in lobby5.DESIGNS if d[0].startswith('lob5_s') and d[0][6:7].isdigit()]),
    ('로비 시가지(5차 확정)', [d for d in lobby5.DESIGNS if d[0] == 'lob5_town']),
    ('마굿간·밀밭·진입로', [d for d in lobby6.DESIGNS if d[0] not in ('lob6_town', 'lob7_town')]),
]
SET = sys.argv[5] if len(sys.argv) > 5 else '확정'
WIND_DESERT = [
    ('바람마을', list(wind3.DESIGNS)),   # 3차 부탄 종 외장(11/19, 통합 12차부터)
    ('바람 큰 수도원 지면형', list(wind_ground.DESIGNS)),   # 11/20 사용자: 부유섬 아닌 지면 설치형(원본 세이브는 wind_original 그대로 보관)
    ('사막 오아시스 마을', desert3.DESIGNS),   # 3차 외장(11/19, 통합 11차부터)
    ('도적 캠프', [d for d in desert2.DESIGNS if d[0].startswith('des_c')] + list(desert_camp3.DESIGNS)),   # 3차 협곡 은신처 추가(11/19, 통합 15차부터)
    ('피라미드·오아시스 호수', list(desert_pyr4.DESIGNS)),   # 4차: 기존 0.9배·참고 설계도 구조(11/20, 통합 19차부터)
    ('용사의 동상(4방향)', list(hero_statue.DESIGNS)),   # 11/20 새로
    ('멜레멜레 고상가옥(6)', [d for d in island_houses.DESIGNS if d[0].startswith('mel_')]),   # 11/20 새로
    ('아칼라 낚시터 고상가옥(4)', [d for d in island_houses.DESIGNS if d[0].startswith('aka_')]),   # 11/20 새로
    ('성터·버려진 성', list(ruins8.DESIGNS)),   # 5차: 무너진 만큼 잔해·고목·바위 무덤(11/19, 통합 14차부터)
    # 11/20 사용자: 몬스터 야영지 전부 폐지(통합 19차부터 뺌)
]
if SET == '통합':   # 진입로 풍차·망루는 2배판으로 바꿔 넣음
    GROUPS = [(g, [d for d in ds if d[0] not in ('lob6_entry_windmill', 'lob6_entry_tower')]) for g, ds in GROUPS]
    GROUPS = GROUPS + [('로비 진입로 4차(망루 둥근 돌탑)', list(lobby_entry4.DESIGNS))] + WIND_DESERT   # 11/19 3차(통합 16차부터)
    GROUPS = GROUPS + [('특수 건축물 오브제(따로 놓기, 큰·작은)', list(emblem_set.DESIGNS))]   # 11/21 사용자: 오브제는 건물에서 떼어 따로
    GROUPS = GROUPS + [('엘프마을 10종(09-1)', list(elf.DESIGNS))]   # 11/22 사용자: 코키리 숲 분위기 독자 디자인
    GROUPS = [(g, ds) if g != '스팀펑크' else ('바다마을 스팀펑크 3차', list(steam3.DESIGNS)) for g, ds in GROUPS]
    # 11/19 로비 8차: 모양 건물 20종을 곡선 지붕·내민 층판으로 바꾸고, 8차 시가지 추가(5차 확정 시가지는 비교용으로 둠)
    GROUPS = [(g, ds) if g != '로비 모양 건물' else ('로비 모양 건물 8차(곡선 지붕·내민 층)', [d for d in lobby8.DESIGNS if d[0] != 'lob8_town']) for g, ds in GROUPS]
    GROUPS.insert(next(i for i, (g, _) in enumerate(GROUPS) if g.startswith('로비 시가지')) + 1, ('로비 시가지 8차', [d for d in lobby8.DESIGNS if d[0] == 'lob8_town']))
    # 11/19 로비 9차: 사용자 참고 설계도(중세 저택) 스타일 집 8종(통합 17차부터)
    # 11/19 로비 10차: 로비 건축물 전부 참고 설계도 양식으로 통일(통합 18차부터). 8차 모양 건물·8차 시가지·9차 집을 10차로 바꿈
    GROUPS = [(g, ds) if g != '로비 모양 건물 8차(곡선 지붕·내민 층)' else ('로비 모양 건물 10차(참고 설계도 양식)', [d for d in lobby10.DESIGNS if d[0].startswith('lob10_s')]) for g, ds in GROUPS]
    GROUPS = [(g, ds) if g != '로비 시가지 8차' else ('로비 시가지 10차', [d for d in lobby10.DESIGNS if d[0] == 'lob10_town']) for g, ds in GROUPS]
    # 11/20 로비 11차: 2배 분수(광장 노점·종탑 뺌), 통합 20차부터
    GROUPS = [(g, ds) if g != '로비 시가지 10차' else ('로비 시가지 11차(이끼 낀 돌 분수탑)', list(lobby11.DESIGNS)) for g, ds in GROUPS]
    GROUPS.insert(next(i for i, (g, _) in enumerate(GROUPS) if g.startswith('로비 모양 건물 10차')) + 1, ('로비 집 10차(참고 설계도 양식)', [d for d in lobby10.DESIGNS if d[0].startswith('lob10_h')]))
if SET == '바람사막':
    GROUPS = [
        ('바람마을', [d for d in wind2.DESIGNS if d[0] != 'wind_monastery']),
        ('바람 큰 수도원', [d for d in wind2.DESIGNS if d[0] == 'wind_monastery']),
        ('사막 오아시스 마을', desert3.DESIGNS),   # 3차 외장(11/19)
        ('도적 캠프', [d for d in desert2.DESIGNS if d[0].startswith('des_c')]),
    ]

# ---------------- 배치 ----------------
# 마을 건물: 묶음마다 2줄(동서), 묶음 사이 남북 간격. 큰 건축물(가로·세로 70칸 넘음): 오른쪽(동쪽)에 따로 한 줄(남북).
# 평지 세계 바닥(Y-64) 아래로 내려가는 부분은 잘라 낸다(안 자르면 게임이 그 구조물을 통째로 놓지 않음).
LARGE = 70
items = []
z_line = 0
large = []
row_w = 0
for gi, (gname, ds) in enumerate(GROUPS):
    built = []
    for key, title, fn in ds:
        b = fn()
        rules.apply_rules(b, title, key)      # 11/20 공통 규칙(굴뚝 0–1개, 층마다 광원)
        b = norm(b)
        if key == 'wind_monastery':   # 떠 있는 섬 원본: 아래 암반까지 보이게 통째로 띄움(맨 아래가 땅 높이)
            lift = -min(p[1] for p in b.b) - 1
            b.b = {(x, y + lift, z): s for (x, y, z), s in b.b.items()}
        b.b = {p: s for p, s in b.b.items() if GY + p[1] >= -64}
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        e = (key, title, b, (x0, y0, z0), (x1, y1, z1))
        big = max(x1 - x0 + 1, z1 - z0 + 1) > LARGE and not key.startswith('camp_')   # 야영지는 묶음째 한자리
        (large if big else built).append((gname, e) if big else e)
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
# 큰 건축물 줄
xl = row_w + 40
zc = 0
for gname, (key, title, b, mn, mx) in large:
    Ld = mx[2] - mn[2] + 1
    items.append(dict(group='큰 건축물', key=key, title=title, b=b, mn=mn, mx=mx, ox=xl - mn[0], oz=zc + Ld - 1 - mx[2]))
    zc += Ld + 30
GROUPS = [(g, ds) for g, ds in GROUPS if any(it['group'] == g for it in items)] + [('큰 건축물', [])]
# 원점 좌표를 세계 좌표로(가운데 근처 0,0)
X_SHIFT, Z_SHIFT = 16, 16
for it in items:
    it['ox'] += X_SHIFT; it['oz'] += Z_SHIFT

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
d['spawn'] = (10, {'pos': (11, struct.pack('>3i', 8, GY, -6)), 'dimension': (8, 'minecraft:overworld'),
                   'yaw': (5, struct.pack('>f', 0.0)), 'pitch': (5, struct.pack('>f', 0.0))})
for k in ('LastPlayed',):
    d[k] = L(0)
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

# ---------------- 데이터팩 ----------------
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
        if t:                                                # 매단 간판 글(블록 엔티티)
            d = sign_nbt(t)
            d['id'] = (8, 'minecraft:' + ('hanging_sign' if 'hanging_sign' in s else 'sign'))
            e['nbt'] = (10, d)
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
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')


J = lambda o: json.dumps(o, ensure_ascii=False)
place, labels, tps = [], [], {}
minx = min(it['ox'] + it['mn'][0] for it in items) - 8
maxx = max(it['ox'] + it['mx'][0] for it in items) + 8
minz = min(it['oz'] + it['mn'][2] for it in items) - 8
maxz = max(it['oz'] + it['mx'][2] for it in items) + 8
for it in items:
    write_structure(os.path.join(SD, it['key'] + '.nbt'), it['b'])
    px, py, pz = it['ox'] + it['mn'][0], GY + it['mn'][1], it['oz'] + it['mn'][2]
    place.append(f'place template {NS}:{it["key"]} {px} {py} {pz}')
    cx = it['ox']; top = GY + it['mx'][1] + 3
    front = it['oz'] + it['mx'][2] + 3
    labels.append(f'summon text_display {cx} {GY + 3} {front} {{billboard:"center",tags:["bt_label"],text:{J(it["title"])},'
                  f'background:-1442840576,transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.6f,1.6f,1.6f]}}}}')
    dist = max(it['mx'][1] + 6, (it['mx'][0] - it['mn'][0]) + 4, 12)
    tps[it['key']] = (cx, GY + max(4, it['mx'][1] // 2), it['oz'] + it['mx'][2] + dist, 180.0, 15.0)

# 부유 기지는 물 위에: 기지 둘레 얕은 바다(3칸)를 먼저 만든다
bases = [it for it in items if it['key'] == 'sp_p11_base']
water = []
if bases:
    base = bases[0]
    bx0, bx1 = base['ox'] + base['mn'][0] - 6, base['ox'] + base['mx'][0] + 6
    bz0, bz1 = base['oz'] + base['mn'][2] - 6, base['oz'] + base['mx'][2] + 6
else:
    bx0, bx1, bz0, bz1 = 0, -1, 0, -1
for xa in range(bx0, bx1 + 1, 30):
    for za in range(bz0, bz1 + 1, 30):
        xb, zb = min(xa + 29, bx1), min(za + 29, bz1)
        water.append(f'fill {xa} {GY - 3} {za} {xb} {GY - 1} {zb} water')

# 강제 불러오기(청크 256개씩 나눔)
fl_add, fl_rem = [], []
step = 15 * 16
for xa in range(minx, maxx + 1, step):
    for za in range(minz, maxz + 1, step):
        xb, zb = min(xa + step - 1, maxx), min(za + step - 1, maxz)
        fl_add.append(f'forceload add {xa} {za} {xb} {zb}')
        fl_rem.append(f'forceload remove {xa} {za} {xb} {zb}')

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
fn('build2', [*water, *place, 'kill @e[type=text_display,tag=bt_label]', *labels, *fl_rem,
              'scoreboard players set #built bt_show 1',
              'tellraw @a {"text":"건축물을 모두 세웠습니다. 묶음 버튼으로 이동하세요.","color":"green"}', f'function {NS}:menu'])
fn('rebuild', [*fl_add, f'fill {minx} {GY} {minz} {maxx} {GY + 40} {maxz} air strict' if False else '',
               'tellraw @s {"text":"지우는 중…","color":"yellow"}', f'schedule function {NS}:rebuild2 60t'])
# 지우기: 높이 40칸씩 나눠 공기로, 땅(풀·흙)은 다시 깔기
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

# 기록
summary = [dict(묶음=it['group'], 이름=it['key'], 제목=it['title'], 원점=[it['ox'], GY, it['oz']],
                크기=[it['mx'][i] - it['mn'][i] + 1 for i in range(3)], 순간이동=tps[it['key']][:3]) for it in items]
json.dump(dict(세이브=W, 범위=[minx, minz, maxx, maxz], 강제불러오기명령=len(fl_add), 구조물=summary),
          open(os.path.join(HERE, f'확인맵_배치_{NAME.split("_")[-1]}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('구조물', len(items), '범위', (minx, minz, maxx, maxz), '강제불러오기', len(fl_add), '청크',
      ((maxx - minx) // 16 + 1) * ((maxz - minz) // 16 + 1))
