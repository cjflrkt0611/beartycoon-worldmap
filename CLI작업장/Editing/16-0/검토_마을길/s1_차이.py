"""16-0 마을길 정본 검토 1: 백업 대비 정본 차이(읽기만). python -I -X utf8 s1_차이.py
- 기록 리전마다 청크 1024개: 백업·정본 청크 바이트가 같으면 안 바뀐 청크. 다르면 부피를 풀어 칸 차이를 셈.
- 칸 차이 = 바꿀칸 목록(전→후)과 맞는지, 목록 밖 차이, 목록인데 안 바뀐 칸.
- 블록 엔티티: 바뀐 청크의 백업·정본 목록(좌표·id) 비교.
결과: 차이_<마을>.npz(x,y,z,전id,후id — REG 이름 함께), s1_결과.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
HERE = Path(__file__).resolve().parent
DES = WS/'Editing/16-0/마을길'
VILS = ['로비', '사막', '엘프', '바람']
def be_list(root):
    if 'block_entities' not in root: return []
    et, arr = root['block_entities'][1]
    out = []
    for e in arr:
        idv = e.get('id'); idv = idv[1] if idv else '?'
        if isinstance(idv, bytes): idv = idv.decode('utf8', 'replace')
        out.append((io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z'), str(idv)))
    return sorted(out)
res = {}
for v in VILS:
    W = json.load(open(WS/f'QA/16-0/16-0_마을길_{v}_write.json', encoding='utf8'))
    bk = Path(W['백업'])
    d = np.load(DES/f'바꿀칸_{v}.npz'); E = d['E'].astype(np.int64); KT = [str(k) for k in d['KT']]
    exp = {}
    for x, y, z, b, a in E: exp[(int(x), int(y), int(z))] = (KT[b], KT[a])
    exp_regs = sorted({f'r.{x >> 9}.{z >> 9}.mca' for x, _, z in exp})
    diff = []; be_bad = []; nchunk_changed = 0; nchunk_bytes_same = 0; biome_diff = 0
    for rn in W['리전']:
        rb = (bk/rn).read_bytes(); rc = (L.AR/rn).read_bytes()
        rx, rz = map(int, rn.split('.')[1:3])
        for i in range(1024):
            pb = io.payload(rb, i); pc = io.payload(rc, i)
            if pb == pc: nchunk_bytes_same += 1; continue
            nchunk_changed += 1
            if (pb is None) != (pc is None): diff.append(('청크유무', rn, i)); continue
            nb, Rb = io.parse(pb); nc, Rc = io.parse(pc)
            vb = io.chunk_volume(Rb); vc = io.chunk_volume(Rc)
            cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
            ys, zs, xs = np.nonzero(vb != vc)
            for yy, zz, xx in zip(ys, zs, xs):
                diff.append((int(X+xx), int(yy-64), int(Z+zz), int(vb[yy, zz, xx]), int(vc[yy, zz, xx])))
            try:
                if not (io.chunk_biomes(Rb) == io.chunk_biomes(Rc)).all(): biome_diff += 1
            except Exception: pass
            Bb, Bc = be_list(Rb), be_list(Rc)
            if Bb != Bc:
                sb, sc = set(Bb), set(Bc)
                be_bad.append(dict(청크=[X, Z], 없어짐=sorted(sb-sc)[:20], 생김=sorted(sc-sb)[:20]))
    cells = [t for t in diff if t[0] != '청크유무']
    got = {(x, y, z): (io.REG.keys[b], io.REG.keys[a]) for x, y, z, b, a in cells}
    out_of_list = [(k, got[k]) for k in got if k not in exp]
    not_done = [(k, exp[k]) for k in exp if k not in got]
    mismatch = [(k, exp[k], got[k]) for k in exp if k in got and exp[k] != got[k]]
    A = np.array(cells, np.int64) if cells else np.zeros((0, 5), np.int64)
    np.savez_compressed(HERE/f'차이_{v}.npz', A=A, names=np.array(io.REG.keys))
    res[v] = dict(기록칸=W['바꿀칸'], 목록칸=len(exp), 정본차이칸=len(got), 목록밖차이=len(out_of_list), 목록밖보기=[[*k, *vv] for k, vv in out_of_list[:15]],
                  목록인데안바뀜=len(not_done), 안바뀜보기=[[*k, *vv] for k, vv in not_done[:15]], 전후불일치=len(mismatch), 불일치보기=[[*k, *a, *b] for k, a, b in mismatch[:10]],
                  기록리전=W['리전'], 목록리전=exp_regs, 바뀐청크=nchunk_changed, 같은청크=nchunk_bytes_same, 청크유무다름=sum(1 for t in diff if t[0] == '청크유무'),
                  블록엔티티다른청크=len(be_bad), 블록엔티티보기=be_bad[:5], 바이옴다른청크=biome_diff)
    print(v, json.dumps({k: res[v][k] for k in ('기록칸', '목록칸', '정본차이칸', '목록밖차이', '목록인데안바뀜', '전후불일치', '바뀐청크', '블록엔티티다른청크', '바이옴다른청크')}, ensure_ascii=False), flush=True)
json.dump(res, open(HERE/'s1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
