# 한 자리 위에서 본 전/후 크게 (읽기만). 인자: 설계이름 x0 z0 x1 z1 배율 출력이름
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, hv
nm = sys.argv[1]; x0, z0, x1, z1, k = map(int, sys.argv[2:7]); out = sys.argv[7]
S0 = hv.Surf(); S1 = S0.copy()
for p in nm.split('+'):
    X, Y, Z, AK, BK = hv.load_plan(p); S1.apply([(X, Y, Z, AK)])
a = hv.top_img(S0, (x0, z0, x1, z1), k); b = hv.top_img(S1, (x0, z0, x1, z1), k)
hv.pair(a, b, f'지금 ({x0},{z0})–({x1},{z1})', '후').save(hc.HERE/f'_{out}.png')
