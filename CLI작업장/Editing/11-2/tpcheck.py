r"""11-2 보고용 /tp 자리 판독: 발·머리 칸이 비었는지, 발 밑이 블록(또는 평지 땅)인지. 설계도 + 배치 원점으로 계산.
python -I -X utf8 tpcheck.py
"""
import json, os, sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-1_경유구조물')
from schemlib import read_schem  # noqa: E402
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
SCH = os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics')
LAY = {s['이름']: s for s in json.load(open(os.path.join(WS, 'Editing', '11-2', '확인맵_배치_통합31차.json'), encoding='utf-8'))['구조물']}
GY = -60
W = {}
for k, folder in (('watchtower_a', SCH), ('watchtower_b', SCH), ('sluice_a', SCH), ('sluice_b', SCH), ('az_twin_temple', os.path.join(WS, 'Editing', '10-1', 'schem'))):
    o = LAY[k]['원점']
    for (x, y, z), s in read_schem(os.path.join(folder, f'bt_{k}.schem')).items():
        W[(x + o[0], y + GY, z + o[2])] = s
SOFT = ('air', 'ladder', 'carpet', 'torch', 'lantern', 'short_grass', 'vine', 'button', 'lever', 'pressure_plate', 'snow')


def soft(p):
    s = W.get(p)
    return s is None or any(t in s for t in SOFT)


def stand(x, y, z):
    under = W.get((x, y - 1, z))
    floor = (y - 1 == GY - 1) or (under is not None and not soft((x, y - 1, z)))
    return soft((x, y, z)) and soft((x, y + 1, z)), floor, W.get((x, y, z)), under


C = {
    '망루B_남쪽입구앞': (140, -60, 53), '망루B_남쪽입구안': (140, -60, 49), '망루B_사다리아래': (140, -60, 42),
    '망루1_전망대가운데': (116, -40, 43), '망루1_전망대북쪽틈앞': (112, -40, 39),
    '수로1_레버앞': (207, -58, 40), '수로1_레버앞_땅': (206, -60, 40), '수로2_레버앞': (242, -58, 41),
}
out = {}
for n, p in C.items():
    a, f, s, u = stand(*p)
    out[n] = dict(자리=p, 비었음=a, 발밑=f, 발칸=s, 밑칸=u)
    print(n, p, '비었음' if a else '막힘', '발밑있음' if f else '발밑없음(날아야)', s, '/', u)
# 수로 레버 둘레 서 있을 칸 찾기
for k, (lx, ly, lz) in (('수로1', (208, -58, 40)), ('수로2', (243, -58, 41))):
    best = []
    for dx in range(-4, 1):
        for dz in range(-3, 4):
            for y in range(-60, -55):
                a, f, *_ = stand(lx + dx, y, lz + dz)
                if a and f:
                    best.append((abs(dx) + abs(dz) + abs(y - ly), (lx + dx, y, lz + dz)))
    best.sort()
    out[k + '_설자리'] = [b[1] for b in best[:3]]
    print(k, '설 자리', best[:3])
json.dump(out, open(os.path.join(WS, 'Editing', '11-2', 'tpcheck.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
