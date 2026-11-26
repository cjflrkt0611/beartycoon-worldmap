r"""서버가 물을 흘린 뒤 사본(QA/11-5/srv/world) ↔ 작업장 월드: 상자별 물 칸 늘고 준 것. python -I -X utf8 -B simcmp.py"""
import json, importlib.util
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
spec = importlib.util.spec_from_file_location('gg', WS / 'Source/09-2_그림.py'); gg = importlib.util.module_from_spec(spec); spec.loader.exec_module(gg)
io = gg.io
A = WS / '월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'; B = WS / 'QA/11-5/srv/world/dimensions/minecraft/overworld/region'
BOX = {'호수': (4720, 1560, 5400, 2000, 200, 250), '북쪽 폭포': (5110, 1500, 5180, 1600, 95, 240), '남서 폭포': (4720, 1950, 4790, 2020, 90, 240)}
R = {}
for k, (x1, z1, x2, z2, y1, y2) in BOX.items():
    a, X0, Z0 = gg.load(A, x1, z1, x2 - x1, z2 - z1, y1, y2); b, _, _ = gg.load(B, x1, z1, x2 - x1, z2 - z1, y1, y2)
    isw = np.array([n == 'water' for n in io.REG.names])
    wa, wb = isw[a], isw[b]
    gain = wb & ~wa; loss = wa & ~wb
    gz = np.nonzero(gain)
    R[k] = dict(물칸_전=int(wa.sum()), 물칸_후=int(wb.sum()), 새로번진칸=int(gain.sum()), 없어진칸=int(loss.sum()),
                번진자리예=[[int(gz[2][i] + X0), int(gz[0][i] + y1), int(gz[1][i] + Z0)] for i in range(0, len(gz[0]), max(1, len(gz[0]) // 6))][:6])
    del a, b
print(json.dumps(R, ensure_ascii=False, indent=1))
(WS / 'QA/11-5/서버물시험.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8')
