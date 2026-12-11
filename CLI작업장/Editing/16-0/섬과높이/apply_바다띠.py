# 16-0 섬과높이: 경계를 넓힐 때(안1·안3) 지금 맵 밖 띠를 바다로 채운다. 섬 옮기기(apply_섬옮기기.py)보다 먼저 돌린다.
# 사용: python -I -X utf8 apply_바다띠.py 보기|쓰기 <서쪽 x> <남쪽 z 끝> [--세계 <overworld 폴더>]
#   예) 안1: 보기 -512 6512   → 띠 = x −512..−1 (z 0..6511) + z 6000..6511 (x −512..5999)
# 하는 일: 띠 안의 청크를 모두 바다 기둥으로 만든다(없으면 새로, 바닐라로 생긴 청크는 갈아엎음).
#   바닥 = 맵 가장자리(안쪽 16칸) 바다 바닥을 부드럽게 늘인 높이에서 바깥 256칸에 걸쳐 Y30 쪽으로 내려감(+잔물결 ±2), 모래·자갈, 물 Y62까지.
#   바이옴 = 가장 가까운 맵 가장자리 칸의 바다 바이옴(바다가 아니면 ocean). 갈아엎는 청크의 엔티티는 뺀다.
#   있던 청크는 칸마다 '전 블록'을 저장해 쓰는 순간 다르면 그 칸을 건너뛴다. 보기 때 없던 청크가 쓸 때 생겼으면 그 청크는 통째로 건너뛴다.
import sys, os, json, time, shutil, subprocess, struct, zlib, collections, copy
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing'/'12-2'))
import b31_io as io
argv = sys.argv[1:]
WORLD = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld')); TEST = False
if '--세계' in argv:
    i = argv.index('--세계'); WORLD = Path(argv[i+1]); TEST = True; del argv[i:i+2]
MODE, WX0, SZ1 = argv[0], int(argv[1]), int(argv[2])
assert MODE in ('보기', '쓰기') and WX0 <= 0 and WX0 % 16 == 0 and SZ1 >= 6000 and SZ1 % 16 == 0
TAG = f'16-0_섬과높이_바다띠_{WX0}_{SZ1}'+('_시험' if TEST else '')
REGD, ENTD = WORLD/'region', WORLD/'entities'
SEA = 62; MAPW = 6000
def log(*a): print(*a, flush=True)
# ---------------------------------------------------------------- 띠 청크
chunks = set()
for cx in range(WX0 >> 4, 0):
    for cz in range(0, SZ1 >> 4): chunks.add((cx, cz))
for cx in range(WX0 >> 4, (MAPW+15) >> 4):
    for cz in range(MAPW >> 4, SZ1 >> 4): chunks.add((cx, cz))
# 6000 은 16의 배수가 아님(375×16=6000) → z 6000..6015 청크(375)부터. x 5999 는 청크 374 안. 맵 안 칸(z<6000, x≥0)은 띠에 없음.
chunks = sorted(chunks)
# ---------------------------------------------------------------- 바닥 높이·바이옴(판독_전체 에서 가장자리 값)
D = np.load(HERE/'판독_전체.npz'); X0, Z0 = int(D['box'][0]), int(D['box'][1]); G = D['ground']; F = D['fluid']; BI = D['biome']; BN = [str(s) for s in D['biomes']]
def edge_profile(line_g, line_f):
    g = np.where(line_f > line_g, line_g, np.minimum(line_g, SEA-4)).astype(np.float32)   # 물 밑 바닥(땅이면 58로 깎아 봄)
    return nd.gaussian_filter1d(np.minimum(g, SEA-4), 24)
west_g = G[0-Z0:MAPW-Z0, 0-X0:16-X0].mean(1); west_f = F[0-Z0:MAPW-Z0, 0-X0:16-X0].max(1)
south_g = G[MAPW-16-Z0:MAPW-Z0, 0-X0:MAPW-X0].mean(0); south_f = F[MAPW-16-Z0:MAPW-Z0, 0-X0:MAPW-X0].max(0)
WE = edge_profile(west_g, west_f); SE = edge_profile(south_g, south_f)
def edge_bio(z_or_x, west):
    a = BI[z_or_x-Z0, 0-X0] if west else BI[MAPW-1-Z0, z_or_x-X0]
    n = BN[a] if a >= 0 else 'minecraft:ocean'
    return n if 'ocean' in n else 'minecraft:ocean'
rng = np.random.default_rng(1601)
def floor_of(xs, zs):
    """세계 좌표 배열 → 바닥 Y(정수), 바이옴 이름"""
    xc = np.clip(xs, 0, MAPW-1); zc = np.clip(zs, 0, MAPW-1)
    dx = np.maximum(0, -xs); dz = np.maximum(0, zs-(MAPW-1)); d = np.hypot(dx, dz)
    # 가까운 가장자리: 서쪽 거리 dx, 남쪽 거리 dz → 둘 다면 거리 비율로 섞음
    ew = WE[zc]; es = SE[xc]
    wt = np.where((dx > 0) & (dz > 0), dz/(dx+dz+1e-6), np.where(dx > 0, 0.0, 1.0))
    e = ew*(1-wt)+es*wt
    w = np.clip(d/256, 0, 1); w = w*w*(3-2*w)
    return e*(1-w)+30*w
# 잔물결: 띠 전체에 한 번(1칸 해상도로 만들면 너무 큼 → 4칸 격자에서 만들어 늘림)
NZ_X0, NZ_Z0 = WX0, 0; nzw, nzh = (MAPW-WX0)//4+8, SZ1//4+8
NZ = nd.gaussian_filter(rng.standard_normal((nzh, nzw)), 3); NZ *= 2.0/max(float(NZ.std()), 1e-6)
def noise_of(xs, zs): return NZ[np.clip((zs-NZ_Z0)//4, 0, nzh-1), np.clip((xs-NZ_X0)//4, 0, nzw-1)]
# ---------------------------------------------------------------- 블록
AIR = io.AIR; WATER = io.REG.get('water', level=0); STONE = io.REG.get('stone'); BED = io.REG.get('bedrock'); DEEP = io.REG.get('deepslate', axis='y')
SAND = io.REG.get('sand'); GRAV = io.REG.get('gravel')
yy = np.arange(384)[:, None, None]
def chunk_vol(cx, cz):
    lx, lz = np.meshgrid(np.arange(16), np.arange(16)); xs = cx*16+lx; zs = cz*16+lz
    h = np.clip(np.round(floor_of(xs, zs)+noise_of(xs, zs)), -40, SEA-4).astype(np.int32)+64   # 인덱스
    mat = np.where(noise_of(xs+7, zs+3) > 0.7, GRAV, SAND)
    v = np.full((384, 16, 16), AIR, np.int32)
    v[:SEA+65] = WATER                                           # Y62 까지 물(인덱스 126)
    v = np.where(yy <= h[None], np.where(yy > h[None]-4, mat[None], STONE), v)
    v[1:64] = np.where(v[1:64] == STONE, DEEP, v[1:64]); v[0] = BED
    bio = [edge_bio(int(np.clip(cz*16+bz*4, 0, MAPW-1)), True) if cx < 0 and cz*16 < MAPW else edge_bio(int(np.clip(cx*16+bx*4, 0, MAPW-1)), False)
           for bz in range(4) for bx in range(4)]
    return v, h, bio
# ---------------------------------------------------------------- 읽기
_raw = {}
def region_raw(kind, rx, rz):
    key = (kind, rx, rz)
    if key not in _raw:
        p = (REGD if kind == 'region' else ENTD)/f'r.{rx}.{rz}.mca'
        _raw[key] = p.read_bytes() if p.exists() and p.stat().st_size >= 8192 else None
    return _raw[key]
def payload(kind, cx, cz):
    raw = region_raw(kind, cx >> 5, cz >> 5)
    return io.payload(raw, (cz & 31)*32+(cx & 31)) if raw else None
PLAN_J = HERE/f'계획_{TAG}.json'; PLAN_B = HERE/f'계획_{TAG}.bin'
def make_plan():
    t0 = time.time(); exist = []; land_cols = 0; ent_n = collections.Counter(); blob = open(PLAN_B, 'wb'); off = 0; idx = {}
    names = collections.Counter(); hs = []
    for cx, cz in chunks:
        pl = payload('region', cx, cz)
        if pl:
            _, root = io.parse(pl); v = io.chunk_volume(root).astype(np.int32)
            b = zlib.compress(v.tobytes(), 6); blob.write(b); idx[f'{cx},{cz}'] = [off, len(b)]; off += len(b); exist.append((cx, cz))
            top = v[127:] != AIR; land_cols += int(top.any(0).sum())
            e =payload('entities', cx, cz)
            if e:
                _, er = io.parse(e)
                for en in er.get('Entities', (9, (10, [])))[1][1]: ent_n[en['id'][1]] += 1
        if (cx+cz) % 37 == 0: hs.append(chunk_vol(cx, cz)[1].ravel()-64)
    blob.close()
    hs = np.concatenate(hs) if hs else np.zeros(1)
    regs = sorted({(cx >> 5, cz >> 5) for cx, cz in chunks})
    reg_info = [dict(파일=f'r.{a}.{b}.mca', 있음=(REGD/f'r.{a}.{b}.mca').exists(), 띠청크=sum(1 for c in chunks if (c[0] >> 5, c[1] >> 5) == (a, b))) for a, b in regs]
    S = dict(태그=TAG, 띠=dict(서쪽=f'x {WX0}..-1, z 0..{SZ1-1}', 남쪽=f'z {MAPW}..{SZ1-1}, x {WX0}..{MAPW-1}'), 청크=len(chunks), 새로만들청크=len(chunks)-len(exist), 갈아엎을청크=len(exist),
             갈아엎을청크_Y63위블록있는기둥=land_cols, 빼낼엔티티=dict(ent_n), 바닥높이_표본=dict(최저=float(hs.min()), 중앙=float(np.median(hs)), 최고=float(hs.max())),
             리전=reg_info, 새리전파일=sum(1 for r in reg_info if not r['있음']), 계산초=round(time.time()-t0, 1))
    json.dump(dict(summary=S, chunks=[list(c) for c in chunks], exist=[list(c) for c in exist], index=idx, keys=list(io.REG.keys)), open(PLAN_J, 'w', encoding='utf8'), ensure_ascii=False)
    json.dump(S, open(HERE/f'보기_{TAG}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return S
# ---------------------------------------------------------------- 쓰기
def write_region_any(path, raw, patches):
    data = bytearray(8192); data[4096:8192] = (raw[4096:8192] if raw else bytes(4096))
    ts = struct.pack('>I', int(time.time()))
    for i in range(1024):
        oldloc = int.from_bytes(raw[i*4:i*4+4], 'big') if raw else 0
        if i in patches:
            comp = zlib.compress(patches[i], 6); rec = struct.pack('>IB', 1+len(comp), 2)+comp; rec += bytes(-len(rec) % 4096)
            data[4096+i*4:4096+i*4+4] = ts
        elif oldloc:
            start = (oldloc >> 8)*4096; rec = raw[start:start+(oldloc & 255)*4096]
        else: continue
        assert len(rec)//4096 < 256
        data[i*4:i*4+4] = struct.pack('>I', (len(data)//4096 << 8)+len(rec)//4096); data.extend(rec)
    tmp = path.with_suffix('.b31tmp'); tmp.write_bytes(bytes(data)); check = tmp.read_bytes()
    for i in range(1024):
        if i in patches: assert io.payload(check, i) == patches[i], ('검증 실패', path.name, i)
        elif raw and int.from_bytes(raw[i*4:i*4+4], 'big'): assert io.payload(check, i) == io.payload(raw, i), ('원본 청크 불일치', path.name, i)
    tmp.replace(path)
def new_root(template, cx, cz):
    name, root = io.parse(template); root = copy.deepcopy(root)
    keep = {k: root[k] for k in ('DataVersion', 'Status', 'yPos', 'LastUpdate') if k in root}
    root = dict(keep); root['xPos'] = (3, struct.pack('>i', cx)); root['zPos'] = (3, struct.pack('>i', cz)); root['Status'] = (8, 'minecraft:full')
    if 'yPos' not in root: root['yPos'] = (3, struct.pack('>i', -4))
    root['InhabitedTime'] = (4, struct.pack('>q', 0))
    root['sections'] = (9, (10, [{'Y': (1, struct.pack('>b', n-4)), 'block_states': (10, {'palette': (9, (10, [io.REG.to_nbt(AIR)]))}),
                                  'biomes': (10, {'palette': (9, (8, ['minecraft:ocean']))})} for n in range(24)]))
    root['block_entities'] = (9, (10, [])); root['block_ticks'] = (9, (10, [])); root['fluid_ticks'] = (9, (10, []))
    root['structures'] = (10, {'starts': (10, {}), 'References': (10, {})}); root['Heightmaps'] = (10, {}); root['isLightOn'] = (1, b'\x00')
    return name, root
def apply_plan():
    plan = json.load(open(PLAN_J, encoding='utf8')); S = plan['summary']
    keymap = np.array([io.REG.get(k.split('[')[0], **(dict(kv.split('=') for kv in k[k.index('[')+1:-1].split(',')) if '[' in k else {})) for k in plan['keys']], np.int32)
    blob = PLAN_B.read_bytes(); exist = {tuple(c) for c in plan['exist']}
    if not TEST:
        if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
        LOCK = ROOT/'handoff/교신/세계잠금.md'
        if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
        bk = WS/f'백업/16-0/{TAG}_전'
    else: bk = WORLD.parent/f'백업_{TAG}_전'
    byreg = collections.defaultdict(list)
    for c in plan['chunks']: byreg[(c[0] >> 5, c[1] >> 5)].append(tuple(c))
    made = []
    for kind in ('region', 'entities'):
        d = bk/kind; d.mkdir(parents=True, exist_ok=True)
        for rx, rz in byreg:
            f_ = (REGD if kind == 'region' else ENTD)/f'r.{rx}.{rz}.mca'
            if f_.exists() and not (d/f_.name).exists(): shutil.copy2(f_, d/f_.name)
            if not f_.exists() and kind == 'region': made.append(f_.name)
    if not TEST: LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | 16-0 섬과높이 | {time.strftime("%m-%d %H:%M")} | {TAG} |\n', encoding='utf8')
    stat = collections.Counter(); template = None
    # 틀 청크: 맵 서쪽 가장자리 바다 청크 하나
    for cz in range(150, 250):
        template = payload('region', 0, cz)
        if template: break
    assert template, '틀 청크 없음'
    try:
        written = {}
        for (rx, rz), lst in sorted(byreg.items()):
            f_ = REGD/f'r.{rx}.{rz}.mca'; raw = f_.read_bytes() if f_.exists() and f_.stat().st_size >= 8192 else None
            patches = {}
            for cx, cz in lst:
                i = (cz & 31)*32+(cx & 31); pl = io.payload(raw, i) if raw else None
                aft, h, bio = chunk_vol(cx, cz)
                if (cx, cz) in exist:
                    if not pl: stat['보기때있던청크가없어짐(건너뜀)'] += 1; continue
                    o, n = plan['index'][f'{cx},{cz}']; bef = keymap[np.frombuffer(zlib.decompress(blob[o:o+n]), np.int32).reshape(384, 16, 16)]
                    name, root = io.parse(pl); cur = io.chunk_volume(root)
                    want = aft != bef; skip = want & (cur != bef); new = np.where(want & ~skip, aft, cur)
                    stat['건너뜀(전 블록 다름)'] += int(skip.sum()); stat['갈아엎은 청크'] += 1
                    root2 = new_root(template, cx, cz)[1]
                    for k in ('DataVersion', 'LastUpdate', 'yPos'):
                        if k in root: root2[k] = root[k]
                    if root.get('Status', (8, ''))[1] != 'minecraft:full': stat['덜 생성된 청크(full 로 바꿈)'] += 1
                    root2['Status'] = (8, 'minecraft:full')      # 덜 만들어진(proto) 청크를 남기면 게임이 그 위에 바닐라 지형을 마저 만든다
                    root = root2
                else:
                    if pl: stat['보기때없던청크가생김(건너뜀)'] += 1; continue
                    name, root = new_root(template, cx, cz); new = aft; want = np.ones_like(aft, bool); skip = np.zeros_like(want); stat['새 청크'] += 1
                b64 = np.array([io.BIO.get(bio[((c >> 2) & 3)*4+(c & 3)]) for c in range(64)], np.int32)   # 칸 순서 (y<<4)|(z<<2)|x
                bnbt = io.pack_biomes(b64)
                for s in root['sections'][1][1]:
                    n_ = struct.unpack('>b', s['Y'][1])[0]+4
                    s['block_states'] = (10, io.pack_states(new[n_*16:n_*16+16].reshape(4096)))
                    s['biomes'] = (10, copy.deepcopy(bnbt))
                na = new != AIR; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
                root['Heightmaps'] = (10, {'WORLD_SURFACE': (12, io.pack_heightmap(t_))})
                patches[i] = io.serialize(name, root); written[(cx, cz)] = (new, want & ~skip, aft)
                stat['계획칸'] += int(want.sum())
            if patches: write_region_any(f_, raw, patches); stat['쓴 리전'] += 1; stat['쓴 청크'] += len(patches); _raw.pop(('region', rx, rz), None)
        # 갈아엎은 청크의 엔티티 빼기
        for (rx, rz), lst in sorted(byreg.items()):
            f_ = ENTD/f'r.{rx}.{rz}.mca'
            if not f_.exists() or f_.stat().st_size < 8192: continue
            raw = f_.read_bytes(); patches = {}
            for cx, cz in lst:
                if (cx, cz) not in exist: continue
                i = (cz & 31)*32+(cx & 31); pl = io.payload(raw, i)
                if not pl: continue
                name, root = io.parse(pl); n0 = len(root.get('Entities', (9, (10, [])))[1][1])
                if n0: root['Entities'] = (9, (10, [])); patches[i] = io.serialize(name, root); stat['뺀 엔티티'] += n0
            if patches: write_region_any(f_, raw, patches); stat['쓴 엔티티 리전'] += 1
        bad = 0
        for (cx, cz), (new, did, aft) in written.items():
            v = io.chunk_volume(io.parse(payload('region', cx, cz))[1]); bad += int((v[did] != aft[did]).sum())
        stat['다시읽기불일치'] = bad
    finally:
        if not TEST: LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {TAG} |' not in l)+'\n', encoding='utf8')
    res = dict(태그=TAG, 계획요약=S, 결과=dict(stat), 백업=str(bk), 새로만든리전파일=made)
    out = (WS/'QA/16-0') if not TEST else HERE; out.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(out/f'{TAG}_write.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    return res
if __name__ == '__main__':
    if MODE == '보기':
        for k, v in make_plan().items(): log(k, ':', json.dumps(v, ensure_ascii=False)[:900])
    else:
        old = json.load(open(HERE/f'보기_{TAG}.json', encoding='utf8')) if (HERE/f'보기_{TAG}.json').exists() else None
        s = make_plan()
        if old and (old['갈아엎을청크'], old['새로만들청크']) != (s['갈아엎을청크'], s['새로만들청크']): log('알림: 보기 때와 계획이 다름')
        log(json.dumps(apply_plan()['결과'], ensure_ascii=False))
