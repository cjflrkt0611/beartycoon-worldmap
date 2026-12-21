"""22-6 독립검토 7: 우물 아래 단면(x 고정, z·y) 백업/지금"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
F = json.load(open(WS/'QA/22-6/물고침.json', encoding='utf8'))
def ch(t):
    n = t[10:].split('[')[0]
    if n == 'water':
        l = t.split('level=')[1][0]; return 'W' if l == '0' else ('|' if l == '8' else l)
    return {'air': '.', 'cave_air': ',', 'stone': '#', 'dirt': 'd', 'stone_bricks': 'B', 'deepslate': 'D', 'gravel': 'g', 'andesite': 'a', 'diorite': 'o', 'granite': 'r', 'tuff': 't', 'grass_block': 'G', 'cobblestone': 'c', 'glow_lichen': 'l'}.get(n, n[0].upper())
for (fx, fy, fz, ylo, yhi) in ((3533, 87, 3086, 60, 95), (3228, 121, 3231, 80, 128)):
    R = 10
    for nm, b in (('백업22-6전', WS/'백업/15-1/22-6_물_전/region'), ('지금', None)):
        V, (ox, oz) = L.read_box(fx-R, fz-R, fx+R, fz+R, base=b); K = io.REG.keys
        lv = collections.Counter(e['전'] for e in F if abs(e['x']-fx) < 3 and abs(e['z']-fz) < 3 and e['후'].endswith('air'))
        print(f'== 우물 {fx},{fy},{fz} {nm}  단면 x={fx} (가로 z {fz-R}..{fz+R})')
        if nm == '지금': print('   걷은 칸의 전 상태:', dict(lv))
        for y in range(yhi, ylo-1, -1):
            print(f'   {y:4} ' + ''.join(ch(K[V[y+64, z-oz, fx-ox]]) for z in range(fz-R, fz+R+1)) + '   ' + ''.join(ch(K[V[y+64, fz-oz, x-ox]]) for x in range(fx-R, fx+R+1)))
