"""07-0A 읽기만: 바람의 수도원 세이브 부분 판독.
- 섬(심층암·응회암·이끼) 윗면·밑면 높이, 건물 칸, 부분(본섬·서쪽 정자·남쪽 정자·동쪽 정자·구름다리), 떠 있는 작은 섬.
출력 QA/07-0A_판독_바람_부분.json, Editing/07-0A_바람_부분.npz
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from scipy import ndimage as ndi
from b70_save import cat, short
WS = Path(__file__).resolve().parents[1]
d = np.load(WS/'Editing/07-0A_바람_전체_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
lab = np.load(WS/'Editing/07-0A_바람_lab.npz')['lab']
nm = np.array([short(k) for k in keys])
rock = np.isin(nm, ['deepslate', 'tuff', 'smooth_basalt', 'moss_block', 'dripstone_block'])[vol]
cats = np.array([cat(k) for k in keys]); art = (cats[vol] == 9) & ~np.isin(nm, ['oak_leaves', 'spruce_leaves'])[vol]
nonair = cats[vol] != 0
main = lab == 1
Yn = vol.shape[0]
def topof(m): return np.where(m.any(0), Yn-1-np.argmax(m[::-1], 0)+Y0, -999)
def botof(m): return np.where(m.any(0), np.argmax(m, 0)+Y0, 999)
rtop = topof(rock & main); rbot = botof(rock & main); atop = topof(art & main); abot = botof(art & main)
fp_rock = rtop > -999; fp_art = abot < 999
# 2D 부분 나누기: 바위 발자국 연결 성분
labr, n = ndi.label(ndi.binary_dilation(fp_rock, iterations=1))
labr = labr*fp_rock
out = {'부분': []}
sizes = np.bincount(labr.ravel()); sizes[0] = 0
for i in np.argsort(-sizes)[:12]:
    if sizes[i] < 20: break
    m = labr == i; zz, xx = np.nonzero(m)
    am = m & fp_art
    r = dict(바위열=int(m.sum()), X=[int(xx.min()+X0), int(xx.max()+X0)], Z=[int(zz.min()+Z0), int(zz.max()+Z0)],
             바위윗면Y=[int(v) for v in np.percentile(rtop[m], [5, 50, 95])], 바위밑면Y=int(rbot[m].min()),
             건물열=int(am.sum()), 건물Y=[int(abot[am].min()), int(atop[am].max())] if am.any() else None,
             인공칸=int((art & main & m[None]).sum()), 바위칸=int((rock & main & m[None]).sum()))
    out['부분'].append(r); print(r)
# 구름다리(바위 없는 인공 열)
bridge = fp_art & ~ndi.binary_dilation(fp_rock, iterations=2)
zz, xx = np.nonzero(bridge)
out['바위밖_인공열'] = dict(열=int(bridge.sum()), 인공칸=int((art & main & bridge[None]).sum()))
print('바위 밖 인공 열(다리·처마)', out['바위밖_인공열'])
# 떠 있는 작은 섬(덩어리 2+)
small = [dict(id=int(i), n=int((lab == i).sum())) for i in range(2, int(lab.max())+1) if (lab == i).any()]
out['작은섬'] = dict(개수=len(small), 칸=sum(s['n'] for s in small), 나무있는섬=sum(1 for s in small if s['n'] > 150))
print(out['작은섬'])
# 섬 윗면 높이(건물 밑): 건물이 선 바위 윗면
under = fp_art & fp_rock
out['건물밑_바위윗면Y'] = [int(v) for v in np.percentile(rtop[under], [5, 25, 50, 75, 95])]
out['건물_최저Y_백분위'] = [int(v) for v in np.percentile(abot[fp_art], [5, 25, 50, 75, 95])]
out['전체_bbox'] = dict(X=[int(np.nonzero(nonair.any((0, 1)))[0].min()+X0), int(np.nonzero(nonair.any((0, 1)))[0].max()+X0)],
                        Z=[int(np.nonzero(nonair.any((0, 2)))[0].min()+Z0), int(np.nonzero(nonair.any((0, 2)))[0].max()+Z0)],
                        Y=[int(np.nonzero(nonair.any((1, 2)))[0].min()+Y0), int(np.nonzero(nonair.any((1, 2)))[0].max()+Y0)])
print(out['건물밑_바위윗면Y'], out['건물_최저Y_백분위'], out['전체_bbox'])
np.savez_compressed(WS/'Editing/07-0A_바람_부분.npz', rtop=rtop, rbot=rbot, atop=atop, abot=abot, labr=labr, X0=X0, Z0=Z0)
(WS/'QA/07-0A_판독_바람_부분.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
