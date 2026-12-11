"""16-0 확인 투어: 정본(BearTycoon_W07_건축배치)을 읽기만 해서 각 자리에 설 수 있는지 판독하고, 아니면 가까운 설 자리로 고친다.
설 자리 = 발밑 고체(물·용암·거미줄 아님), 발·머리 두 칸이 비었거나 몸이 지나가는 풀 따위, 물·용암·물 잠김 아님.
'fly' 표식은 발·머리만 본다(일부러 공중). 'keepy' 는 보고서 높이보다 아래(구덩이)로 내려가지 않게. 결과: points16_판독.json.  쓰기 없음.
실행: python -I -X utf8 judge16.py"""
import sys, json, math, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
import points16 as PT

if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있어 읽지 않음')

AIR = {'air', 'cave_air', 'void_air'}
THRU = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter',
        'pink_petals', 'wildflowers', 'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'red_tulip', 'orange_tulip',
        'white_tulip', 'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'torchflower', 'closed_eyeblossom',
        'open_eyeblossom', 'sunflower', 'lilac', 'rose_bush', 'peony', 'firefly_bush', 'glow_lichen', 'vine', 'hanging_roots',
        'cave_vines', 'cave_vines_plant', 'sculk_vein', 'brown_mushroom', 'red_mushroom', 'small_dripleaf', 'spore_blossom',
        'pale_hanging_moss', 'resin_clump', 'sugar_cane', 'cactus_flower', 'torch', 'wall_torch', 'soul_torch', 'soul_wall_torch',
        'redstone_wire', 'rail', 'lever', 'tripwire', 'nether_sprouts', 'crimson_roots', 'warped_roots', 'golden_dandelion'}
FLUID = {'water', 'lava', 'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'}
BAD_FLOOR = {'cobweb', 'powder_snow', 'fire', 'soul_fire', 'campfire', 'soul_campfire', 'magma_block', 'cactus', 'sweet_berry_bush',
             'pointed_dripstone', 'lava_cauldron', 'scaffolding', 'ladder'}

def info(i):
    n = io.REG.names[i]; p = io.REG.props[i]
    return n, p
def is_fluid(i):
    n, p = info(i); return n in FLUID or p.get('waterlogged') == 'true'
def passable(i, feet=False):
    n, p = info(i)
    if is_fluid(i): return False
    if n in AIR or n in THRU or n.endswith('_button') or n.endswith('_sign') and 'wall' in n: return True
    if feet and (n.endswith('_carpet') or (n == 'snow' and int(p.get('layers', '1')) <= 1)): return True
    return False
def solid_floor(i):
    n, p = info(i)
    if n in AIR or n in THRU or n in BAD_FLOOR or is_fluid(i): return False
    if n.endswith('_fence') or n.endswith('_wall') or n.endswith('_fence_gate') or n.endswith('_carpet'): return False  # 울타리·담 위는 1.5칸이라 설 자리로 안 봄
    return True

def ok_at(V, o, x, y, z, fly=False):
    g = lambda yy: int(V[yy+64, z-o[1], x-o[0]])
    if not (-63 <= y <= 318): return False
    f, h = g(y), g(y+1)
    if not (passable(f, True) and passable(h)): return False
    if fly: return True
    return solid_floor(g(y-1))

def desc(V, o, x, y, z):
    g = lambda yy: io.REG.names[int(V[yy+64, z-o[1], x-o[0]])]
    lava = sum(io.REG.names[int(V[yy+64, z+dz-o[1], x+dx-o[0]])] == 'lava' for dx in (-1, 0, 1) for dz in (-1, 0, 1) for yy in (y-1, y))
    return dict(발밑=g(y-1), 발=g(y), 머리=g(y+1), 경고=('바로 옆 용암 %d칸' % lava) if lava else '')

def yaw_to(x, z, lx, lz):
    return round(math.degrees(math.atan2(-(lx-x), (lz-z))))

out = []; fixed = 0
R = 10
for (num, grp, x, y, z, yaw, pitch, title, detail, star, flags, src) in PT.P:
    fl = set(f for f in flags.split(';') if f and not f.startswith('look=')) if flags else set()
    look = next((f[5:] for f in flags.split(';') if f.startswith('look=')), None) if flags else None
    if yaw is None and look:
        lx, lz = map(int, look.split(',')); yaw = yaw_to(x, z, lx, lz)
    V, o = L.read_box(x-R, z-R, x+R, z+R)
    fly = 'fly' in fl
    if ok_at(V, o, x, y, z, fly):
        res = dict(x=x, y=y, z=z, 판독='그대로')
    else:
        g0 = int(V[y+64, z-o[1], x-o[0]]); orig_solid = not passable(g0, True)
        best = None
        for dx in range(-R, R+1):
            for dz in range(-R, R+1):
                hd = math.hypot(dx, dz)
                if hd > R: continue
                for dy in (range(0, 13) if 'keepy' in fl else range(-12, 13)):  # keepy: 보고서 높이(방 바닥)보다 내려가지 않음
                    if ok_at(V, o, x+dx, y+dy, z+dz, fly):
                        s = 2*hd + abs(dy) + (3 if (orig_solid and dy < 0) else 0)
                        if desc(V, o, x+dx, y+dy, z+dz)['경고']: s += 20  # 바로 옆 용암이면 뒤로 물러선 자리를 고름
                        if best is None or s < best[0]: best = (s, x+dx, y+dy, z+dz)
        if best is None:
            res = dict(x=x, y=y, z=z, 판독='설 자리 못 찾음(10칸 안)')
        else:
            _, nx, ny, nz = best
            why = desc(V, o, x, y, z)
            res = dict(x=nx, y=ny, z=nz, 판독=f'고침: 원래 ({x} {y} {z}) 발밑 {why["발밑"]}·발 {why["발"]}·머리 {why["머리"]} → ({nx} {ny} {nz})')
            fixed += 1
            if look:
                lx, lz = map(int, look.split(',')); yaw = yaw_to(nx, nz, lx, lz)
    res.update(desc(V, o, res['x'], res['y'], res['z']))
    out.append(dict(번호=num, 묶음=grp, 원래=[x, y, z], yaw=yaw, pitch=pitch, 볼것=title, 자세히=detail, 별=star, 표식=sorted(fl), 근거=src, **res))
    print(num, res['판독'], res['발밑'], res['경고'], flush=True)

chest = {}
for k, (cx, cy, cz, st) in PT.CHESTS.items():
    V, o = L.read_box(cx, cz, cx, cz)
    i = int(V[cy+64, cz-o[1], cx-o[0]])
    chest[k] = dict(자리=[cx, cy, cz], 지금블록=io.REG.keys[i], 놓을블록=st)
    print('상자', k, io.REG.keys[i])
json.dump(dict(자리=out, 고친수=fixed, 상자=chest), open(HERE/'points16_판독.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('곳', len(out), '고침', fixed, '못찾음', sum(1 for r in out if r['판독'].startswith('설 자리 못')))
