"""지역 둘레 '고리' 재기(읽기만, 15-1 모자이크 높이). 중심에서 1° 간격 반직선마다 반지름 구간 안 가장 높은 땅(테 마루)을 찾아
테 반지름 변동(표준편차/평균, QUALITY_BAR B1 고리 기준 0.15), 마루 높이 범위, 안쪽 바닥 대비 테 높이, 끊긴 각도(테가 안쪽 바닥+8 이하인 각도 비율)."""
import numpy as np, json, os
d = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\모자이크_후.npz'); hg = d['hg'].astype(np.float32)
R = {'엘프 고리 능선': (960, 2880, 150, 420), '황혼 분화구 테': (2800, 1440, 250, 560), '사막 외벽': (4960, 3480, 450, 980), '화산 둘레': (1080, 1114, 90, 360)}
out = {}
for nm, (cx, cz, r0, r1) in R.items():
    rad = []; top = []; base = []
    for a in np.radians(np.arange(0, 360, 1.0)):
        rs = np.arange(r0, r1); xs = (cx + rs * np.cos(a)).astype(int); zs = (cz + rs * np.sin(a)).astype(int)
        ok = (xs >= 0) & (xs < 6000) & (zs >= 0) & (zs < 6000); h = np.where(ok, hg[zs.clip(0, 5999), xs.clip(0, 5999)], -99)
        i = int(np.argmax(h)); rad.append(rs[i]); top.append(h[i])
        ri = np.arange(max(r0 - 120, 5), r0); xi = (cx + ri * np.cos(a)).astype(int); zi = (cz + ri * np.sin(a)).astype(int); base.append(np.median(hg[zi, xi]))
    rad, top, base = np.array(rad), np.array(top), np.array(base)
    rel = top - base
    out[nm] = dict(테반지름_평균=round(float(rad.mean())), 반지름변동=round(float(rad.std() / rad.mean()), 3), 마루높이_최저최고=[int(top.min()), int(top.max())],
                   안쪽대비_테높이_중앙=int(np.median(rel)), 끊긴각도_비율=round(float((rel <= 8).mean()), 2), 높이변동=round(float(top.std()), 1))
print(json.dumps(out, ensure_ascii=False, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(__file__), '고리재기.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
