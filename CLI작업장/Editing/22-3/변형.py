"""22-3 반복 건물 다양화: 꼴(블록 자리·방향 속성)은 그대로, 건물 칸의 재료만 건물마다 다르게(읽기 → 목록·그림).
python -I -X utf8 변형.py [--그림] → QA/22-3/변형.json {x,y,z,전,후}, 그림 시안_<무리>.png"""
import sys, json, zipfile, os, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[1]; ROOT = WS.parent
sys.path.insert(0, str(ROOT/'review/claude/07-2_마을건축'))
import kit2, schemlib
JAR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
NAMES = {n.split('/')[-1][:-5] for n in zipfile.ZipFile(JAR).namelist() if n.startswith('assets/minecraft/blockstates/')}
D = json.load(open(HERE/'건물칸.json', encoding='utf8'))
LV = ['', 'exposed', 'weathered', 'oxidized']


def copper(n, shift):
    """구리 산화 단계 올리기(밀랍칠 유지)."""
    if 'copper' not in n and 'lightning_rod' not in n: return n
    if n.startswith(('raw_', 'copper_ore', 'deepslate_copper')): return n
    w = n.startswith('waxed_'); b = n[6:] if w else n
    lv = 0
    for i, l in enumerate(LV[1:], 1):
        if b.startswith(l + '_'): lv = i; b = b[len(l) + 1:]
    nl = min(lv + shift, 3)
    if b == 'copper_block': nb = 'copper_block' if nl == 0 else f'{LV[nl]}_copper'
    elif b == 'copper': nb = 'copper_block' if nl == 0 else f'{LV[nl]}_copper'
    else: nb = b if nl == 0 else f'{LV[nl]}_{b}'
    return ('waxed_' if w else '') + nb


def wood(n, frm, to):
    return n.replace(frm + '_', to + '_', 1) if n.startswith(frm + '_') else n


def mk(cu=0, sw=None, wd=None):
    sw = sw or {}

    def f(n):
        n = copper(n, cu)
        if wd: n = wood(n, 'dark_oak', wd)
        for a, b in sw.items():
            if n == a or n.startswith(a + '_') and a + '_' in n and n[len(a):] in ('_stairs', '_slab', '_wall', '_carpet', '_banner', '_wall_banner'):
                n = b + n[len(a):]; break
        return n
    return f


BR_MUD = {'bricks': 'mud_bricks', 'brick': 'mud_brick'}        # bricks / brick_stairs
BR_DS = {'bricks': 'deepslate_bricks', 'brick': 'deepslate_brick'}
VAR = {
    # 스팀: 구리 녹 단계·벽돌·널 색
    '21': ('발전소', '원래', mk()),
    '22': ('발전소', '녹 2단계 + 흙벽돌', mk(2, BR_MUD)),
    '26': ('발전소', '푸른 녹 + 석재 벽돌', mk(3, {'cobblestone': 'stone_bricks'})),
    '128': ('발전소', '녹 1단계 + 심층암 벽돌', mk(1, BR_DS)),
    '24': ('무선 전신탑', '원래(작은 것)', mk()),
    '120': ('무선 전신탑', '녹 1 + 흙벽돌', mk(1, BR_MUD)),
    '121': ('무선 전신탑', '녹 2 + 가문비 널', mk(2, wd='spruce')),   # 검토 2: 122와 녹 단계만 달랐음
    '122': ('무선 전신탑', '푸른 녹', mk(3)),
    '123': ('무선 전신탑', '녹 1 + 가문비 널', mk(1, wd='spruce')),
    '134': ('무선 전신탑', '녹 2 + 심층암 벽돌', mk(2, BR_DS)),
    '135': ('무선 전신탑', '푸른 녹 + 맹그로브 널', mk(3, wd='mangrove')),
    '137': ('기술자의 집', '원래', mk()),
    '138': ('기술자의 집', '가문비 + 녹 1', mk(1, wd='spruce')),
    '139': ('기술자의 집', '맹그로브 + 붉은 벽돌 지붕 + 녹 2', mk(2, {'deepslate_tile': 'brick'}, wd='mangrove')),
}
# 도적 캠프: 동쪽(원래 검정·빨강), 남쪽(가문비·파랑), 서쪽(아카시아·초록·갈색)
SOUTH = mk(0, {'red_wool': 'blue_wool', 'red': 'blue'}, wd='spruce')
WEST = mk(0, {'red_wool': 'green_wool', 'red': 'green', 'black_wool': 'brown_wool', 'black': 'brown'}, wd='acacia')
WEST2 = mk(0, {'red_wool': 'brown_wool', 'red': 'brown', 'black_wool': 'green_wool', 'black': 'green'}, wd='acacia')
for k in ('56', '57', '58', '59', '60', '61'): VAR[k] = (D[k]['이름'], '동쪽 캠프: 원래(검정·빨강·짙은 참나무)', mk())
for k in ('62', '63', '64', '65', '66'): VAR[k] = (D[k]['이름'], '남쪽 캠프: 가문비·파랑', SOUTH)
for k in ('156', '157', '159', '160', '161'): VAR[k] = (D[k]['이름'], '서쪽 캠프: 아카시아·초록', WEST)
VAR['159'] = (D['159']['이름'], '서쪽 캠프: 아카시아·초록(지붕 검정 줄 → 초록 줄)', mk(0, {'red_wool': 'green_wool', 'red': 'green', 'black_wool': 'green_wool', 'black': 'green'}, wd='acacia'))   # 검토 1: 갈색 한 색이 되던 것
VAR['158'] = (D['158']['이름'], '서쪽 캠프 둘째 망루: 아카시아·갈색 천·초록 띠', WEST2)

KEEPBE = ('chest', 'barrel', 'bell', 'decorated_pot', 'lectern', 'furnace', 'smoker', 'blast_furnace', 'hopper', 'dispenser', 'dropper', 'sign', 'bed', 'campfire', 'spawner', 'skull', 'head', 'brewing_stand', 'jukebox', 'crafter', 'bulb', 'golem')
out = []; miss = collections.Counter(); per = {}
for k, (lab, why, f) in VAR.items():
    r = D[k]; ch = 0
    for x, y, z, s in r['칸']:
        nm = s.split('[')[0].split(':')[-1]
        if any(t in nm for t in KEEPBE): continue
        nn = f(nm)
        if nn == nm: continue
        if nn not in NAMES: miss[(nm, nn)] += 1; continue
        out.append(dict(x=x, y=y, z=z, 전=s, 후='minecraft:' + nn + s[len('minecraft:' + nm):])); ch += 1
    per[k] = dict(이름=lab, 변형=why, 바뀐칸=ch, 자리=r['상자'][:3])
    print(k, lab, why, ch)
print('없는 블록 이름(안 바꿈)', dict(miss))
(WS/'QA/22-3').mkdir(parents=True, exist_ok=True)
json.dump(out, open(WS/'QA/22-3/변형.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(per, open(WS/'QA/22-3/변형_요약.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('전체 바뀐 칸', len(out))

if '--그림' in sys.argv:
    from PIL import Image, ImageDraw
    NEW = {(e['x'], e['y'], e['z']): e['후'] for e in out}
    groups = collections.defaultdict(list)
    for k, (lab, why, f) in VAR.items(): groups['도적' if lab.startswith('도적') else lab].append(k)
    for g, ks in groups.items():
        tiles = []
        for k in ks:
            r = D[k]; x0, y0, z0 = r['상자'][:3]; bl = {}
            for x, y, z, s in r['칸']:
                s2 = NEW.get((x, y, z), s); bl[(x - x0, y - y0, z - z0)] = s2.split(':', 1)[-1]
            f_ = HERE/f'_t{k}.png'; schemlib.render(bl, str(f_), f"{k} {r['이름']} — {VAR[k][1]}", a=6 if len(bl) > 5000 else 9)
            t = Image.open(f_).convert('RGB'); tiles.append(t.crop((0, 0, t.width * 2 // 5 + 20, t.height))); f_.unlink()
        cols = 4 if len(tiles) > 4 else len(tiles); w = max(t.width for t in tiles); h = max(t.height for t in tiles)
        S = Image.new('RGB', (w * cols, h * ((len(tiles) + cols - 1) // cols)), 'white')
        for i, t in enumerate(tiles): S.paste(t, ((i % cols) * w, (i // cols) * h))
        if S.width > 3000: S = S.resize((3000, int(S.height * 3000 / S.width)))
        S.save(HERE/f'시안_{g}.png'); print('그림', g, S.size)
