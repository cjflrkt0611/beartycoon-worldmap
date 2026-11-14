"""04-1B 동굴 도구: 선반 길(반블록 단위, 점프 없음)·사다리/덩굴 굴뚝·경사 굴·웅덩이·폭포·기포 기둥·물 봉인·자동 조명·젖은 바위 재질.
Box(메모리)만 고친다. tag: 1 동굴공기 2 웅덩이 3 폭포 4 기포 5 길 6 받침 7 사다리·덩굴 8 빛 9 복구 11 문 12 운석 13 난간"""
import math
import numpy as np
from scipy import ndimage as nd
from b41_lib import *

ST = {}
def st():
    if not ST:
        ST.update(
            air=AIR, cave_air=S('cave_air'), stone=S('stone'), andesite=S('andesite'), tuff=S('tuff'), cobble=S('cobblestone'), mcobble=S('mossy_cobblestone'),
            moss=S('moss_block'), gravel=S('gravel'), calcite=S('calcite'), clay=S('clay'), drip=S('dripstone_block'),
            src=S('water', level='0'), flow1=S('water', level='1'), fall=S('water', level='8'), bub=S('bubble_column', drag='false'), soul=S('soul_sand'),
            sea=S('sea_lantern'), shroom=S('shroomlight'), mcarpet=S('moss_carpet'),
            slabs=[S('cobblestone_slab', type='bottom', waterlogged='false'), S('mossy_cobblestone_slab', type='bottom', waterlogged='false'),
                   S('stone_slab', type='bottom', waterlogged='false'), S('andesite_slab', type='bottom', waterlogged='false'),
                   S('tuff_slab', type='bottom', waterlogged='false')],
        )
        # 뒤에서 쓸 상태를 미리 등록(성질 표가 중간에 낡지 않게)
        for f in ('north', 'south', 'east', 'west', 'up', 'down'):
            lichen_state([f])
        for w in 'NSEW':
            ladder_state(w); vine_state(w)
        S('cave_vines', age='25', berries='true'); S('cave_vines_plant', berries='true')
        S('pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged='false')
        S('pointed_dripstone', thickness='base', vertical_direction='down', waterlogged='false')
        S('amethyst_cluster', facing='up', waterlogged='false'); S('large_amethyst_bud', facing='up', waterlogged='false')
        for n in ('mossy_stone_bricks', 'cracked_stone_bricks', 'basalt', 'obsidian', 'crying_obsidian', 'magma_block', 'amethyst_block'):
            S(n)
        S('basalt', axis='y')
    return ST

DIRS = {'N': (0, -1), 'S': (0, 1), 'E': (1, 0), 'W': (-1, 0)}
OPP = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
NAME = {'N': 'north', 'S': 'south', 'E': 'east', 'W': 'west'}

def ladder_state(wall):   # wall: 사다리가 붙는 고체가 있는 방향
    return S('ladder', facing=NAME[OPP[wall]], waterlogged='false')
def vine_state(wall):
    d = dict(east='false', north='false', south='false', up='false', west='false'); d[NAME[wall]] = 'true'
    return S('vine', **d)
def lichen_state(faces):
    d = dict(down='false', east='false', north='false', south='false', up='false', waterlogged='false', west='false')
    for f in faces: d[f] = 'true'
    return S('glow_lichen', **d)

class Cave:
    """box 위에서 동굴을 만든다. walk: 길 칸 목록(발 칸, 그림·검사용), marks: 좌표 표시"""
    def __init__(self, box, seed):
        self.b = box; self.seed = seed; st()
        self.walk = []          # (x, y, z, 이름)
        self.marks = []         # (종류, x, y, z, 글)
        self.carved = np.zeros(box.V.shape, bool)
        self.spill = np.zeros(box.V.shape, bool)       # 의도한 넘침·폭포 칸(봉인 제외)
        self.nopath = np.zeros((box.nz, box.nx), bool) # 낙하 기둥(턱·선반 금지) 2D
        self.rng = np.random.default_rng(seed)
        self.noparapet = set()   # 턱을 두지 않을 길 칸(오르기 입구·출구)

    # ------------------------------------------------ 기본
    def carve(self, m, tag=1):
        b = self.b; P = props()
        m = m & ~b.lock & ~P['water'][b.V]
        b.V[m] = ST['cave_air']; b.tag[m] = tag; self.carved |= m
    def rock(self, m, mat=None, tag=6):
        b = self.b
        m = m & ~b.lock
        b.V[m] = ST['stone'] if mat is None else mat; b.tag[m] = tag
    def slab(self, x, z):
        h = (int(x)*73856093 ^ int(z)*19349663 ^ self.seed) & 7
        return ST['slabs'][[0, 1, 1, 2, 3, 4, 0, 1][h]]

    # ------------------------------------------------ 선반 길 (점프 없이: 칸마다 0.5 이하)
    def shelf(self, pts, width=(4, 7), name='길', parapet=True, corbel=True, wall_side=None, clear=4, keep_floor=False):
        """pts: [(x, z, 발높이)] 중심선(발높이 = 서는 높이, 0.5 단위로 맞춤). 폭은 width 사이에서 흔들림.
        corbel: 바닥 아래를 벽 쪽으로 깊어지는 받침으로 채움. parapet: 바깥 가장자리(아래가 3칸 넘게 빈 곳)에 턱 1칸."""
        b = self.b; P = props()
        P_ = []
        for a, c in zip(pts[:-1], pts[1:]):
            n = max(2, int(math.dist(a[:2], c[:2])*4))
            for t in np.linspace(0, 1, n, endpoint=False):
                P_.append([a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t, a[2]+(c[2]-a[2])*t])
        P_.append(list(pts[-1])); P_ = np.array(P_)
        s = np.r_[0, np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))]
        w = width[0]+(width[1]-width[0])*(0.5+0.5*noise2(s, [0.0], 11, self.seed+5)[0])
        x0, x1 = int(P_[:, 0].min()-6), int(P_[:, 0].max()+7); z0, z1 = int(P_[:, 1].min()-6), int(P_[:, 1].max()+7)
        best = {}
        for (x, z, h), ww, ss in zip(P_, w, s):
            r = ww/2
            for zz in range(int(math.floor(z-r)), int(math.ceil(z+r))+1):
                for xx in range(int(math.floor(x-r)), int(math.ceil(x+r))+1):
                    d = math.hypot(xx+0.5-x, zz+0.5-z)
                    if d <= r and (d < best.get((xx, zz), (9e9,))[0]):
                        best[(xx, zz)] = (d, h, r, ss)
        cells = {}
        for (xx, zz), (d, h, r, ss) in best.items():
            if not (b.x0 <= xx < b.x1 and b.z0 <= zz < b.z1): continue
            if self.nopath[zz-b.z0, xx-b.x0]: continue
            n_ = int(math.floor(round(h*2)/2))
            if (b.tag[max(n_-3-b.y0, 0):n_+2-b.y0, zz-b.z0, xx-b.x0] == 5).any(): continue
            cells[(xx, zz)] = (round(h*2)/2, d, r)
        # 바닥·받침·머리 공간
        for (xx, zz), (H, d, r) in cells.items():
            n = int(math.floor(H)); half = (H-n) > 0.25
            iz, ix = zz-b.z0, xx-b.x0
            top = n-1   # 꽉 찬 블록 꼭대기 칸
            for y in range(n, n+clear+(1 if half else 0)):
                iy = y-b.y0
                if 0 <= iy < b.ny and not b.lock[iy, iz, ix] and not P['water'][b.V[iy, iz, ix]]:
                    if P['solid'][b.V[iy, iz, ix]] or P['plant'][b.V[iy, iz, ix]]:
                        b.V[iy, iz, ix] = ST['cave_air']; b.tag[iy, iz, ix] = 1; self.carved[iy, iz, ix] = True
            iy = top-b.y0
            if not b.lock[iy, iz, ix]:
                b.V[iy, iz, ix] = ST['stone'] if not keep_floor or not P['full'][b.V[iy, iz, ix]] else b.V[iy, iz, ix]; b.tag[iy, iz, ix] = 5
            if half:
                b.V[n-b.y0, iz, ix] = self.slab(xx, zz); b.tag[n-b.y0, iz, ix] = 5
            if corbel:
                depth = 3+1.3*max(0.0, (d/r)*0+0)   # 기본 두께
                # 벽 쪽(바깥 가장자리에서 먼 칸)일수록 깊게: 이웃 중 길이 아닌 빈칸까지 거리로 근사
                dep = int(3+1.3*(r-d)+1.5*noise3([xx], [n], [zz], 5, self.seed+9)[0, 0, 0])
                for k in range(1, max(dep, 2)+1):
                    iy2 = top-k-b.y0
                    if iy2 < 0: break
                    c = b.V[iy2, iz, ix]
                    if P['solid'][c] and not P['plant'][c]: break
                    if b.lock[iy2, iz, ix] or P['water'][c]: break
                    b.V[iy2, iz, ix] = ST['stone']; b.tag[iy2, iz, ix] = 6
        feet = {}
        for (xx, zz), (H, d, r) in cells.items():
            feet[(xx, zz)] = H
            self.walk.append((xx, int(math.floor(H)), zz, name))
        if parapet:
            self.parapet(feet)
        return feet

    def parapet(self, feet, skip=None):
        """길 가장자리 중 바깥쪽이 3칸 넘게 빈 곳에 바위 턱(높이 1, 가끔 2) — 끊긴 자연 턱처럼 재질을 섞음"""
        b = self.b; P = props()
        mats = [ST['stone'], ST['andesite'], ST['mcobble'], ST['cobble'], ST['tuff']]
        for (xx, zz), H in feet.items():
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (xx+dx, zz+dz)
                if q in feet: continue
                if skip is not None and (xx, zz) in skip: continue
                if (xx, zz) in self.noparapet: continue
                if not (b.x0 <= q[0] < b.x1 and b.z0 <= q[1] < b.z1): continue
                n = int(math.floor(H))
                # 바깥 칸 아래로 빈 깊이
                drop = 0
                for y in range(n-1, n-8, -1):
                    c = b.get(q[0], y, q[1])
                    if P['solid'][c] or P['water'][c]: break
                    drop += 1
                if drop >= 3:
                    hgt = 1+int(((xx*31+zz*17+self.seed) % 7) == 0)
                    for k in range(hgt):
                        y = n+k+(1 if H-n > 0.25 else 0)
                        c = b.get(xx, y, zz)
                        if P['air'][c] and not b.lock[y-b.y0, zz-b.z0, xx-b.x0]:
                            b.put(xx, y, zz, mats[(xx*7+zz*13+k) % 5], tag=13)
                    break

    # ------------------------------------------------ 사다리·덩굴 굴뚝
    def climb(self, x, z, ybot, ytop, wall, kind='ladder', rest_every=11, slot=True, name='오름', arrive=None):
        """(x,z): 오르는 칸 열. wall: 붙는 고체 방향(N/S/E/W). ybot: 아래 서는 높이(발 칸 Y), ytop: 위 서는 높이.
        slot=True면 벽을 1칸 파서 홈(굴뚝)으로 만든다. rest_every 칸마다 옆 칸에 쉼 턱.
        arrive: 꼭대기에서 내려설 방향(N/S/E/W, 기본 = wall 반대)"""
        b = self.b; P = props()
        dx, dz = DIRS[wall]
        sideA = (dz, dx) if wall in 'EW' else (dz, dx)
        tdx, tdz = (0, 1) if wall in 'EW' else (1, 0)   # 옆 방향
        stt = ladder_state(wall) if kind == 'ladder' else vine_state(wall)
        for y in range(ybot, ytop+2):
            # 오르는 칸과 머리 공간
            if P['solid'][b.get(x, y, z)] or P['water'][b.get(x, y, z)] is False:
                pass
            b.lock[y-b.y0, z-b.z0, x-b.x0] = False
            b.put(x, y, z, ST['cave_air'], tag=1)
            self.carved[y-b.y0, z-b.z0, x-b.x0] = True
            # 뒤 벽은 고체
            wx, wz = x+dx, z+dz
            if not P['solid'][b.get(wx, y, wz)] or P['slab_b'][b.get(wx, y, wz)]:
                b.put(wx, y, wz, ST['stone'], tag=6)
            b.lock[y-b.y0, wz-b.z0, wx-b.x0] = True
            if slot:   # 홈: 양옆도 바위(벽에 판 굴뚝 느낌), 아래쪽은 열려 있음
                for s in (1, -1):
                    sx, sz = x+tdx*s, z+tdz*s
                    if P['air'][b.get(sx, y, sz)] and y > ybot+1 and y < ytop:
                        b.put(sx, y, sz, ST['stone'], tag=6)
        for y in range(ybot, ytop):
            b.put(x, y, z, stt, tag=7); b.lock[y-b.y0, z-b.z0, x-b.x0] = True
        # 맨 아래 서는 칸 바닥
        if not P['full'][b.get(x, ybot-1, z)]: b.put(x, ybot-1, z, ST['stone'], tag=6)
        # 쉼 턱(옆 칸 발판 + 머리 공간 2)
        for k, y in enumerate(range(ybot+rest_every, ytop-2, rest_every)):
            s = 1 if k % 2 == 0 else -1
            sx, sz = x+tdx*s, z+tdz*s
            b.put(sx, y-1, sz, ST['stone'], tag=6)
            for yy in (y, y+1, y+2):
                b.lock[yy-b.y0, sz-b.z0, sx-b.x0] = False
                b.put(sx, yy, sz, ST['cave_air'], tag=1)
            b.put(sx+dx, y, sz+dz, ST['stone'], tag=6); b.put(sx+dx, y+1, sz+dz, ST['stone'], tag=6)
            self.walk.append((sx, y, sz, name+' 쉼턱'))
        # 꼭대기: 내려설 칸(바닥 고체 + 머리 공간)
        a = arrive or OPP[wall]
        ax, az = x+DIRS[a][0], z+DIRS[a][1]
        if not P['full'][b.get(ax, ytop-1, az)]: b.put(ax, ytop-1, az, ST['stone'], tag=5)
        for yy in (ytop, ytop+1, ytop+2):
            if P['solid'][b.get(ax, yy, az)] and not b.lock[yy-b.y0, az-b.z0, ax-b.x0]: b.put(ax, yy, az, ST['cave_air'], tag=1)
            if P['solid'][b.get(x, yy, z)] and yy > ytop: b.put(x, yy, z, ST['cave_air'], tag=1)
        for y in range(ybot, ytop+1): self.walk.append((x, y, z, name))
        for yy in (ytop, ytop+1, ytop+2):   # 꼭대기 칸·내려설 칸 머리 공간은 뒤 단계가 막지 못하게
            for (qx, qz) in ((x, z), (ax, az)):
                if P['air'][b.get(qx, yy, qz)]: b.lock[yy-b.y0, qz-b.z0, qx-b.x0] = True
        for yy in (ybot, ybot+1):
            if P['air'][b.get(x, yy, z)]: b.lock[yy-b.y0, z-b.z0, x-b.x0] = True
        for ddx in (-1, 0, 1):
            for ddz in (-1, 0, 1):
                self.noparapet.add((x+ddx, z+ddz)); self.noparapet.add((ax+ddx, az+ddz))
        return (x, ybot, z), (ax, ytop, az)

    def connect(self, px, pz, y, inward, maxn=6, hallair=None):
        """오르기 칸(px,pz)에서 inward 방향으로 폭 3 통로(y..y+2 비움, y-1 바닥)를 이미 있는 바닥을 만날 때까지 판다. 턱(tag 13)은 걷어낸다."""
        b = self.b; P = props()
        dx, dz = DIRS[inward]; tdx, tdz = (0, 1) if inward in 'EW' else (1, 0)
        for i in range(1, maxn+1):
            joined = False
            for sgn in (0, -1, 1):
                x, z = px+dx*i+tdx*sgn, pz+dz*i+tdz*sgn
                if not (b.x0 <= x < b.x1 and b.z0 <= z < b.z1): continue
                self.noparapet.add((x, z))
                had = P['full'][b.get(x, y-1, z)] and not P['solid'][b.get(x, y, z)]
                for yy in (y, y+1, y+2):
                    c = b.get(x, yy, z); iy = yy-b.y0
                    if (P['solid'][c] or b.tag[iy, z-b.z0, x-b.x0] == 13) and not b.lock[iy, z-b.z0, x-b.x0] and not P['water'][c]:
                        b.put(x, yy, z, ST['cave_air'], tag=1); self.carved[iy, z-b.z0, x-b.x0] = True
                c = b.get(x, y-1, z)
                if not P['full'][c] and not P['water'][c] and not b.lock[y-1-b.y0, z-b.z0, x-b.x0]: b.put(x, y-1, z, ST['stone'], tag=5)
                if sgn == 0:
                    joined = had
                    self.walk.append((x, y, z, '이음'))
            if joined and i >= 2: break

    # ------------------------------------------------ 경사 굴(속 굴)
    def tunnel(self, pts, w=6, h=5, name='굴', seed=0, floor=True, rough=1.0):
        """pts: [(x, z, 발높이)] — 바닥은 반블록 단위 경사(점프 없음), 단면은 노이즈 아치(폭 w, 높이 h)."""
        b = self.b; P = props()
        P_ = []
        for a, c in zip(pts[:-1], pts[1:]):
            n = max(2, int(math.dist(a[:2], c[:2])*3))
            for t in np.linspace(0, 1, n, endpoint=False):
                P_.append([a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t, a[2]+(c[2]-a[2])*t])
        P_.append(list(pts[-1])); P_ = np.array(P_)
        s = np.r_[0, np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))]
        nw = noise2(s, [0.0], 9, self.seed+seed)[0]; nh = noise2(s, [0.0], 7, self.seed+seed+1)[0]
        best = {}
        for (x, z, H), a1, a2, ss in zip(P_, nw, nh, s):
            ww = w/2*(1+0.22*rough*a1); hh = h*(1+0.2*rough*a2)
            r = ww
            for zz in range(int(math.floor(z-r-1)), int(math.ceil(z+r+1))+1):
                for xx in range(int(math.floor(x-r-1)), int(math.ceil(x+r+1))+1):
                    d = math.hypot(xx+0.5-x, zz+0.5-z)
                    if d <= r+0.01 and d < best.get((xx, zz), (9e9,))[0]:
                        best[(xx, zz)] = (d, H, r, hh)
        feet = {}
        for (xx, zz), (d, H, r, hh) in best.items():
            if not (b.x0 <= xx < b.x1 and b.z0 <= zz < b.z1): continue
            Hq = round(H*2)/2; n = int(math.floor(Hq)); half = Hq-n > 0.25
            top = Hq+hh*math.sqrt(max(0.0, 1-(d/(r+0.4))**2))+0.5
            iz, ix = zz-b.z0, xx-b.x0
            # 이미 있는 길 바닥(±2칸 안)이 있으면 그 칸은 손대지 않음(길끼리 만나는 곳 높이 어긋남 방지)
            if (b.tag[max(n-3-b.y0, 0):n+2-b.y0, iz, ix] == 5).any():
                continue
            for y in range(n, int(round(top))+1):
                iy = y-b.y0
                if 0 <= iy < b.ny and not b.lock[iy, iz, ix] and not P['water'][b.V[iy, iz, ix]] and b.tag[iy, iz, ix] not in (5, 13):
                    b.V[iy, iz, ix] = ST['cave_air']; b.tag[iy, iz, ix] = 1; self.carved[iy, iz, ix] = True
            if floor:
                if not b.lock[n-1-b.y0, iz, ix] and not P['full'][b.V[n-1-b.y0, iz, ix]]:
                    b.V[n-1-b.y0, iz, ix] = ST['stone']; b.tag[n-1-b.y0, iz, ix] = 5
                if half and not b.lock[n-b.y0, iz, ix]:
                    b.V[n-b.y0, iz, ix] = self.slab(xx, zz); b.tag[n-b.y0, iz, ix] = 5
                if d <= r-1.0:
                    feet[(xx, zz)] = Hq; self.walk.append((xx, n, zz, name))
        return feet

    # ------------------------------------------------ 물
    def pool(self, m2, ys, depth=3, light_rate=0.08, tag=2):
        """m2(2D) 칸에 수면 ys 웅덩이(ys-depth+1..ys 원천, 바닥 ys-depth 바위, 바닥 빛 일부 바다 랜턴)"""
        b = self.b
        zz, xx = np.nonzero(m2)
        for z, x in zip(zz, xx):
            for y in range(ys-depth+1, ys+1):
                iy = y-b.y0
                if b.lock[iy, z, x] and b.V[iy, z, x] != ST['bub']: continue
                b.V[iy, z, x] = ST['src']; b.tag[iy, z, x] = tag
            iy = ys-depth-b.y0
            h = ((int(x)*73856093) ^ (int(z)*19349663) ^ (self.seed*7)) % 1000
            if not b.lock[iy, z, x]:
                b.V[iy, z, x] = ST['sea'] if h < light_rate*1000 else (ST['gravel'] if h % 5 == 0 else ST['stone']); b.tag[iy, z, x] = tag
            # 수면 위 2칸 비움
            for y in (ys+1, ys+2):
                iy = y-b.y0
                if props()['solid'][b.V[iy, z, x]] and not b.lock[iy, z, x]: b.V[iy, z, x] = ST['cave_air']; b.tag[iy, z, x] = 1

    def fall(self, lips, ys_top, name='폭포'):
        """lips: [(x,z)] 넘침 칸(위 웅덩이 원천 옆 빈칸, 높이 ys_top). level=1 → 그 아래 level=8 이 물·고체 만날 때까지.
        반환: 끝난 곳 [(x, y_bottom, z, 아래칸 이름)]"""
        b = self.b; P = props()
        ends = []
        for (x, z) in lips:
            b.put(x, ys_top, z, ST['flow1'], tag=3, force=True); self.spill[ys_top-b.y0, z-b.z0, x-b.x0] = True
            b.lock[ys_top-b.y0, z-b.z0, x-b.x0] = True
            y = ys_top-1
            while y > b.y0:
                c = b.get(x, y, z)
                if P['water'][c] or (P['solid'][c] and not P['plant'][c]): break
                b.put(x, y, z, ST['fall'], tag=3, force=True); self.spill[y-b.y0, z-b.z0, x-b.x0] = True
                b.lock[y-b.y0, z-b.z0, x-b.x0] = True
                y -= 1
            ends.append((x, y, z, REG.names[b.get(x, y, z)]))
        return ends

    def seal(self, allow=None):
        """물 원천 칸의 옆(4)·아래 칸이 공기류면 바위로 막는다(의도한 넘침 칸 제외). 반환: 막은 칸 수"""
        b = self.b; P = props()
        tot = 0
        for _ in range(4):
            src = np.isin(b.V, [ST['src'], ST['bub']])
            pas = P['passable'][b.V] & ~P['water'][b.V]
            bad = np.zeros_like(src)
            for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
                nb = np.roll(src, sh, ax)
                bad |= nb & pas
            nb = np.roll(src, -1, 0); bad |= nb & pas     # 원천 아래 칸(nb[y] = src[y+1])
            bad &= ~self.spill
            if allow is not None: bad &= ~allow
            bad &= ~b.lock | (b.tag == 1)
            n = int(bad.sum())
            if n == 0: break
            self.sealed = getattr(self, 'sealed', []) + [tuple(int(v) for v in p) for p in np.argwhere(bad)[:, [2, 0, 1]] + [b.x0, b.y0, b.z0]]
            b.V[bad] = ST['stone']; b.tag[bad] = 6; tot += n
        return tot

    def bubble(self, cells, y_soul, y_top):
        """cells: [(x,z)] 기둥 열. y_soul 에 영혼 모래, 그 위 y_top 까지 기포 기둥(원천)."""
        b = self.b
        for (x, z) in cells:
            b.put(x, y_soul, z, ST['soul'], tag=4, force=True); b.lock[y_soul-b.y0, z-b.z0, x-b.x0] = True
            for y in range(y_soul+1, y_top+1):
                b.put(x, y, z, ST['bub'], tag=4, force=True); b.lock[y-b.y0, z-b.z0, x-b.x0] = True

    # ------------------------------------------------ 빛
    def auto_light(self, region, need=1, want=8, main=None, max_iter=12):
        """region(3D bool): 이 안의 설 수 있는 칸이 블록 빛 need 이상이 되게 발광 이끼·동굴 덩굴(열매)·버섯불을 자연스럽게 둔다.
        main(3D bool): 큰길 칸 — want 이상을 목표(권장)"""
        b = self.b
        S('glow_lichen', down='false', east='false', north='false', south='false', up='false', waterlogged='false', west='true')
        S('cave_vines', age='25', berries='true'); S('cave_vines_plant', berries='true')
        P = props()
        added = dict(발광이끼=0, 동굴덩굴=0, 버섯불=0)
        for it in range(max_iter):
            P = props()
            Lt = block_light(b.V)
            sf, ss = stand_cells(b.V)
            stand = (sf | ss) & region
            dark = stand & (Lt < need)
            weak = (main & stand & (Lt < want)) if main is not None else np.zeros_like(dark)
            if not dark.any() and not weak.any(): break
            pts = np.argwhere(dark | weak)
            # 띄엄띄엄 고르기(7칸 격자)
            key = (pts[:, 0]//7)*1000003+(pts[:, 1]//7)*1009+(pts[:, 2]//7)
            _, first = np.unique(key, return_index=True)
            for (y, z, x) in pts[first]:
                placed = False
                # 1) 가까운 천장에 동굴 덩굴(열매, 빛 14) — 위로 6칸 안 고체 천장
                for yy in range(y+3, min(y+9, b.ny-1)):
                    if P['opaque'][b.V[yy, z, x]]:
                        if yy-1 > y+2 and P['air'][b.V[yy-1, z, x]] and not b.lock[yy-1, z, x]:
                            ln = 1+int((x+z) % 3 == 0)
                            for k in range(ln):
                                if P['air'][b.V[yy-1-k, z, x]] and yy-1-k > y+2:
                                    b.V[yy-1-k, z, x] = S('cave_vines', age='25', berries='true') if k == ln-1 else S('cave_vines_plant', berries='true')
                                    b.tag[yy-1-k, z, x] = 8
                            added['동굴덩굴'] += 1; placed = True
                        break
                    if not P['air'][b.V[yy, z, x]]: break
                if placed: continue
                # 2) 가까운 벽에 발광 이끼 덩어리(3–6칸)
                done = False
                for r in range(1, 5):
                    for dy in range(0, 3):
                        for dz, dx, face in ((0, r, 'east'), (0, -r, 'west'), (r, 0, 'south'), (-r, 0, 'north')):
                            yy, zz, xx = y+dy, z+dz, x+dx
                            if not (0 <= yy < b.ny and 0 <= zz < b.nz and 0 <= xx < b.nx): continue
                            if P['opaque'][b.V[yy, zz, xx]]:
                                sx, sz = xx-np.sign(dx), zz-np.sign(dz)
                                if P['air'][b.V[yy, sz, sx]] and not b.lock[yy, sz, sx]:
                                    for k in range(-1, 2):
                                        for kk in (0, 1):
                                            ty, tz, tx = yy+kk, sz+(k if dx else 0), sx+(k if dz else 0)
                                            if 0 <= ty < b.ny and 0 <= tz < b.nz and 0 <= tx < b.nx and P['air'][b.V[ty, tz, tx]] and \
                                                    P['opaque'][b.V[ty, tz+np.sign(dz), tx+np.sign(dx)]] and not b.lock[ty, tz, tx]:
                                                b.V[ty, tz, tx] = lichen_state([face]); b.tag[ty, tz, tx] = 8
                                    added['발광이끼'] += 1; done = True
                                break
                        if done: break
                    if done: break
                if done: continue
                # 3) 바닥 옆 바위에 버섯불 박기
                for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    yy, zz, xx = y-1, z+dz, x+dx
                    if 0 <= zz < b.nz and 0 <= xx < b.nx and P['opaque'][b.V[yy, zz, xx]] and not b.lock[yy, zz, xx]:
                        b.V[yy, zz, xx] = ST['shroom']; b.tag[yy, zz, xx] = 8; added['버섯불'] += 1; break
        Lt = block_light(b.V)
        sf, ss = stand_cells(b.V)
        stand = (sf | ss) & region
        # 마지막 수단: 남은 어두운 칸 바로 아래 바닥 블록을 버섯불로
        for (y, z, x) in np.argwhere(stand & (Lt < need)):
            if y >= 1 and not b.lock[y-1, z, x]:
                b.V[y-1, z, x] = ST['shroom']; b.tag[y-1, z, x] = 8; added['버섯불'] += 1
        Lt = block_light(b.V)
        sf, ss = stand_cells(b.V)
        stand = (sf | ss) & region
        return added, dict(설수있는칸=int(stand.sum()), 빛0칸=int((stand & (Lt < 1)).sum()), 빛최소=int(Lt[stand].min()) if stand.any() else None,
                           큰길=int((main & stand).sum()) if main is not None else 0, 큰길_빛8이상=int((main & stand & (Lt >= 8)).sum()) if main is not None else 0), Lt

    # ------------------------------------------------ 젖은 바위·장식
    def wet_rock(self, region, seed):
        """region 안 드러난 바위 면 중 물 둘레 5칸: 이끼 낀 조약돌·이끼 블록·점토, 그 밖: 돌·안산암·응회암 섞임. 천장에 점적석 일부."""
        b = self.b; P = props()
        water = P['water'][b.V]
        near = nd.distance_transform_edt(~water) <= 5
        sol = P['opaque'][b.V] & ~b.lock & np.isin(b.tag, (0, 1, 6, 9))
        air = P['air'][b.V]
        exp = np.zeros_like(sol)
        for ax in range(3):
            for sh in (1, -1): exp |= np.roll(air, sh, ax)
        m = sol & exp & region & (b.tag != 5) & np.array([n in ('stone', 'andesite', 'tuff', 'dirt', 'gravel', 'cobblestone', 'diorite', 'granite') for n in REG.names])[b.V]
        n1 = noise3(b.X, b.Y, b.Z, 4, seed); n2 = noise3(b.X, b.Y, b.Z, 1.7, seed+1)
        wet = m & near
        b.V[wet & (n1 > 0.1)] = ST['mcobble']
        b.V[wet & (n1 > 0.45)] = ST['moss']
        b.V[wet & (n1 < -0.55)] = ST['clay']
        dry = m & ~near
        b.V[dry & (n1 > 0.5)] = ST['andesite']; b.V[dry & (n1 < -0.5)] = ST['tuff']; b.V[dry & (n2 > 0.75)] = ST['mcobble']
        # 점적석(천장 아래 1–2칸, 드문드문) — 길 위 머리 공간 피함
        S('pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged='false'); S('pointed_dripstone', thickness='base', vertical_direction='down', waterlogged='false')
        P = props()
        air = P['air'][b.V]
        ceil = np.zeros_like(air); ceil[:-1] = P['opaque'][b.V[1:]] & air[:-1]
        walkcol = np.zeros(b.V.shape, bool)
        for (x, y, z, _) in self.walk:
            iy, iz, ix = y-b.y0, z-b.z0, x-b.x0
            if 0 <= iz < b.nz and 0 <= ix < b.nx: walkcol[max(iy, 0):iy+6, iz, ix] = True
        cand = ceil & region & ~walkcol & (n2 > 0.62) & ~b.lock
        down2 = np.zeros_like(air); down2[1:-1] = air[:-2] & air[1:-1]
        yy, zz, xx = np.nonzero(cand)
        nd_ = 0
        for y, z, x in zip(yy, zz, xx):
            if y < 3 or not (air[y-1, z, x] and air[y-2, z, x] and air[y-3, z, x]): continue
            if ((x*7+z*3) % 2) == 0:
                b.V[y, z, x] = S('pointed_dripstone', thickness='base', vertical_direction='down', waterlogged='false')
                b.V[y-1, z, x] = S('pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged='false')
            else:
                b.V[y, z, x] = S('pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged='false')
            b.V[y+1, z, x] = ST['drip'] if P['opaque'][b.V[y+1, z, x]] else b.V[y+1, z, x]
            nd_ += 1
        return int(wet.sum()), int(dry.sum()), nd_
