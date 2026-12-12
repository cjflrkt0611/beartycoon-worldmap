# 테두리 풀: 땅 높이가 바뀐 곳(M, 3칸 닫기) 기준 안/밖. 잔디·숲바닥 열만
from fld import *
O = {}
for k in sys.argv[1]:
    V, B, X0, Z0 = load(k); hb, hv, D, M = geo(k); nm = np.array(N); C = nd.binary_fill_holes(nd.binary_closing(np.pad(M, 4), iterations=3))[4:-4, 4:-4]; ins, out = nd.distance_transform_edt(C), nd.distance_transform_edt(~C); gz, gx = np.gradient(nd.gaussian_filter(C.astype(float), 12)); side = np.where(np.abs(gx) > np.abs(gz), np.where(gx < 0, 1, 3), np.where(gz < 0, 2, 0)); O[k] = {}
    PLG = [p for p in PLANT if p not in ('vine','glow_lichen','torch','wall_torch','ladder')]+['bush']
    for t, W, h in (('전', B, hb), ('후', V, hv)):
        g = nm[at(W, h)] == 'grass_block'; a1 = nm[at(W, h+1)]; p = np.isin(a1, PLG); r = {}
        for n_, q in (('전체', np.ones_like(g)), ('북', side == 0), ('동', side == 1), ('남', side == 2), ('서', side == 3)): r[n_] = [int(round(100*p[g & q & (w > a) & (w <= b)].mean())) if (g & q & (w > a) & (w <= b)).any() else None for w, a, b in ((ins,0,10),(out,0,10),(out,10,25),(out,25,40))]
        r['안 20↑'] = int(round(100*p[g & (ins > 20)].mean())); O[k][t] = r
    sgi = [round(100*float((a1 == 'short_grass')[g & (w > 0) & (w <= 10)].mean())) for w in (ins, out)]; O[k]['짧은 풀 안/밖'] = sgi
    # 큰 식물 반쪽: tall_grass, large_fern 위/아래 짝
    d2 = lut(lambda n: n in ('tall_grass','large_fern','sunflower','lilac','rose_bush','peony','tall_dry_grass') ); lo = np.array([p.get('half') == 'lower' for p in io.REG.props]) & d2; up = np.array([p.get('half') == 'upper' for p in io.REG.props]) & d2; O[k]['반쪽 두 칸 식물'] = [int((lo[V[:-1]] & ~up[V[1:]] & D).sum()), int((up[V[1:]] & ~lo[V[:-1]] & D).sum())]
    print(k, NAME[k], json.dumps(O[k], ensure_ascii=False), flush=True)
    f = nd.uniform_filter(p.astype(np.float32), 9); im = (np.stack([f*255]*3, -1)).astype(np.uint8); e = C ^ nd.binary_erosion(C); im[e] = (255, 60, 40); Image.fromarray(im).save(PRE/f'검토1212c_{k}_풀밀도.png')
json.dump(O, open(HERE/'d1_풀.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
