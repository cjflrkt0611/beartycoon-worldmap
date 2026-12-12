# 마지막: 정본을 다시 읽어(읽기만) 칸 목록과 한 번 더 대조 + 참고 수치
from walk import *
import subprocess
from scipy import ndimage as nd
print('지금', time.strftime('%m-%d %H:%M:%S'), '게임 켜짐', b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower())
R = {}
for tag in JOBS:
    by = collections.defaultdict(list); [by[(c['x']>>9, c['z']>>9)].append(c) for c in cells(tag)]; ok = 0; bad = collections.Counter(); mt = []
    for (a, b), l in by.items():
        f = L.AR/f'r.{a}.{b}.mca'; raw = f.read_bytes(); mt.append(time.strftime('%H:%M:%S', time.localtime(f.stat().st_mtime))); ca = {}
        for c in l:
            i = ((c['z']&511)>>4)*32+((c['x']&511)>>4)
            if i not in ca: ca[i] = io.chunk_volume(io.parse(io.payload(raw, i))[1])
            v = int(ca[i][c['y']+64, c['z']&15, c['x']&15])
            if v == ps(c['후']): ok += 1
            else: bad[c['후'].split(':')[1].split('[')[0]+'→'+N[v]] += 1
    R[tag] = [ok, dict(bad), mt]; print(tag, R[tag], flush=True)
json.dump(R, open(HERE/'z1_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 엘프: 되돌린 열에 남은 조약돌이 길 깔기 전에도 있었나
V1, o = box(WS/'백업/16-0/16-0_마을길_엘프_전/region', 1016, 2888, 1031, 2903); V2, o = box(SNAP, 1016, 2888, 1031, 2903); V0, o = box(bk('엘프고리길'), 1016, 2888, 1031, 2903)
for x, z in ((1026, 2894), (1024, 2897)):
    for nm, W_ in (('길 깔기 전', V1), ('고리길 전', V0), ('지금', V2)): print(x, z, nm, [N[W_[y+64, z-o[1], x-o[0]]] for y in range(70, 80)])
# 울라울라(앞서 심은 섬) 떨어진 잎 비율 비교
j = json.load(open(E16/'섬2/나무_울라울라.json', encoding='utf8')); j = j['나무'] if isinstance(j, dict) else j; P = np.array([(k['x'], k['z']) for k in j]); x0, z0 = P.min(0)-12; x1, z1 = P.max(0)+12
V, o = box(SNAP, int(x0), int(z0), int(x1), int(z1)); U = V[114:234]; lf = lut(lambda n: n.endswith('_leaves'))[U]; w = lut(lambda n: n.endswith(('_log', '_wood')))[U]; lab, n = nd.label(lf | w); q = np.setdiff1d(np.arange(1, n+1), np.unique(lab[w])); print('울라울라 떨어진(면으로 안 닿는) 잎 비율', round(float(np.isin(lab, q).sum()/lf.sum()), 3), len(j))
# 엘프 한 칸 폭 자리 tp 확인
d = np.load(HERE/'e2.npz'); e = json.load(open(HERE/'e4_폭.json', encoding='utf8'))['한칸구간']; V, o = box(SNAP, 688, 2544, 1311, 3151)
for n_, x, h, z in e[:8]: print(n_, f'/tp @s {x} {int(np.ceil(h))} {z}', [N[V[int(np.ceil(h))-1+64+k, z-2544, x-688]] for k in range(3)])
