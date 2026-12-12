# 16-0 화산동굴2 1단계: 지금 두 진입 굴의 중심선 복원 + 폭·높이 재기(세계 읽기 0).
# 지금 정본 = 화산동굴/w보정_T.npz(T) — 보정 쓰기 기록이 11,567칸 모두 일치(다시읽기 불일치 0)이므로 T를 지금 정본으로 본다.
# 출력: c1_굴선.npz(굴마다 x,z,y,L,nx,nz), c1_굴재기.json(10칸마다 폭·높이)
import sys, json, math
import numpy as np
from scipy import ndimage as ndi
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
K = json.load(open(OLD/'w보정_T_표.json', encoding='utf8'))['keys']
C = Q.cls(K)
FD = np.load(OLD/'w필드.npz'); yf = FD['yf'].astype(int)
OX, OZ = 1070, 1102
P = dict(base=53, a1=10, a2=6, a5=4)
def ring_ro(th): return P['base']+P['a1']*np.cos(th-np.radians(200))+P['a2']*np.sin(2*th+2)+P['a5']*np.sin(5*th+1)

def centerline(pts, y0, seed, flat0=0, A=(3.4, 2.0), lam=(37, 15)):
    pts = np.array(pts, float); seg = np.hypot(*np.diff(pts, axis=0).T); s = np.concatenate([[0], np.cumsum(seg)])
    tt = np.arange(0, s[-1], .5); x = np.interp(tt, s, pts[:, 0]); z = np.interp(tt, s, pts[:, 1])
    x = ndi.gaussian_filter1d(x, 24, mode='nearest'); z = ndi.gaussian_filter1d(z, 24, mode='nearest')
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))]); Lt = L[-1]
    dx = np.gradient(x); dz = np.gradient(z); nn = np.hypot(dx, dz)+1e-9; nx_, nz_ = -dz/nn, dx/nn
    tap = np.clip(L/12, 0, 1)*np.clip((Lt-L)/14, 0, 1)
    off = (A[0]*np.sin(2*np.pi*L/lam[0]+seed)+A[1]*np.sin(2*np.pi*L/lam[1]+2*seed))*tap
    x = x+nx_*off; z = z+nz_*off
    L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))]); Lt = L[-1]
    xe, ze = int(round(x[-1])), int(round(z[-1])); y1 = int(yf[ze-Z0, xe-X0])
    rise = np.clip((L-flat0)/max(Lt-flat0-10, 1), 0, 1)
    yfl = np.round(y0+(y1-y0)*rise).astype(int)
    dx = np.gradient(x); dz = np.gradient(z); nn = np.hypot(dx, dz)+1e-9
    w = 2.8+0.9*np.sin(L/23+seed)+0.5*np.sin(L/7.1); h = 4.6+1.1*np.sin(L/31+1+seed)
    return dict(x=x, z=z, y=yfl, L=L, nx=-dz/nn, nz=dx/nn, w_old=w, h_old=h)

jn = (OX+2, OZ-float(ring_ro(np.radians(-88)))+3); js = (OX-2, OZ+float(ring_ro(np.radians(92)))-3)
jn_in = (OX+2, OZ-float(ring_ro(np.radians(-88)))+12); js_in = (OX-2, OZ+float(ring_ro(np.radians(92)))-12)
TUN = {'북': centerline([(1142, 826), (1142, 836), (1146, 852), (1152, 885), (1122, 940), (1098, 1000), jn, jn_in], 148, 0, A=(3.8, 2.3)),
       '남': centerline([(1005, 1437), (1005, 1428), (1003, 1412), (993, 1375), (1024, 1320), (1060, 1262), (1048, 1200), js, js_in], 87, 2, flat0=25)}
# 중심선이 지금 굴 공기 위를 지나는지 확인 + 폭·높이
PASS = C['PASS']
def measure(t):
    out = []
    for i in range(0, len(t['x']), 2):
        x, z, y = t['x'][i], t['z'][i], int(t['y'][i])
        xi, zi = int(round(x)), int(round(z))
        # 서는 높이: 중심 열에서 y 근처 첫 '밑 단단 + 발·머리 빔'
        col = T[:, zi-Z0, xi-X0]; fy = None
        for yy in range(y-3, y+4):
            if C['SUP'][col[yy-Y0]] and PASS[col[yy+1-Y0]] and PASS[col[yy+2-Y0]]: fy = yy; break
        if fy is None: out.append(dict(L=round(float(t['L'][i]), 1), x=xi, z=zi, 폭=0, 높이=0)); continue
        wid = 0
        for sgn in (1, -1):
            r = 0.5
            while r < 30:
                a, b = int(round(z+sgn*r*t['nz'][i])), int(round(x+sgn*r*t['nx'][i]))
                if not PASS[T[fy+1-Y0, a-Z0, b-X0]]: break
                r += 0.5
            wid += r-0.5
        hh = 0; yy = fy+1
        while PASS[T[yy-Y0, zi-Z0, xi-X0]] and hh < 60: hh += 1; yy += 1
        out.append(dict(L=round(float(t['L'][i]), 1), x=xi, y=fy+1, z=zi, 폭=round(wid+0.5, 1), 높이=hh))
    return out
R = {}
for k, t in TUN.items():
    m = measure(t)
    # 고리 방 안(RR<ro-1)은 빼고 굴 몫만
    ro = FD['ro']
    mm = [d for d in m if d['폭'] > 0 and np.hypot(d['x']-OX, d['z']-OZ) >= ro[d['z']-Z0, d['x']-X0]-1]
    W = np.array([d['폭'] for d in mm]); H = np.array([d['높이'] for d in mm])
    R[k] = dict(길이=round(float(t['L'][-1])), 표본=len(mm), 폭=dict(최소=float(W.min()), 중앙=float(np.median(W)), 최대=float(W.max()), 평균=round(float(W.mean()), 1)),
                높이=dict(최소=int(H.min()), 중앙=float(np.median(H)), 최대=int(H.max()), 평균=round(float(H.mean()), 1)),
                바닥Y=[int(t['y'].min()), int(t['y'].max())], 재기=m[::5])
    print(k, {a: b for a, b in R[k].items() if a != '재기'})
np.savez_compressed(HERE/'c1_굴선.npz', **{f'{k}_{a}': v for k, t in TUN.items() for a, v in t.items()})
json.dump(R, open(HERE/'c1_굴재기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
