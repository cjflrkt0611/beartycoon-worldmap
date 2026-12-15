"""던전 안내 /tp 자리(32칸 낮춘 뒤)를 정본에서 판독(읽기만). 발밑·발·머리 블록과 설 수 있는지, 아니면 같은 열 ±4 안 설 자리.
python -I -X utf8 던전점판독.py"""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io, b94_lib as L
P = [  # (이름, x, y, z) — 에이전트 보고 좌표(48칸 낮춘 뒤) − 32
    ('1 입구', 3642, -15, 2540), ('1 증표 묘실', 3672, -56, 2450), ('1 제단', 3690, -56, 2518), ('1 대회랑', 3650, -28, 2478),
    ('2 입구', 4438, -9, 3708), ('2 들머리', 4438, -22, 3681), ('2 관', 4434, -44, 3632),
    ('3 입구', 3766, 22, 735), ('3 쉼터', 3786, 6, 750), ('3 폭포 둘레', 3800, -7, 739), ('3 호수', 3801, -21, 745), ('3 왕관 방', 3820, -21, 699),
    ('4 입구', 1838, 2, 4426), ('4 부두', 1838, -9, 4403), ('4 물기둥 방', 1845, -19, 4375), ('4 기계 심장', 1849, -31, 4390),
    ('5 입구', 2911, 6, 1297), ('5 들머리', 2892, -17, 1312), ('5 묘실', 2906, -41, 1370),
    ('6 입구', 503, -6, 2741), ('6 열람 마당', 532, -17, 2741), ('6 뿌리 기둥', 552, -27, 2733), ('6 봉인 서고', 579, -37, 2715), ('6 첫 책의 방', 579, -37, 2765),
    ('7 입구', 3051, 1, 4311), ('7 들머리', 3049, -16, 4320), ('7 금고 앞방', 3036, -37, 4318), ('7 금고', 3036, -37, 4332),
]
AIR = {'air', 'cave_air', 'void_air'}
def nm(i): return io.REG.names[i]
def ok(V, o, x, y, z):
    f = nm(int(V[y-1+64, z-o[1], x-o[0]])); a = nm(int(V[y+64, z-o[1], x-o[0]])); b = nm(int(V[y+1+64, z-o[1], x-o[0]]))
    good = f not in AIR and f not in ('water', 'lava') and a in AIR | {'ladder', 'torch', 'wall_torch', 'lever', 'snow'} and b in AIR | {'ladder', 'torch', 'wall_torch'}
    return good, (f, a, b)
out = []
for name, x, y, z in P:
    V, o = L.read_box(x, z, x, z)
    g, t = ok(V, o, x, y, z); alt = None
    if not g:
        for d in (1, -1, 2, -2, 3, -3, 4, -4):
            if ok(V, o, x, y+d, z)[0]: alt = y+d; break
    out.append(dict(이름=name, 자리=[x, y, z], 섬=g, 블록=t, 고친y=alt)); print(name, x, y, z, '설 수 있음' if g else f'안 됨 {t} → y {alt}')
json.dump(out, open(__file__.replace('.py', '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
