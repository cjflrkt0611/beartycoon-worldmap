"""검토4 p1: 백업(쓰기 전) ↔ 지금 정본을 청크·블록 단위로 비교(읽기만).
- 바뀐 것으로 보이는 리전 9개는 청크 바이트가 다른 곳만 풀어 블록 차이를 모두 뽑는다.
- 안 바뀌었어야 할 리전은 파일 바이트가 같은지 본다.
- r.6.4는 빈1 쓰기(빈1_전→못바닥_전)와 못 바닥 고침(못바닥_전→지금)을 나눠 본다.
결과: p1_결과.json, p1_차이.npz (x,y,z,전,후,단계, 이름표)."""
import os, sys, json, hashlib, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
CHG = ['r.3.3', 'r.3.4', 'r.4.3', 'r.4.4', 'r.5.4', 'r.6.3', 'r.6.4', 'r.6.5', 'r.7.4']
out = dict(같아야할리전={}, 리전={})
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.exists() else None
# 1) 바뀌지 않았어야 할 리전: 백업 = 지금
for n in ['r.5.5', 'r.7.3', 'r.7.5']:
    out['같아야할리전'][n+' (빈1_전=지금)'] = h(rd.B1/(n+'.mca')) == h(rd.AR/(n+'.mca'))
for n in ['r.3.5', 'r.4.5', 'r.5.3', 'r.5.4', 'r.5.5']:
    out['같아야할리전'][n+' (빈2_전=지금)' if n != 'r.5.4' else n+' (빈2_전=지금: 빈2가 r.5.4를 안 씀)'] = h(rd.B2/(n+'.mca')) == h(rd.AR/(n+'.mca'))
out['같아야할리전']['r.5.5 (빈1_전=빈2_전)'] = h(rd.B1/'r.5.5.mca') == h(rd.B2/'r.5.5.mca')
out['같아야할리전']['r.6.4 (빈1 쓴 뒤 = 못바닥_전 은 빈1_전과 달라야 함)'] = h(rd.B1/'r.6.4.mca') != h(rd.BP/'r.6.4.mca')
# 2) 블록 차이
XS, YS, ZS, BB, AA, ST = [], [], [], [], [], []
be_chg = []; bio_chg = 0; other_tag = collections.Counter()


def be_list(root):
    if 'block_entities' not in root: return []
    et, arr = root['block_entities'][1]
    return sorted((io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), e['id'][1] if 'id' in e else '?') for e in arr)


def cmp(fb, fa, stage, rname):
    rb, ra = fb.read_bytes(), fa.read_bytes(); rx, rz = [int(v) for v in rname.split('.')[1:3]]
    nch = 0; ncell = 0
    global bio_chg
    for i in range(1024):
        pb, pa = io.payload(rb, i), io.payload(ra, i)
        if pb == pa: continue
        nch += 1
        if pb is None or pa is None: other_tag['청크_있음없음다름'] += 1; continue
        nb, rtb = io.parse(pb); na, rta = io.parse(pa)
        vb, va = io.chunk_volume(rtb), io.chunk_volume(rta)
        d = vb != va
        cz, cx = divmod(i, 32); X0, Z0 = rx*512+cx*16, rz*512+cz*16
        if d.any():
            y, z, x = np.nonzero(d)
            XS.append(x+X0); YS.append(y-64); ZS.append(z+Z0); BB.append(vb[d]); AA.append(va[d]); ST.append(np.full(len(x), stage, np.int8)); ncell += len(x)
        lb, la = be_list(rtb), be_list(rta)
        if lb != la: be_chg.append(dict(리전=rname, 청크=[X0, Z0], 전=lb, 후=la))
        try:
            if not np.array_equal(io.chunk_biomes(rtb), io.chunk_biomes(rta)): bio_chg += 1
        except Exception as e: other_tag['바이옴읽기오류'] += 1
        for k in set(rtb) | set(rta):
            if k in ('sections', 'Heightmaps', 'block_entities', 'block_ticks', 'fluid_ticks', 'isLightOn', 'LastUpdate', 'InhabitedTime'): continue
            if rtb.get(k) != rta.get(k): other_tag['다른태그_'+k] += 1
    return nch, ncell


for n in CHG:
    f = n+'.mca'
    if n == 'r.6.4':
        a = cmp(rd.B1/f, rd.BP/f, 1, n); b = cmp(rd.BP/f, rd.AR/f, 2, n)
        out['리전'][n] = dict(빈1_청크=a[0], 빈1_칸=a[1], 못바닥_청크=b[0], 못바닥_칸=b[1])
    else:
        fb = rd.region_path(int(n.split('.')[1]), int(n.split('.')[2]), 'before')
        a = cmp(fb, rd.AR/f, 1 if int(n.split('.')[1]) >= 5 else 3, n)
        out['리전'][n] = dict(백업=str(fb.parent.parent.name), 청크=a[0], 칸=a[1])
    print(n, out['리전'][n], flush=True)
X = np.concatenate(XS); Y = np.concatenate(YS); Z = np.concatenate(ZS); B = np.concatenate(BB); A = np.concatenate(AA); S = np.concatenate(ST)
names = np.array([rd.short(q) for q in io.REG.names]); full = np.array(io.REG.names)
np.savez_compressed(rd.HERE/'p1_차이.npz', X=X, Y=Y, Z=Z, B=B, A=A, S=S, names=names, full=full)
L_ = rd.luts()
out['바뀐칸_합'] = int(len(X)); out['단계별'] = {str(k): int(v) for k, v in zip(*np.unique(S, return_counts=True))}
out['범위'] = dict(x=[int(X.min()), int(X.max())], z=[int(Z.min()), int(Z.max())], y=[int(Y.min()), int(Y.max())])
for nm_, st_, (x0, z0, x1, z1) in (('빈1', (1, 2), rd.BOX1), ('빈2', (3,), rd.BOX2)):
    m = np.isin(S, st_)
    inb = (X >= x0) & (X < x1) & (Z >= z0) & (Z < z1)
    in24 = (X >= x0-24) & (X < x1+24) & (Z >= z0-24) & (Z < z1+24)
    o = dict(칸=int(m.sum()), 상자안=int((m & inb).sum()), 상자밖_24안=int((m & ~inb & in24).sum()), 상자밖_24밖=int((m & ~in24).sum()))
    sel = m & ~inb
    if sel.any():
        c = collections.Counter(zip(names[B[sel]].tolist(), names[A[sel]].tolist()))
        o['상자밖_종류'] = {f'{a}→{b}': v for (a, b), v in c.most_common(15)}
        o['상자밖_범위'] = dict(x=[int(X[sel].min()), int(X[sel].max())], z=[int(Z[sel].min()), int(Z[sel].max())], y=[int(Y[sel].min()), int(Y[sel].max())])
        o['상자밖_거리최대'] = int(np.max(np.maximum.reduce([x0-X[sel], X[sel]-(x1-1), z0-Z[sel], Z[sel]-(z1-1)])))
    c = collections.Counter(zip(names[B[m]].tolist(), names[A[m]].tolist()))
    o['종류_상위'] = {f'{a}→{b}': v for (a, b), v in c.most_common(30)}
    o['바뀐열'] = int(len(set(zip(X[m].tolist(), Z[m].tolist()))))
    out[nm_] = o
art_b = L_['art'][B]; art_a = L_['art'][A]
out['인공블록_전이바뀜'] = int(art_b.sum()); out['인공블록_후로생김'] = int(art_a.sum())
if art_b.any() or art_a.any():
    c = collections.Counter(zip(names[B[art_b | art_a]].tolist(), names[A[art_b | art_a]].tolist())); out['인공_종류'] = {f'{a}→{b}': v for (a, b), v in c.most_common(20)}
    k = np.nonzero(art_b | art_a)[0][:30]; out['인공_예'] = [[int(X[i]), int(Y[i]), int(Z[i]), names[B[i]], names[A[i]]] for i in k]
wb = L_['wat'][B]; wa = L_['wat'][A]
out['물_전이바뀜'] = int(wb.sum()); out['물_새로'] = int((wa & ~wb).sum())
if wb.any():
    c = collections.Counter(zip(names[B[wb]].tolist(), names[A[wb]].tolist())); out['물_전이바뀜_종류'] = {f'{a}→{b}': v for (a, b), v in c.most_common(10)}
    k = np.nonzero(wb)[0][:20]; out['물_전이바뀜_예'] = [[int(X[i]), int(Y[i]), int(Z[i]), names[B[i]], names[A[i]]] for i in k]
out['못바닥단계'] = {f'{a}→{b}': v for (a, b), v in collections.Counter(zip(names[B[S == 2]].tolist(), names[A[S == 2]].tolist())).most_common()}
out['블록엔티티_바뀐청크'] = be_chg[:20]; out['블록엔티티_바뀐청크수'] = len(be_chg)
out['바이옴_바뀐청크'] = bio_chg; out['다른태그'] = dict(other_tag)
json.dump(out, open(rd.HERE/'p1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('블록엔티티_바뀐청크',)}, ensure_ascii=False)[:6000])
