"""15-2 나무 배정 그림·통계(읽기만). D 단계 결과(w/D_*.npz)를 모아 지역 전체 전/후 위 그림, 대표 창 45° 그림, 통계.
python -I -X utf8 s4_그림.py <지역> [대표창번호1 대표창번호2]"""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3b_고목.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm = sys.argv[1]; S = s3.SITES[nm]; WS_ = s3.windows(S); W = s3.WIN
xs = [w[0] for w in WS_.values()]; zs = [w[1] for w in WS_.values()]
X0, Z0 = min(xs), min(zs); X1, Z1 = max(xs)+W, max(zs)+W
C0 = np.full((Z1-Z0, X1-X0, 3), 200, np.uint8); C1 = C0.copy()
R = {}
for k, (wx, wz) in WS_.items():
    d = np.load(s3.WD/f'D_{nm}_{k:03d}.npz')
    C0[wz-Z0:wz-Z0+W, wx-X0:wx-X0+W] = d['t0']; C1[wz-Z0:wz-Z0+W, wx-X0:wx-X0+W] = d['t1']
    R[k] = json.loads(str(d['r']))
mx, mz, M = s3.load_mask(S)
MM = np.zeros((Z1-Z0, X1-X0), bool)
a, b = max(X0, mx), min(X1, mx+M.shape[1]); c, e = max(Z0, mz), min(Z1, mz+M.shape[0])
MM[c-Z0:e-Z0, a-X0:b-X0] = M[c-mz:e-mz, a-mx:b-mx] > 0
edge = MM & ~nd.binary_erosion(MM, iterations=1)
for C in (C0, C1): C[edge] = (230, 30, 30)
# 통계
def cls_of(h): return s3.cls_of(h)
def summ(key):
    ts = [t for r in R.values() for t in r[key]]
    c = collections.Counter(cls_of(t[2]) for t in ts)
    lf = collections.Counter(t[4] for t in ts)
    hs = [t[2] for t in ts]; ws = [t[3] for t in ts]
    return dict(그루=len(ts), 크기={k: c.get(k, 0) for k in s3.CORDER if c.get(k, 0)}, 잎=dict(lf.most_common()),
                높이_중앙=float(np.median(hs)) if hs else None, 높이_최대=max(hs, default=None), 수관폭_중앙=float(np.median(ws)) if ws else None)
area = sum(r['범위칸'] for r in R.values())
st = dict(지역=nm, 창수=len(WS_), 범위칸=area, 전=summ('전'), 후=summ('후'))
for kk in ('전', '후'): st[kk]['밀도_그루per1000칸'] = round(st[kk]['그루']/area*1000, 2)
chk = collections.Counter()
for r in R.values():
    for k_ in ('plan_전_불일치', '자작_후_새칸', '자작_창안_후', '길_땅6칸안_잎줄기', '상자둘레3칸_잎줄기', '물칸에_줄기', '뜬나무', '밑동안받침', '뜬잎_전', '뜬잎_후', '뜬잎_새로', '줄기없는잎_전', '줄기없는잎_후', '줄기없는잎_새로', '바뀐칸_창안'):
        chk[k_] += r[k_]
fb6 = HERE/f'밑동_{nm}.json'
if fb6.exists():   # 밑동 받침은 s6_밑동.py 전수 판(도감 맨 아래 원목 층 모든 칸)으로 바꿔 적음
    b6 = json.load(open(fb6, encoding='utf-8')); chk['밑동안받침'] = b6['받침없는나무']; st['밑동안받침_자리_s6'] = b6['자리']; st['밑동검사'] = {k: v for k, v in b6.items() if k != '자리'}
st['검사'] = dict(chk)
st['뜬나무_자리'] = [p for r in R.values() for p in r['뜬나무_자리']][:20]
st['밑동안받침_자리'] = [p for r in R.values() for p in r.get('밑동안받침_자리', [])][:20]
# 심은 나무 번호·계열(B 단계 기록)
pl = []; sk = []; snow = 0; keep = 0
for k in WS_:
    f = s3.WD/f'B_{nm}_{k:03d}.npz'
    if f.exists():
        e = json.loads(str(np.load(f)['extra'])); pl += e['placed']; sk += e['skipped']; snow += e.get('snow_spruce', 0); keep += e.get('keep', 0)
st['심음'] = dict(그루=len(pl), 못놓음=len(sk), 못놓음_이유=dict(collections.Counter(s[2] for s in sk)), 눈가문비=snow, 그대로둔기존=keep,
                번호수=len(set(p['t'] for p in pl)), 번호_앞20=dict(collections.Counter(p['t'] for p in pl).most_common(20)),
                계열=dict(collections.Counter(p['fam'] for p in pl)), 도감크기=dict(collections.Counter(p['tcls'] for p in pl)),
                원래크기_도감크기=dict(collections.Counter(f"{p['cls']}→{p['tcls']}" for p in pl)))
pidx = json.load(open(HERE/f'plan_{nm}_목록.json', encoding='utf-8'))
st['바뀔칸'] = pidx['칸합']
json.dump(st, open(HERE/f'통계_{nm}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in st.items() if k != '뜬나무_자리'}, ensure_ascii=False))
# 전체 전/후 한 장
F = s3.font
pad = 16; top = 60
im = Image.new('RGB', (2*C0.shape[1]+3*pad, C0.shape[0]+top+170), (250, 250, 248)); D = ImageDraw.Draw(im)
title = {'황혼': '황혼의 숲', '엘프': '엘프 바깥 숲', '고목': '엘프 고목 둘레(조명 나무)'}[nm]
D.text((pad, 10), f'15-2 나무 배정 · {title} 전체(위에서, 1칸=1픽셀) · x{X0}–{X1-1} z{Z0}–{Z1-1} · 빨간 선 = 이번 범위', fill=(0, 0, 0), font=F(26))
for i, (C, lb) in enumerate(((C0, '지금(정본)'), (C1, '배정 뒤(plan 얹음)'))):
    ox = pad+i*(C0.shape[1]+pad)
    D.text((ox, 40), lb, fill=(40, 40, 40), font=F(20)); im.paste(Image.fromarray(C), (ox, top))
y = top+C0.shape[0]+10
lines = [f"지금: {st['전']['그루']}그루 · {st['전']['밀도_그루per1000칸']}그루/1000칸 · 크기 {st['전']['크기']}",
         f"배정 뒤: {st['후']['그루']}그루 · {st['후']['밀도_그루per1000칸']}그루/1000칸 · 크기 {st['후']['크기']}",
         f"바뀔 칸 {st['바뀔칸']:,} · 도감 번호 {st['심음']['번호수']}종 · 자작 새 칸 {chk['자작_후_새칸']}",
         "※ 잎 색은 고정색(게임에서는 바이옴 색을 받음). 황혼 단풍 색은 바이옴 칠 몫."]
for ln in lines: D.text((pad, y), ln, fill=(20, 20, 20), font=F(20)); y += 30
im.save(s3.PREV/f'나무_{nm}_전체.png')
sm = im.resize((im.width//2, im.height//2), Image.LANCZOS); sm.save(s3.PREV/f'나무_{nm}_전체_작게.png')
print(s3.PREV/f'나무_{nm}_전체.png', im.size)
# 대표 창 45°
reps = [int(v) for v in sys.argv[2:4]]
if not reps:
    sc = sorted(R, key=lambda k: -(len(R[k]['후'])+0.5*len(R[k]['전'])))
    reps = sc[:1]+[k for k in sc[1:] if R[k]['길_땅6칸안_잎줄기'] == 0 and abs(WS_[k][0]-WS_[sc[0]][0])+abs(WS_[k][1]-WS_[sc[0]][1]) > 400][:1]
for k in reps:
    r, i0, i1 = s3.stage_D(nm, k, WS_[k], WS_, iso=True)
    wx, wz = WS_[k]
    cw = max(i0.width, i1.width)
    im = Image.new('RGB', (2*cw+3*pad, max(i0.height, i1.height)+top+80), (250, 250, 248)); D = ImageDraw.Draw(im)
    D.text((pad, 10), f'15-2 나무 배정 · {title} 창 {k:03d} (x{wx}–{wx+W-1}, z{wz}–{wz+W-1}) · 남동쪽 위 45°', fill=(0, 0, 0), font=F(24))
    for i, (a_, lb) in enumerate(((i0, '지금(정본)'), (i1, '배정 뒤'))):
        ox = pad+i*(cw+pad); D.text((ox, 40), lb, fill=(40, 40, 40), font=F(20)); im.paste(a_, (ox, top))
    D.text((pad, top+max(i0.height, i1.height)+10), f"창 안 그루 {len(r['전'])} → {len(r['후'])} · 바뀐 칸 {r['바뀐칸_창안']:,} · 잎 색 고정색", fill=(20, 20, 20), font=F(20))
    im.save(s3.PREV/f'나무_{nm}_45도_{k:03d}.png'); print(s3.PREV/f'나무_{nm}_45도_{k:03d}.png', im.size)
