"""검토4 p15: 외톨이 고사리 윗동이 몰린 자리(32칸 격자 상위)와 그 옆 설 자리 판독. 읽기만."""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
d = json.load(open(rd.HERE/'고칠칸.json', encoding='utf8'))
c = collections.Counter(((q['x']//32)*32, (q['z']//32)*32) for q in d['반쪽식물'])
top = c.most_common(4); out = dict(몰린곳=[[x, z, n] for (x, z), n in top])
PASS = {'air', 'short_grass', 'fern', 'leaf_litter', 'bush', 'pale_moss_carpet', 'short_dry_grass'}
(x0, z0), n = top[0]
pts = [q for q in d['반쪽식물'] if x0 <= q['x'] < x0+32 and z0 <= q['z'] < z0+32]
cx, cz = int(np.mean([q['x'] for q in pts])), int(np.mean([q['z'] for q in pts]))
V, (RX, RZ) = rd.read_box(cx-8, cz-8, cx+8, cz+8, 'after'); Lt = rd.luts(); nm = Lt['nm']
for r in range(0, 9):
    hit = None
    for dz in range(-r, r+1):
        for dx in range(-r, r+1):
            x, z = cx+dx, cz+dz; col = V[:, z-RZ, x-RX]
            y = int(np.nonzero(~Lt['air'][col])[0].max())
            while nm[col[y]] in PASS or nm[col[y]] == 'large_fern': y -= 1
            if nm[col[y]] == 'grass_block' and nm[col[y+1]] in PASS and nm[col[y+2]] in PASS: hit = (x, y-63, z); break
        if hit: break
    if hit: break
out['설자리'] = hit; out['가운데'] = [cx, cz]; out['그칸예'] = pts[:5]
print(json.dumps(out, ensure_ascii=False))
