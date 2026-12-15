"""던전 안내서 표의 입구·목적지 /tp 15곳: 설 수 있는지, 목적지가 증표 판정 상자 안인지. 읽기만."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import gk
P = [  # 호, 종류, x, y, z, 판정상자(x,y,z,dx,dy,dz)
 (1, '입구', 3642, -15, 2540, None), (1, '목적지', 3672, -56, 2452, (3661, -56, 2442, 23, 6, 16)),
 (2, '입구', 4438, -9, 3708, None), (2, '목적지', 4434, -44, 3634, (4426, -44, 3626, 16, 5, 12)),
 (3, '입구', 3766, 22, 735, None), (3, '목적지', 3820, -21, 699, (3819, -22, 693, 9, 7, 9)),
 (4, '입구', 1838, 2, 4426, None), (4, '목적지', 1849, -31, 4390, (1847, -31, 4384, 10, 6, 13)),
 (5, '입구', 2911, 6, 1297, None), (5, '목적지', 2906, -41, 1372, (2900, -41, 1363, 12, 6, 14)),
 (6, '입구', 503.5, -6, 2741.5, None), (6, '목적지', 579, -37, 2765, (571, -37, 2757, 17, 5, 16)),
 (7, '입구', 3051, 1, 4311, None), (7, '목적지', 3036, -37, 4332, (3029, -37, 4326, 14, 3, 12)),
 ('제단', '목적지', 3690, -56, 2518, (3680, -57, 2520, 20, 12, 22)),
]
out = []
for n, k, x, y, z, box in P:
    # /tp 정수 x z 는 블록 가운데(+0.5)로 간다
    cx = x + 0.5 if float(x).is_integer() else x; cz = z + 0.5 if float(z).is_integer() else z
    ok, b, f, h = gk.stand(gk.S, cx, y, cz)
    inb = None
    if box:
        bx, by, bz, dx, dy, dz = box
        # 선택자 상자 [bx, bx+dx+1) 와 몸(가로 0.6, 키 1.8)이 겹치면 걸림
        inb = (bx < cx + 0.3 and cx - 0.3 < bx + dx + 1) and (by < y + 1.8 and y < by + dy + 1) and (bz < cz + 0.3 and cz - 0.3 < bz + dz + 1)
    old = gk.block(gk.B, int(cx // 1), y - 1 + 32, int(cz // 1))
    r = dict(호=n, 종류=k, tp=[x, y, z], 설수있음=ok, 밑=b, 발=f, 머리=h, 판정상자안=inb, 백업같은자리밑=old)
    out.append(r); print(json.dumps(r, ensure_ascii=False))
print('설 수 있음', sum(r['설수있음'] for r in out), '/', len(out), '상자 안', sum(1 for r in out if r['판정상자안']), '/', sum(1 for r in out if r['판정상자안'] is not None))
