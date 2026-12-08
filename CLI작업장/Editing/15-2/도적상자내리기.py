"""15-2 도적 약탈품 창고 공중 상자 1·통 2를 한 칸 아래(Y70→Y69, 바닥 사암 Y68 위)로 내린다. 블록 엔티티(안의 물건·전리품 표)도 같이 옮긴다.
python -I -X utf8 도적상자내리기.py [plan|write]   게임 꺼짐 확인·세계잠금·백업(백업/15-2/도적상자_전)·다시 읽기 포함."""
import sys, json, shutil, time, subprocess, pathlib
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b31_io as io, b94_lib as L
ROOT = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; LOCK = ROOT/'handoff/교신/세계잠금.md'
CELLS = [(5518, 3444), (5519, 3444), (5519, 3445)]; Y0, Y1 = 70, 69
mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'
fn = f'r.{5518 >> 9}.{3444 >> 9}.mca'; f = L.AR/fn
if mode == 'write':
    if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
    bk = WS/'백업/15-2/도적상자_전/region'; bk.mkdir(parents=True, exist_ok=True)
    if not (bk/fn).exists(): shutil.copy2(f, bk/fn)
    line = f'| BearTycoon_W07_건축배치 | Max 15-2 | {time.strftime("%m-%d %H:%M")} | 도적상자 |'
    LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+'\n'+line+'\n', encoding='utf8')
res = dict(옮김=[])
try:
    raw = f.read_bytes(); i = ((3444 & 511) >> 4)*32+((5518 & 511) >> 4)
    name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root); new = v.copy()
    air = io.AIR
    for x, z in CELLS:
        b0 = v[Y0+64, z & 15, x & 15]; b1 = v[Y1+64, z & 15, x & 15]
        assert io.REG.keys[b0].split('[')[0] in ('minecraft:chest', 'minecraft:barrel'), io.REG.keys[b0]
        assert b1 == air, io.REG.keys[b1]
        new[Y1+64, z & 15, x & 15] = b0; new[Y0+64, z & 15, x & 15] = air
        res['옮김'].append(dict(x=x, z=z, 블록=io.REG.keys[b0], 전y=Y0, 후y=Y1))
    et, arr = root['block_entities'][1]; nbe = 0
    for e in arr:
        if (io.gint(e, 'x'), io.gint(e, 'z')) in CELLS and io.gint(e, 'y') == Y0:
            t = e['y'][0]; e['y'] = (t, Y1.to_bytes(4, 'big', signed=True)) if isinstance(e['y'][1], bytes) else (t, Y1); nbe += 1
    res['블록엔티티'] = nbe
    print(res)
    if mode == 'write':
        assert nbe == 3, nbe
        io.store_volume(root, new, v)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00')
        io.write_region(f, raw, {i: io.serialize(name, root)})
        raw = f.read_bytes(); n2, r2 = io.parse(io.payload(raw, i)); v2 = io.chunk_volume(r2)
        ok = all(io.REG.keys[v2[Y1+64, z & 15, x & 15]].split('[')[0] in ('minecraft:chest', 'minecraft:barrel') and v2[Y0+64, z & 15, x & 15] == air for x, z in CELLS)
        be = [(io.gint(e, 'x'), io.gint(e, 'y'), io.gint(e, 'z')) for e in r2['block_entities'][1][1] if (io.gint(e, 'x'), io.gint(e, 'z')) in CELLS]
        res['다시읽기'] = dict(블록=ok, 블록엔티티=be); print(res['다시읽기'])
finally:
    if mode == 'write':
        LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if '| 도적상자 |' not in l)+'\n', encoding='utf8')
(WS/'QA/15-2').mkdir(exist_ok=True); json.dump(res, open(WS/f'QA/15-2/도적상자_{mode}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
