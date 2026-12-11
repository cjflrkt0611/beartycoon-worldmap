"""설계 Vn 을 판독 V 와 견줘 다시 검사(설계 스크립트 숫자와 따로 셈). 읽기만.
새 나무 덩어리(26이웃)마다 가장 낮은 원목 밑이 흙인지, 원목에 안 닿은 새 잎, 길·등·건물·문창·협곡 둘레 열, 덮개."""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, json, collections
from scipy import ndimage as nd
C = n0.C; io = n0.io; s3 = n0.s3; out = {}
for NM in (sys.argv[1:] or n0.ISLS):
    V, X0, Z0, _, _ = n0.load(NM); Vn = n0.loadVn(NM); K = s3.luts(); N = np.array(io.REG.names); f = np.load(n0.HERE/f'숲_{NM}.npz')
    new = V != Vn; SOIL = np.isin(N, ['grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt'])
    tree = new & ~K['A'][Vn] & (N[Vn] != 'dirt')
    lab, n = nd.label(tree, np.ones((3, 3, 3), bool)); bad = []
    for i, sl in enumerate(nd.find_objects(lab)):
        m = (lab[sl] == i+1) & K['LOG'][Vn[sl]]
        if not m.any(): bad.append(('원목 없는 덩어리', int(sl[2].start+X0), int(sl[0].start+C.YLO), int(sl[1].start+Z0))); continue
        yy, zz, xx = np.nonzero(m); k = np.argmin(yy); by, bz, bx = yy[k]+sl[0].start, zz[k]+sl[1].start, xx[k]+sl[2].start
        if not SOIL[Vn[by-1, bz, bx]]: bad.append(('밑동 밑 ' + str(N[Vn[by-1, bz, bx]]), int(bx+X0), int(by+C.YLO), int(bz+Z0)))
    TL = K['LOG'][Vn] | K['LF'][Vn]; l2, n2 = nd.label(TL, np.ones((3, 3, 3), bool)); hl = np.zeros(n2+1, bool); hl[np.unique(l2[K['LOG'][Vn]])] = True; hl[0] = True
    fl = K['LF'][Vn] & ~hl[l2]
    col = tree.any(0); dD = None
    # 바뀐 칸 중 나무·흙 아닌 것(풀 걷음 등)
    other = collections.Counter(N[Vn[new & ~tree]]); oth_before = collections.Counter(N[V[new & ~(K['LOG'][Vn] | K['LF'][Vn])]])
    o = dict(나무덩어리=int(n), 문제덩어리=bad[:20], 문제수=len(bad), 새뜬잎=int((fl & new).sum()), 원래뜬잎=int((fl & ~new).sum()), 길위열=int((col & f['PATH']).sum()), 건물열=int((col & f['BLD']).sum()),
             협곡제외열=int((col & f['EXCL']).sum()), 물열=int((col & ~f['LAND']).sum()), 자작=int(K['BIR'][Vn[new]].sum()), 바뀐칸=int(new.sum()),
             나무아닌바뀐칸_후=dict(other), 잎원목아닌칸_전=dict(oth_before.most_common(8)), 덮개=round(100*float(f['canopy'][f['LAND'] & ~f['BLD'] & ~f['PATH']].mean()), 1))
    out[NM] = o; print(NM, json.dumps(o, ensure_ascii=False), flush=True)
json.dump(out, open(n0.HERE/'검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
