"""확인 자리 판독(읽기만): 설계 뒤 땅 높이로 설 자리 Y. python -I -X utf8 t2_tp.py"""
import sys, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토2보정')
import numpy as np, c0
D = np.load(c0.HERE/'설계_검토2보정.npz', allow_pickle=True)
P = [('R7가', 'B4', 1806, 2668, 90), ('R7나', 'B4', 1910, 2578, 90), ('R7다', 'B4', 1727, 2742, 180), ('R5가', 'C', 5117, 2414, 180), ('R5다', 'C', 5083, 2424, 180),
     ('R5나', 'C', 5056, 2398, 0), ('R6B', 'EB', 5692, 1999, -90), ('R6A', 'EA', 5725, 1449, 180)]
out = []
for nm, s, x, z, yaw in P:
    X0, Z0 = D[s+'_o']; g = int(D[s+'_G1'][z-Z0, x-X0]); h = int(D[s+'_H1'][z-Z0, x-X0]); t = str(D[s+'_T1'][z-Z0, x-X0])
    out.append(dict(자리=nm, tp=f'/tp @s {x} {g+1} {z} {yaw} 15', 발밑=t, 물=h > g)); print(out[-1])
for nm, (x, z) in (('R2', (4766, 2240)), ('R3울타리', (1612, 2672)), ('R3돌무더기', (1816, 2652)), ('R3돌무더기2', (1753, 2746))):
    V, (X0, Z0) = c0.read(x, z, x, z); g = int(c0.ground(V)[z-Z0, x-X0]); t = c0.name(V[g+64, z-Z0, x-X0])
    a1, a2 = c0.name(V[g+65, z-Z0, x-X0]), c0.name(V[g+66, z-Z0, x-X0])
    out.append(dict(자리=nm, tp=f'/tp @s {x} {g+1} {z}', 발밑=t, 위=[a1, a2])); print(out[-1])
json.dump(out, open(c0.HERE/'tp확인.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
