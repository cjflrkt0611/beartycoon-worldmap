"""15-2 가운데 들 지형 2판(사용자 12/08 "가운데 들은 지형을 수정해도 좋아"): ② 왕의 언덕, ① 분홍 샘→거인 뼈 머리 북쪽→뼈 동쪽→꺼진 골→큰 구멍 개울·폭포, 라 구멍 쪽으로 기운 둘레.
python -I -X utf8 가운데들_지형.py plan|write [--다시]
plan : 정본 읽기만. 설계 배열·검사 수치·그림을 만든다(--다시 = 판독 다시).
write: 게임 꺼짐 확인 → 세계잠금 → 리전 백업(백업/15-2/가운데들지형_전) → 타일마다 다시 읽어 같은 설계를 얹고 write_box → 다시 읽어 대조 → 잠금 풂.
3판(검토2 반영): 상자 경계 40칸에서 0, 바뀌는 구역만 다듬기, 솟은 돌·구멍 테 30칸 보호, 언덕 둘레 굴곡·곁봉우리·능선·노두, 개울 큰 굽이·폭 3–9·샘 넘침, 개울 속 나무 걷음, 턱 풀기.
4판(재검토 반영): 메운 윗면 잔디(3판 흙 덮임 고침), 개울 속 나무 수관까지 걷음, 길 앞 물 높이 미리 내림, 골 벽은 옛 비탈과 만날 때까지, 구멍 테 보호 반지름 24, 3칸↑ 옆면 흙은 돌로.
5판(재검토2 반영): 땅에 닿은 밑동을 잃은 나무 덩어리 통째 걷기, 골 가장자리 깊이 제한(칸당 0.8), 재질은 무리 잡음(바둑판 없앰), 물가·구멍 둘레는 2칸 턱부터 옆면 돌.
2판에서 바뀐 점: 나무는 땅과 함께 올리고 내림(묻거나 자르지 않음), 큰길과 만나는 곳은 자연 돌다리 밑 굴, 개울 끝은 구멍 서쪽 테(Y83)에서 돌 홈으로 나가 바닥 못으로 떨어짐(벽 나선 계단 피함),
'라'는 깎지 않고 구멍 둘레를 완만히 올려 구멍 쪽으로 기울게 함(구멍 테 Y83 고정), 보호 구역 둘레 높이 변화는 10칸에 걸쳐 줄임. 망루·흔적·틈은 이번에 하지 않는다."""
import sys, json, shutil, time, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
OUT = WS/'Editing/15-2/지형'; OUT.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
BX0, BZ0, BX1, BZ1 = 1640, 1800, 3280, 2440
T = 128
HX, HZ = 3230, 2324                                      # 큰 구멍 가운데
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite'}
BONEART = {'bone_block', 'dripstone_block', 'pointed_dripstone'}
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom', 'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
def luts():
    nm = io.REG.names
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([n.endswith(('_log', '_wood')) and 'stripped' not in n for n in nm])
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest') for n in nm])      # 나무 부품(나무 도감은 울타리를 가지로 씀)
    nat = np.array([n in NAT or n.endswith('_ore') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab') for n in nm]))   # 흙빛 반블록 = 길 턱(길은 따로 보호)
    return nm, soft, leaf, log, tp, nat, wat, art
def tiles():
    return [(x, z) for z in range(BZ0, BZ1, T) for x in range(BX0, BX1, T)]
# ---------------------------------------------------------------- 1. 판독(지면·인공·나무·물)
SX, SZ = BX1-BX0, BZ1-BZ0
G = np.zeros((SZ, SX), int); ART = np.zeros((SZ, SX), bool); TREE = np.zeros((SZ, SX), bool); WAT = np.zeros((SZ, SX), bool)
gp = OUT/'판독2.npz'
if gp.exists() and '--다시' not in sys.argv:
    d = np.load(gp); G, ART, TREE, WAT = d['G'], d['ART'], d['TREE'], d['WAT']
else:
    for (x0, z0) in tiles():
        V, (X0, Z0) = L.read_box(x0, z0, min(x0+T, BX1)-1, min(z0+T, BZ1)-1)
        nm, soft, leaf, log, tp, nat, wat, art = luts()
        sx, sz = min(x0+T, BX1)-x0, min(z0+T, BZ1)-z0
        v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]
        gy = 383-np.argmax(nat[v][::-1], 0)
        G[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = gy-64
        yy = np.arange(384)[:, None, None]; above = yy > gy[None]-12
        ART[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = (art[v] & above).any(0) | (np.array([n in BONEART for n in nm])[v] & above).any(0)
        TREE[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = (tp[v] & (yy > gy[None])).any(0)
        WAT[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = (wat[v] & (yy >= gy[None]-1)).any(0)
        print('판독', x0, z0, flush=True)
    np.savez_compressed(gp, G=G, ART=ART, TREE=TREE, WAT=WAT)
ZZ, XX = np.mgrid[BZ0:BZ1, BX0:BX1]
D = np.load(WS/'Editing/15-2/길지도.npz'); ROAD = D['SRC'][BZ0:BZ1, BX0:BX1] > 0
NOTCH = (XX >= 3190) & (XX <= 3214) & (np.abs(ZZ-HZ) <= 6)          # 개울이 구멍 테를 넘는 자리
SPILL = (XX >= 2516) & (XX <= 2526) & (np.abs(ZZ-1873) <= 5)          # 분홍 샘 동쪽 넘침 자리
OPEN = NOTCH | SPILL
PROTR = nd.binary_dilation(ROAD, np.ones((9, 9), bool))               # 길 4칸 안
def noise(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(G.shape), sig); return a/(a.std()+1e-6)
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
Gs = nd.median_filter(G, 5).astype(float)
SPIKE = (G - nd.median_filter(G, 7)) >= 3                              # 솟은 돌기둥·문 가로돌 같은 것(자연 돌로 지어 인공 판정에 안 걸림)
RIM = np.hypot(XX-HX, ZZ-HZ) < 24                                     # 큰 구멍 테 장식·벽(조약돌이라 지면으로 읽힘)
EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)  # 상자 경계 40칸 안에서 0으로
# ---------------------------------------------------------------- 2. ② 왕의 언덕(3판: 둘레 굴곡·곁봉우리·능선·비대칭 어깨)
cx, cz = 1960, 2170
u = (XX-cx)*np.cos(.5)+(ZZ-cz)*np.sin(.5); v = -(XX-cx)*np.sin(.5)+(ZZ-cz)*np.cos(.5)
th = np.arctan2(v/115, u/170); rr_ = np.random.default_rng(31)
fth = sum(rr_.normal()*np.sin(k*th+rr_.uniform(0, 6.28))/k**0.6 for k in range(2, 7)); fth = fth/np.abs(fth).max()
r = np.sqrt((u/170)**2+(v/115)**2)/(1+0.30*fth)*(1+0.10*noise(25, 1))
main = 40*np.exp(-r**2*2.2)*(1+0.25*np.tanh(u/50))
side = 18*np.exp(-(((XX-2075)/52)**2+((ZZ-2105)/40)**2))*(1+0.15*noise(10, 12))
sa, ca = np.sin(2.55), np.cos(2.55); su = (XX-cx)*ca+(ZZ-cz)*sa; sv = -(XX-cx)*sa+(ZZ-cz)*ca
ridge = 13*np.exp(-(sv/(20+6*noise(15, 13)))**2)*sstep(su/40)*sstep(1-(su-40)/200)
hill = main + side + ridge + 1.8*noise(6, 2)*sstep((main+side)/10)
hill = np.where(hill < 0.6, 0, hill)*EF
OUTCROP = (noise(4, 11) > 1.35) & (hill > 10)                         # 바위 노두
# ---------------------------------------------------------------- 3. 라: 구멍 둘레를 올려 구멍 쪽으로 기울게(테 Y83 고정)
rh = np.hypot(XX-HX, (ZZ-HZ)/0.9)*(1+0.10*noise(20, 4))
bowl = 4*sstep((rh-34)/80)*sstep(1-(rh-110)/170)*(1+0.2*noise(9, 5))
bowl = np.where(rh < 34, 0, np.clip(bowl, 0, 7))*EF
# ---------------------------------------------------------------- 4. ① 개울(3판: 큰 굽이, 폭 3–9, 머리 = 분홍 샘 넘침)
P = np.array(json.load(open(OUT/'개울점.json', encoding='utf8')), float)
tt = np.linspace(0, 1, 2400); tk = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; tk /= tk[-1]
bx_ = np.interp(tt, tk, P[:, 0]); bz_ = np.interp(tt, tk, P[:, 1])
tgx, tgz = np.gradient(nd.gaussian_filter1d(bx_, 20)), np.gradient(nd.gaussian_filter1d(bz_, 20)); tn = np.hypot(tgx, tgz)+1e-9
nxv, nzv = -tgz/tn, tgx/tn
def n1(seed, sig):
    a = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(len(tt)), sig); return a/a.std()
wig = sstep(tt/0.04)*sstep((1-tt)/0.05)
off = 9*wig*n1(41, 55)
px = bx_+off*nxv; pz = bz_+off*nzv
iz_, ix_ = np.round(pz-BZ0).astype(int).clip(0, SZ-1), np.round(px-BX0).astype(int).clip(0, SX-1)
gpath = nd.gaussian_filter1d(Gs[iz_, ix_], 5)
fl = np.minimum(np.minimum.accumulate(gpath)-2, np.linspace(94, 76, len(tt)))
fl = np.floor(np.maximum(np.minimum.accumulate(fl), 76)).astype(int)
Gmin9 = nd.minimum_filter(G, 11); onroad = PROTR[iz_, ix_]
capr = np.where(onroad, Gmin9[iz_, ix_]-2, 999).astype(float)
for i_ in range(len(capr)-2, -1, -1): capr[i_] = min(capr[i_], capr[i_+1]+0.12)   # 길 앞 10여 칸에 걸쳐 미리 내림(입구 턱 없게)
fl = np.minimum(fl, np.floor(capr).astype(int)); fl = np.minimum.accumulate(fl)   # 길 밑은 길보다 2칸↓(물 위 틈 1칸)
wd = np.clip(5.5+2.2*n1(42, 45), 3, 9)*sstep(tt/0.03)*sstep((1-tt)/0.04) + 3*(1-sstep(tt/0.03)*sstep((1-tt)/0.04))
wd = np.where(tt > 0.985, 3, wd)
gw = np.interp(tt, [0, .3, .7, .95, 1], [10, 18, 26, 14, 8]) + wd
M = np.zeros(G.shape, bool); M[iz_, ix_] = True
dist, (niz, nix) = nd.distance_transform_edt(~M, return_indices=True)
TI = np.full(G.shape, -1); TI[iz_, ix_] = np.arange(len(tt)); ti = TI[niz, nix]
FL = fl[ti]; WD = wd[ti]; GW = gw[ti]
slope = 0.55+0.18*noise(7, 3)
carve = FL + 1 + np.maximum(0, dist-WD/2)*slope*np.clip(1.6-0.6*dist/GW, 0.8, 1.6)
HOLE = (np.hypot(XX-HX, ZZ-HZ) < 26) & (G < 82)
CH = (dist <= WD/2) & ~HOLE
BANK = (dist > WD/2) & (dist <= WD/2+1.6) & ~HOLE
ZONE = (dist <= np.maximum(GW*1.6, 50)) & ~HOLE                       # 골 벽은 옛 비탈과 만날 때까지(깎기는 carve<땅인 곳만)
PROTA = nd.binary_dilation(ART | SPIKE, np.ones((9, 9), bool)) | (RIM & ~HOLE)
PROTA &= ~(OPEN & (CH | BANK))                                        # 테 홈·샘 넘침은 물길·둑 칸만 연다
PROT = PROTA | PROTR
TUN = CH & PROTR & ~PROTA                                              # 길 밑 물길
WL = np.where(CH, FL+1, -999); WLmax = nd.maximum_filter(WL, size=7)
GRAVB = BANK & (noise(3, 21) > 1.3)                                    # 둑 자갈은 무리로만
# ---------------------------------------------------------------- 5. 새 지면 높이
fadeP = sstep(nd.distance_transform_edt(~PROT)/10)
NEW = G + np.round((hill + bowl)*fadeP).astype(int)
CHZ = np.ones(G.shape, bool)
NEW = np.where((hill+bowl > 0.6), np.maximum(np.round(nd.gaussian_filter(NEW.astype(float), 1.2)).astype(int), G), NEW)
ZMAX = np.maximum(GW*1.6, 50); zfade = sstep((ZMAX-dist)/18)                 # 골 가장자리 18칸에서 깎기 0으로
cut_t = np.floor(G + (np.minimum(carve, NEW) - G)*fadeP*np.where(CH | BANK, 1, zfade)).astype(int)
cut_t = np.where(CH | BANK, cut_t, np.maximum(cut_t, G - np.floor(np.maximum(0, ZMAX-dist)*0.8).astype(int)))   # 골 가장자리에서 안쪽으로 칸당 0.8 넘게 깊어지지 않게
NEW = np.where(ZONE & ~PROT, np.minimum(NEW, cut_t), NEW)
def impose(N):
    N = np.where(CH & ~PROT, FL, N)
    N = np.where(BANK & ~PROT, np.maximum(N, np.maximum(FL+1, WLmax)), N)
    N = np.where(PROT | HOLE | ~CHZ, G, N)
    return N
NEW = impose(NEW)
CHZ = nd.binary_dilation((NEW != G) | CH | BANK, np.ones((7, 7), bool))     # 실제로 바뀌는 구역(다듬기·턱 풀기는 여기만)
NEW = impose(np.where(CHZ, np.round(nd.gaussian_filter(NEW.astype(float), 0.7)).astype(int), NEW))
# 턱 풀기: 바뀌는 구역의 자유 칸은 이웃과 2칸 넘게 차이 나지 않게(물길·둑·보호·구멍은 고정)
FREE = CHZ & ~(CH | BANK | PROT | HOLE)
lim = 2
for _ in range(40):
    mx = nd.maximum_filter(NEW, 3); mn = nd.minimum_filter(NEW, 3)
    lo, hi = mx-lim, mn+lim
    NEW = np.where(FREE, np.where(lo <= hi, np.clip(NEW, lo, hi), (lo+hi)//2), NEW)
NEW = impose(NEW)
WATER = CH & ~PROTA
CHG = (NEW != G) | WATER
MATN = noise(2.5, 77); CDN = noise(3, 78)                              # 재질 무리(바둑판 안 되게)
NEARW = (dist <= GW+4) | (np.hypot(XX-HX, ZZ-HZ) < 45)                  # 물가·구멍 둘레는 2칸 턱부터 옆면 돌
FACEZ = nd.binary_dilation(CHG, np.ones((5, 5), bool)) & ~nd.binary_dilation(HOLE, np.ones((3, 3), bool)) & ~nd.binary_dilation(ART, np.ones((3, 3), bool))
# ---------------------------------------------------------------- 6. 구멍 끝 돌 홈·폭포·바닥 못(칸 목록)
EXTRA = {}
TY = 76                                         # 돌 홈 바닥(개울 끝 바닥과 같음)
for x in range(3213, 3220):                     # 돌 홈: 바닥 TY, 물 TY+1, 양옆 턱 TY+1, 홈 위 TY+2..TY+7 비움
    for z in range(HZ-2, HZ+3):
        EXTRA[(x, TY, z)] = 'mossy_cobblestone' if (x+z) % 3 else 'cobblestone'
        EXTRA[(x, TY+1, z)] = 'water' if abs(z-HZ) <= 1 else 'mossy_cobblestone'
        for y in range(TY+2, TY+8): EXTRA[(x, y, z)] = 'air'
    for y in range(TY-2, TY):
        if x <= 3216-(TY-1-y)*2:
            for z in range(HZ-2, HZ+3): EXTRA[(x, y, z)] = 'cobblestone' if (x*7+z+y) % 4 else 'mossy_cobblestone'
for z in range(HZ-1, HZ+2):                     # 떨어지는 물 x3220
    for y in range(26, TY+2): EXTRA[(3220, y, z)] = 'water_fall'
for x in range(3218, 3223):                     # 바닥 못 서쪽 자락(떨어지는 물이 물에 닿게)
    for z in range(HZ-2, HZ+3): EXTRA[(x, 25, z)] = 'water'
for z in range(1872, 1875):                     # 분홍 샘 동쪽 테를 열어 넘치게(물 높이 Y96–97 = 샘 물과 같음)
    for x in (2514, 2515):
        EXTRA[(x, 96, z)] = 'water'; EXTRA[(x, 97, z)] = 'water'
EXTRA = {k: v for k, v in EXTRA.items() if v != 'keep'}
# ---------------------------------------------------------------- 7. 검사 수치
cross_art = int((CH & PROTA).sum()); tun = TUN.sum()
tun_room = (G-FL)[TUN]
# 물 새는 곳: 물 칸 이웃(물 아님)의 새 높이 < 그 물 높이
leak = 0
for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    nb = np.roll(np.roll(WATER, dz_, 0), dx_, 1); nwl = np.roll(np.roll(np.where(WATER, FL+1, -999), dz_, 0), dx_, 1)
    hz_ = np.where(PROT, G, NEW)
    leak += int((nb & ~WATER & ~HOLE & (hz_ < nwl) & ~NOTCH).sum())
st = dict(바뀐열=int(CHG.sum()), 언덕열=int(((hill > 0.6) & (NEW > G)).sum()), 언덕최고=int((NEW-G)[hill > 0.6].max()), 언덕꼭대기Y=int(NEW[hill > 0.6].max()),
          둘레올림열=int(((bowl > 0.6) & (NEW > G)).sum()), 골깎은열=int((NEW < G).sum()), 깎은최대=int((G-NEW).max()), 물칸=int(WATER.sum()), 굴칸=int(tun),
          굴_땅높이빼기바닥_최소=int(tun_room.min()) if tun else None, 개울바닥=[int(fl[0]), int(fl[-1])], 물길_인공4칸안=cross_art, 물샘=leak,
          나무열_메움=int((TREE & (NEW > G)).sum()), 나무열_깎음=int((TREE & (NEW < G)).sum()), 끝돌홈칸=len(EXTRA))
dz = np.abs(np.diff(NEW, axis=0)); dx = np.abs(np.diff(NEW, axis=1))
chg2z = CHG[1:] | CHG[:-1]; chg2x = CHG[:, 1:] | CHG[:, :-1]
st['바뀐곳_이웃높이차'] = dict(sorted(collections.Counter(np.r_[dz[chg2z], dx[chg2x]].clip(0, 6).tolist()).items()))
st['바뀐곳_이웃높이차_원래'] = dict(sorted(collections.Counter(np.r_[np.abs(np.diff(G, axis=0))[chg2z], np.abs(np.diff(G, axis=1))[chg2x]].clip(0, 6).tolist()).items()))
print(json.dumps(st, ensure_ascii=False))
if cross_art:
    lab, n = nd.label(CH & PROTA)
    for s in nd.find_objects(lab): print('  물길-인공', s[1].start+BX0, s[0].start+BZ0, s[1].stop+BX0, s[0].stop+BZ0)
np.savez_compressed(OUT/'설계.npz', G=G, NEW=NEW, WATER=WATER, CH=CH, BANK=BANK, FL=FL, TUN=TUN, hill=hill, bowl=bowl, ART=ART, ROAD=ROAD, TREE=TREE, origin=np.array([BX0, BZ0]))
json.dump(st, open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# ---------------------------------------------------------------- 8. 블록 얹기
def build(V, X0, Z0, x0, z0, sx, sz):
    V0b = V.copy()
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    S = lambda s, **k: io.REG.get('minecraft:'+s, **k)
    GR = S('grass_block', snowy='false'); DI = S('dirt'); ST = S('stone'); AN = S('andesite'); CD = S('coarse_dirt'); GV = S('gravel'); SA = S('sand'); CL = S('clay'); TU = S('tuff')
    WS_ = S('water', level='0'); WF = S('water', level='8'); SG = S('short_grass'); AIR = io.AIR
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    n = collections.Counter()
    H_, Zn, Xn = V.shape
    # 지역 지면(V 좌표) · 바뀔 높이
    natV = nat[V]; gyV = 383-np.argmax(natV[::-1], 0)
    dlt = np.zeros((Zn, Xn), int)
    zs, xs = np.arange(Z0, Z0+Zn), np.arange(X0, X0+Xn)
    inz = (zs >= BZ0) & (zs < BZ1); inx = (xs >= BX0) & (xs < BX1)
    zi_, xi_ = np.ix_(np.nonzero(inz)[0], np.nonzero(inx)[0])
    dlt[zi_, xi_] = (NEW-G)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    # 나무 옮기기: 땅 바로 위 줄기 = 밑동, 나무 부품 칸은 가장 가까운 밑동(7칸 안)을 따라 같은 만큼 오르내림. 밑동이 이 타일 안쪽인 것만.
    tpV = tp[V]; logV = log[V]
    base = np.take_along_axis(logV, np.clip(gyV+1, 0, 383)[None], 0)[0]
    core = np.zeros((Zn, Xn), bool); core[z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx] = True
    dd, (oz, ox) = nd.distance_transform_edt(~base, return_indices=True)
    own_d = np.where(dd <= 7, dlt[oz, ox], 0); own_core = core[oz, ox] & (dd <= 7)
    wv = np.zeros((Zn, Xn), bool); wv[zi_, xi_] = (WATER | CH)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    own_w = wv[oz, ox] & (dd <= 7)                         # 밑동이 물길 칸인 나무 → 수관까지 모두 걷음
    mv2 = own_core & ((own_d != 0) | own_w)
    MV = tpV & mv2[None] & (np.arange(384)[:, None, None] > gyV[None])
    mv_cells = np.nonzero(MV); mv_ids = V[mv_cells]; mv_d = own_d[mv_cells[1], mv_cells[2]]; mv_w = own_w[mv_cells[1], mv_cells[2]]
    n['개울속나무칸걷음'] += int(mv_w.sum())
    V[mv_cells] = AIR; n['나무칸옮김대상'] += len(mv_ids)
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi; X, Z = x0+xi, z0+zi
            g, nw = int(G[gz, gx]), int(NEW[gz, gx]); w = bool(WATER[gz, gx]); tun_ = bool(TUN[gz, gx])
            if nw == g and not w: continue
            col = V[:, Z-Z0, X-X0]
            h = (X*73856093 ^ Z*19349663) & 0xffffffff; h = ((h ^ (h >> 15))*2246822519) & 0xffffffff; h = (h ^ (h >> 13)) >> 8
            mt = MATN[gz, gx]; ROCK = ST if mt < 0.35 else AN if mt < 1.0 else TU; cdq = CDN[gz, gx] > 0.6
            if tun_:                           # 길 밑 물길(땅 높이가 낮아 1칸 틈): 물 FL+1, 빈칸 FL+2..G-1(최대 2칸), 천장 돌(길 윗면은 그대로)
                f_ = int(FL[gz, gx])
                col[f_+64] = GV if h % 3 else SA; col[f_+1+64] = WS_
                for y in range(f_+2, min(f_+4, g)): col[y+64] = AIR
                top = min(f_+4, g)
                if top < g and (not nat[col[top+64]] or nm[col[top+64]] in ('sand', 'gravel', 'red_sand')): col[top+64] = ST
                if nm[col[g+64]] in ('sand', 'gravel', 'red_sand'): n['굴_천장모래경고'] += 1
                n['굴'] += 1; V[:, Z-Z0, X-X0] = col; continue
            steep = max(abs(int(NEW[min(gz+1, SZ-1), gx])-int(NEW[max(gz-1, 0), gx])), abs(int(NEW[gz, min(gx+1, SX-1)])-int(NEW[gz, max(gx-1, 0)])))
            if nw > g:            # 메움
                for y in range(g+1, nw+1):
                    dd_ = nw-y
                    if dd_ <= 1 and OUTCROP[gz, gx]: b = ROCK
                    elif dd_ == 0: b = GR if steep <= 2 else ROCK if steep >= 4 else (CD if cdq else GR)
                    elif dd_ <= 3: b = DI if steep < 4 else ROCK
                    else: b = ROCK if mt > 1.0 else ST
                    col[y+64] = b
                if nm[col[g+64]] == 'grass_block': col[g+64] = DI
                n['메움칸'] += nw-g
            elif nw < g:          # 깎음: 옛 땅과 그 위 풀만 걷음(남의 나무 가지는 그대로)
                for y in range(nw+1, g+3):
                    if soft[col[y+64]] or nat[col[y+64]] or (OPEN[gz, gx] and w and art[col[y+64]]):
                        if col[y+64] != AIR: col[y+64] = AIR; n['깎음칸'] += 1
                if w or BANK[gz, gx]:
                    b = (GV if h % 5 < 2 else SA if h % 5 < 4 else CL) if w else (GV if GRAVB[gz, gx] else GR if steep <= 2 or not cdq else CD)
                else:
                    b = GR if steep <= 2 else (CD if cdq else GR) if steep <= 3 else ROCK
                col[nw+64] = b
                if b in (GR, CD):
                    for k in (1, 2):
                        if not nat[col[nw-k+64]]: break
                        if nm[col[nw-k+64]] in ('stone', 'andesite', 'tuff', 'deepslate', 'granite', 'diorite', 'calcite'): col[nw-k+64] = DI
            if w:
                col[nw+1+64] = WS_; n['물'] += 1
                for y in range(nw+2, nw+5):
                    if col[y+64] != AIR and (soft[col[y+64]] or nat[col[y+64]] or (OPEN[gz, gx] and art[col[y+64]])): col[y+64] = AIR
            if nw > g and nm[col[nw+64]] == 'grass_block' and h % 7 == 0 and col[nw+65] == AIR: col[nw+65] = SG
            V[:, Z-Z0, X-X0] = col
    # 옮긴 나무 다시 놓기(빈칸·풀 자리에만)
    ny = mv_cells[0]+mv_d; ok = (ny >= 0) & (ny < 384) & ~mv_w
    tgt = V[ny[ok], mv_cells[1][ok], mv_cells[2][ok]]
    put = soft[tgt]
    V[ny[ok][put], mv_cells[1][ok][put], mv_cells[2][ok][put]] = mv_ids[ok][put]
    n['나무칸놓음'] += int(put.sum()); n['나무칸못놓음'] += int((~put).sum()+(~ok & ~mv_w).sum())
    # 끝 돌 홈·폭포·바닥 못
    for (x, y, z), s in EXTRA.items():
        if not (x0 <= x < x0+sx and z0 <= z < z0+sz): continue
        V[y+64, z-Z0, x-X0] = {'water': WS_, 'water_fall': WF, 'air': AIR}.get(s) if s in ('water', 'water_fall', 'air') else S(s); n['끝돌홈'] += 1
    # 드러난 옆면 돌로: 이웃보다 3칸↑ 높은 열의 옆면 흙(맨 윗칸 빼고)
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    dirtish = np.array([n in ('dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol') for n in nm])
    natV2 = nat[V]; topV = 383-np.argmax(natV2[::-1], 0)
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi
            if not FACEZ[gz, gx]: continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0; t_ = topV[Zv, Xv]
            lowest = min(topV[Zv+dz_, Xv+dx_] for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if t_-lowest < (2 if NEARW[gz, gx] else 3): continue
            mt = MATN[gz, gx]; RK = ST if mt < 0.35 else AN if mt < 1.0 else TU
            for y in range(lowest+1, t_):
                if dirtish[V[y, Zv, Xv]]: V[y, Zv, Xv] = RK; n['옆면돌'] += 1
    # 뜬 잎·가지(줄기 잃은 나무 부품) 걷기
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    lf = tp[V] & ~log[V]; lg = log[V]; lf0 = tp[V0b] & ~log[V0b]; lg0 = log[V0b]
    lab, k = nd.label(lf | lg, np.ones((3, 3, 3), bool)); lab0, k0 = nd.label(lf0 | lg0, np.ones((3, 3, 3), bool))
    if k:
        sup = ~(tp | soft | wat)                        # 나무 부품을 받치는 단단한 칸
        def grounded(L_, K_, LG_, VV):
            gy_, gz_, gx_ = np.nonzero(LG_); okb = gy_ > 0
            b_ = sup[VV[gy_[okb]-1, gz_[okb], gx_[okb]]]
            g_ = np.zeros(K_+1, bool); g_[np.unique(L_[gy_[okb][b_], gz_[okb][b_], gx_[okb][b_]])] = True; g_[0] = False; return g_
        haslog = grounded(lab, k, lg, V); haslog0 = grounded(lab0, k0, lg0, V0b)
        fl_ = (lf | lg) & ~haslog[lab] & haslog0[lab0]        # 땅에 선 줄기를 잃은 나무 덩어리(가지 원목 포함) 걷음
        n['뜬잎걷음'] += int(fl_.sum()); V[fl_] = AIR
    return n
if MODE == 'plan':
    from PIL import Image, ImageDraw
    def relief(Hh, wet, sl):
        A_, R_, T_ = ART[sl], ROAD[sl], TREE[sl]
        gz_, gx_ = np.gradient(Hh.astype(float)); ls = np.clip(0.8+(-gx_-gz_)*0.18, 0.35, 1.3)
        c = np.zeros(Hh.shape+(3,)); c[:] = [95, 150, 60]; c[A_] = [180, 100, 180]; c[R_] = [150, 120, 70]; c[T_] = c[T_]*0.7
        c = c*ls[..., None]; c[wet] = [50, 100, 220]
        q = np.floor(Hh/5); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); c[e] *= 0.75
        return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
    for nm_, (a, b, c_, d_) in {'언덕': (1700, 1980, 2240, 2380), '개울': (2460, 1820, 3270, 2370)}.items():
        sl = (slice(b-BZ0, d_-BZ0), slice(a-BX0, c_-BX0))
        i0 = relief(G[sl], WAT[sl], sl); i1 = relief(NEW[sl], (WAT | WATER)[sl], sl)
        k = 2 if nm_ == '언덕' else 1
        i0 = i0.resize((i0.width*k, i0.height*k), Image.NEAREST); i1 = i1.resize((i1.width*k, i1.height*k), Image.NEAREST)
        cv = Image.new('RGB', (i0.width*2+10, i0.height+24), (255, 255, 255)); cv.paste(i0, (0, 24)); cv.paste(i1, (i0.width+10, 24))
        dr = ImageDraw.Draw(cv)
        if nm_ == '개울':
            for j, (qx, qz) in enumerate(P): dr.text((i0.width+10+qx-a, 24+qz-b), str(j), fill=(255, 255, 0))
        dr.text((4, 4), f'{nm_} before / after  x{a}-{c_} z{b}-{d_}  (contour 5, purple=art, brown=road, dark=tree)', fill=(0, 0, 0)); cv.save(WS/f'Preview/15-2/가운데들지형_{nm_}_위.png')
    W_, H_ = 1400, 300; im = Image.new('RGB', (W_, H_*2+20), (245, 248, 252)); dr = ImageDraw.Draw(im)
    us = np.linspace(-320, 320, 640); xs_ = (cx+us*np.cos(.5)).astype(int)-BX0; zs_ = (cz+us*np.sin(.5)).astype(int)-BZ0
    def plot(vals0, vals1, oy, lo, hi, ttl, wet=None):
        n_ = len(vals0); q = lambda i, y: (20+i/(n_-1)*(W_-40), oy+H_-20-(y-lo)/(hi-lo)*(H_-40))
        dr.polygon([q(0, lo)]+[q(i, v) for i, v in enumerate(vals0)]+[q(n_-1, lo)], fill=(205, 190, 160)); dr.line([q(i, v) for i, v in enumerate(vals1)], fill=(30, 90, 220), width=3)
        if wet is not None: dr.line([q(i, v) for i, v in enumerate(wet)], fill=(0, 160, 255), width=1)
        dr.text((24, oy+4), ttl, fill=(0, 0, 0))
    plot(G[zs_, xs_], NEW[zs_, xs_], 0, 60, 150, 'hill long axis (beige now, blue new) Y60-150')
    plot(G[iz_, ix_], NEW[iz_, ix_], H_+20, 60, 120, 'along stream Y60-120 (end = big hole rim), light blue = water level', wet=fl+1)
    im.save(WS/'Preview/15-2/가운데들지형_단면.png'); print('그림 끝')
    sys.exit(0)
# ---------------------------------------------------------------- write
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
LOCK = ROOT/'handoff/교신/세계잠금.md'; tag = '가운데들지형'
regs = sorted({(x >> 9, z >> 9) for (x0, z0) in tiles() for x in (x0-16, min(x0+T, BX1)+16) for z in (z0-16, min(z0+T, BZ1)+16)})
bk = WS/f'백업/15-2/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
for a, b in regs:
    f = L.AR/f'r.{a}.{b}.mca'
    if f.exists() and not (bk/f.name).exists(): shutil.copy2(f, bk/f.name)
LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 15-2 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
tot = collections.Counter(); bad = 0
try:
    for (x0, z0) in tiles():
        sx, sz = min(x0+T, BX1)-x0, min(z0+T, BZ1)-z0
        has_extra = any(x0 <= x < x0+sx and z0 <= z < z0+sz for (x, y, z) in EXTRA)
        if not CHG[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx].any() and not has_extra: continue
        V, (X0, Z0) = L.read_box(x0-10, z0-10, x0+sx+9, z0+sz+9); V0 = V.copy()
        tot += build(V, X0, Z0, x0, z0, sx, sz)
        L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        V2, _ = L.read_box(x0-10, z0-10, x0+sx+9, z0+sz+9)
        bad += int((V2 != V).sum()); print('씀', x0, z0, dict(tot), bad, flush=True)
finally:
    LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
res = dict(st, 쓴칸=dict(tot), 다시읽기불일치=bad, 백업=str(bk), 리전=[f'r.{a}.{b}.mca' for a, b in regs])
json.dump(res, open(WS/'QA/15-2/가운데들지형_write.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
