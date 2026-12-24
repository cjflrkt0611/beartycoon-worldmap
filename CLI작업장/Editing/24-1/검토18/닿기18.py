"""18호 오른쪽 판: 줄마다 겨눌 수 있는 자리의 넓이(벽에서 떨어진 거리). 상자끼리 가림 포함"""
import numpy as np
e=0.  # 벽 면 z=e, 상자는 가운데 e+.5 너비 1.03 → 앞면 e-.015
rows=[(5-v,5-v+1.02) for v in range(5)]
for ey,tag in((1.62,'서서'),(1.62+1.2522,'뛰어 꼭대기')):
    for v,(lo,hi) in enumerate(rows):
        ok=[]
        for D in np.arange(.3,4,.05):
            E=np.array([ey,-D]); y=np.linspace(lo+.021 if v<4 else lo,hi-.001,60); dz=D-.015
            r=np.hypot(y-ey,dz); vis=(r<=3.0)
            if vis.any(): ok.append((D,(y[vis].max()-y[vis].min())))
        print(tag,f'위에서 {v+1}째 줄(높이 {lo}~{lo+1})','벽에서',(f'{ok[0][0]:.2f}~{ok[-1][0]:.2f}칸, 보이는 높이 {max(q[1] for q in ok):.2f}' if ok else '닿지 않음'))
