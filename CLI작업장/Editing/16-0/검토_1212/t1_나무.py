# 섬 나무: 실제 정본 사본에서. 줄기 없는 잎(게임 규칙 거리 6), 뜬 나무, 길·문·창·등, 자작, 같은 모양 되풀이
from walk import *
from scipy import ndimage as nd
R = {}
for nm in ('아칼라', '멜레멜레', '포니'):
    cl = cells('섬나무_'+nm); P = np.array([(c['x'], c['y'], c['z']) for c in cl]); lo, hi = P.min(0), P.max(0); X0, Z0, X1, Z1 = lo[0]-20, lo[2]-20, hi[0]+20, hi[2]+20
    V, (X0, Z0) = box(SNAP, X0, Z0, X1, Z1); y0 = 50; U = V[y0+64:160+64]; r = {}
    isL = lut(lambda n: n.endswith('_leaves')); isW = lut(lambda n: n.endswith(('_log', '_wood', '_stem', '_hyphae'))); birch = lut(lambda n: 'birch' in n)
    per = np.array([p.get('persistent') == 'true' for p in io.REG.props]); wl = np.array([p.get('waterlogged') == 'true' for p in io.REG.props])
    new = np.zeros(U.shape, bool); cnt = collections.Counter(); bc = collections.Counter()
    for c in cl: new[c['y']-y0, c['z']-Z0, c['x']-X0] = True; cnt[c['후'].split(':')[1].split('[')[0]] += 1; bc[c['전'].split(':')[1].split('[')[0]] += 1
    r['후'] = dict(cnt.most_common(30)); r['전'] = dict(bc.most_common(30))
    Lf, Wd = isL[U], isW[U]; NL = new & Lf
    r['새 잎'] = int(NL.sum()); r['새 잎 persistent=false'] = int((NL & ~per[U]).sum()); r['자작(새)'] = int((birch[U] & new).sum()); r['자작(상자 전체)'] = int(birch[U].sum())
    # 잎 거리(6이웃, 잎을 지나 원목까지)
    cr = nd.generate_binary_structure(3, 1); dist = np.where(Wd, 0, 99); f = Wd.copy()
    for k in range(1, 7): g = nd.binary_dilation(f, cr) & (Lf | Wd) & ~f; dist[g] = k; f |= g
    far = NL & (dist > 6); r['원목에서 6칸보다 먼 새 잎(persistent라 안 사라짐)'] = int(far.sum())
    r['사라질 잎(persistent=false·먼 것, 새것)'] = int((far & ~per[U]).sum())
    r['상자 안 사라질 잎(원래 것 포함)'] = int((Lf & ~per[U] & (dist > 6)).sum())
    # 잎 덩어리가 원목에 전혀 안 닿음
    T = Lf | Wd | lut(lambda n: n.endswith(('_fence', 'vine', 'cocoa')) or n == 'mangrove_roots')[U]; s26 = np.ones((3,3,3)); lab, n = nd.label(T & (new | Lf | Wd), cr)
    has = np.zeros(n+1, bool); has[np.unique(lab[Wd])] = True; has[0] = True; lone = NL & ~has[lab]; l2, n2 = nd.label(lone, cr); r['줄기에 안 이어진 새 잎 칸(6이웃)'] = int(lone.sum()); r['그 덩어리'] = n2
    lab26, n26 = nd.label(T, s26); h26 = np.zeros(n26+1, bool); h26[np.unique(lab26[Wd])] = True; h26[0] = True; r['줄기에 안 이어진 새 잎 칸(모서리까지)'] = int((NL & ~h26[lab26]).sum())
    # 뜬 나무: 새 나무 덩어리(26이웃)의 가장 낮은 원목 밑이 꽉 찬 땅인가
    KD = kinds(U); soil = (KD == 1) & ~Lf & ~Wd; NT = new & T; lt, nt = nd.label(NT, s26); sup = np.zeros(nt+1, bool); below = np.zeros_like(soil); below[1:] = soil[:-1]; sup[np.unique(lt[(Wd & new) & below])] = True
    flo = [k for k in range(1, nt+1) if not sup[k]]; sz = np.bincount(lt.ravel()); r['새 나무 덩어리'] = nt; r['땅에 안 선 덩어리'] = len(flo); r['땅에 안 선 예'] = [[int(sz[k])]+[int(v) for v in (np.argwhere(lt == k)[0][[2, 0, 1]]+[X0, y0, Z0])] for k in flo[:10]]
    # 밑동: 새 원목 중 밑이 땅인 2D 자리 묶음 = 그루 / 흔들리는 밑(밑동 이웃이 빈칸)
    foot = Wd & new & below; f2 = foot.any(0); lf, nf = nd.label(f2, np.ones((3,3))); r['밑동 묶음'] = nf
    # 공중에 걸친 밑동: 밑동 층 원목 가운데 밑이 공기
    basey = np.full(nf+1, 999); 
    yy, zz, xx = np.nonzero(foot); 
    for y, z, x in zip(yy, zz, xx): basey[lf[z, x]] = min(basey[lf[z, x]], y)
    ent = {}
    # 건물·길·문·창: 새 나무 칸이 문·창·길 위를 막나
    NTs = new & (Lf | Wd); col = NTs.any(0)
    door = lut(lambda n: n.endswith('_door')); glass = lut(lambda n: 'glass' in n); road = lut(lambda n: n in ('dirt_path',)); lamp = lut(lambda n: n in ('lantern', 'soul_lantern', 'campfire', 'sea_lantern', 'glowstone', 'shroomlight') or 'copper_lantern' in n or n.endswith('torch'))
    art = lut(lambda n: n.endswith(('_planks', '_stairs', '_slab', '_fence', '_door', '_trapdoor', 'bricks', '_wall', 'glass', 'glass_pane', 'concrete', '_wool')) or n in ('cobblestone', 'bookshelf', 'barrel'))
    old = U.copy()
    near = lambda m, k: nd.binary_dilation(m, np.ones((2*k+1,)*3)); 
    r['문 2칸 안 새 나무 칸'] = int((near(door[U], 2) & NTs).sum()); r['창 2칸 안 새 나무 칸'] = int((near(glass[U], 2) & NTs).sum()); r['등 2칸 안'] = int((near(lamp[U], 2) & NTs).sum()); r['인공 블록 1칸 안(울타리 뺌)'] = int((near(art[U] & ~new, 1) & NTs).sum())
    # 길: 섬2 길 칸(길 재질)= 쓰기 기록의 길 칸 목록에서
    rd = np.zeros(U.shape[1:], int)
    for p in [E16/f'섬2/{nm}_칸.json', E16/f'섬2/섬2_{nm}_칸.json']:
        if p.exists():
            q = json.load(open(p, encoding='utf8')); q = q['칸'] if isinstance(q, dict) else q
            for c in q:
                b = c['후'].split(':')[1].split('[')[0]
                if b in ('dirt_path', 'gravel', 'andesite', 'cobblestone', 'mossy_cobblestone', 'coarse_dirt', 'packed_mud', 'sand', 'sandstone', 'stone') and 0 <= c['z']-Z0 < rd.shape[0] and 0 <= c['x']-X0 < rd.shape[1]: rd[c['z']-Z0, c['x']-X0] = max(rd[c['z']-Z0, c['x']-X0], c['y'])
    dp = road[U]; rd2 = np.where(dp.any(0), np.argmax(dp, 0)+y0, rd); r['길 열'] = int((rd2 > 0).sum()); blk = hi3 = 0
    for z, x in np.argwhere(rd2 > 0):
        y = rd2[z, x]-y0; blk += bool(NTs[y+1:y+4, z, x].any()); hi3 += bool(NTs[y+1:, z, x].any())
    r['길 위 3칸 막힘'] = blk; r['길 위 수관'] = hi3
    # 같은 모양 되풀이: 설계 나무 목록
    j = json.load(open(E16/f'섬나무/나무_{nm}.json', encoding='utf8')); R[nm] = r; print(nm, json.dumps(r, ensure_ascii=False)); print({k: (v[:2] if isinstance(v, list) else v) for k, v in j.items()} if isinstance(j, dict) else j[:2], flush=True)
json.dump(R, open(HERE/'t1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
