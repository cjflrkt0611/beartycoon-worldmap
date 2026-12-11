import sys, json, collections, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io
W7 = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\통합월드_W07'
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
bases = {'원본W07': W7+r'\Minecraft\BearTycoon_W07_6000\dimensions\minecraft\overworld\region',
         'Backup_02R_원본': W7+r'\Backup_02R_원본', 'Backup_02R2_원본': W7+r'\Backup_02R2_원본', 'Backup_02R3_원본': W7+r'\Backup_02R3_원본',
         'Backup_03_원본': W7+r'\Backup_03_원본\region', '작업장W07_6000': WS+r'\월드\BearTycoon_W07_6000\dimensions\minecraft\overworld\region'}
bases = {k: v for k, v in bases.items() if k in ('원본W07','Backup_02R_원본','Backup_02R3_원본')}
for d in []: #(os.listdir(WS+r'\월드')):
    if d.startswith('정본작업본'): bases[d] = WS+r'\월드\\'+d+r'\region'
isst = np.array([n == 'stone_brick_stairs' for n in io.REG.names])
res = {}
for k, b in bases.items():
    n = 0; miss = []; cells = set()
    for x0 in range(4352, 5320, 128):
        need = {f'r.{x//512}.{z//512}.mca' for x in (x0, x0+127) for z in (2490, 2559)}
        if any(not os.path.exists(os.path.join(b, f)) for f in need): miss += [f for f in need if not os.path.exists(os.path.join(b, f))]; continue
        V, (X0, Z0) = L.read_box(x0, 2490, x0+127, 2559, base=b)
        isst2 = np.array([n_ == 'stone_brick_stairs' for n_ in io.REG.names])
        ys, zs, xs = np.nonzero(isst2[V])
        for y, z, x in zip(ys, zs, xs): cells.add((int(x+X0), int(y-64), int(z+Z0)))
    mt = max((os.path.getmtime(os.path.join(b, f)) for f in os.listdir(b) if f.endswith('.mca')), default=0) if os.path.isdir(b) else 0
    import time
    res[k] = dict(계단=len(cells), 빠진리전=sorted(set(miss)), 최근수정=time.strftime('%m-%d %H:%M', time.localtime(mt)))
    print(k, res[k], flush=True)
json.dump(res, open('출처비교2.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
