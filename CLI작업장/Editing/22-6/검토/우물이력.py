"""22-6 독립검토 5: 우물 아래 칸이 언제 돌→물이 되었나, 남은 물 덩어리 크기"""
import sys, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
BK = WS/'백업'
order = ['09-4/건축배치_전','09-4c/건축배치_전','09-5/건축배치_전','14-0/정본_수정전','14-0/정본_3차전','14-0/정본_조경전','14-0/정본_진입로전','15-1/E1뜬덩어리_전','15-1/E23땅속샘모래_전','15-1/E45요철반점_전','15-1/건물보정_전','15-2/흙길_전','15-2/흙길2_전','16-0/16-0_마을길_로비_전','16-0/16-0_길지우기_로비_전','16-0/16-0_마을길보정_전','16-0/16-0_검토보정_마을길_전','15-1/18-0_떠있음_전','15-1/18-0_요철_전','15-1/18-0_샘_전','15-1/22-2_소품_전','15-1/22-2_고침1_전','15-1/22-6_물_전',None]
for (fx, fy, fz) in ((3533, 87, 3086), (3228, 121, 3231)):
    print('== 우물', fx, fy, fz)
    for o in order:
        b = BK/o/'region' if o else None
        if b and not (b/'r.6.6.mca').exists(): continue
        V, (ox, oz) = L.read_box(fx-3, fz-3, fx+3, fz+3, base=b); K = io.REG.keys
        col = [K[V[y+64, fz-oz, fx-ox]][10:].split('[')[0] for y in range(fy-40, fy+1)]
        seg = []; prev=None
        for i, t in enumerate(col):
            if t != prev: seg.append(f'{fy-40+i}:{t}'); prev = t
        mt = (b/'r.6.6.mca').stat().st_mtime if b else 0
        import time
        print(f'  {o or "지금":32} {time.strftime("%m-%d %H:%M", time.localtime(mt)) if mt else "":12}', ' '.join(seg[-8:]))
