"""고칠 목록을 덩이로 정리해 보이고, 받침 없는 풀 25칸 좌표를 모두 뽑아 고칠것.json 에 더함"""
import sys, json, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
AR = Path(L.AR); o = json.load(open('고칠것.json', encoding='utf8')); V0 = 0
# 목록이 지금 정본과 맞는지
bad = 0
for q in o['지울가지조각']:
    V = C.load_box(AR, q[0], q[0]+1, q[2], q[2]+1, q[1], q[1]+1); bad += io.REG.names[V[0, 0, 0]] != q[3]
print('가지 조각', len(o['지울가지조각']), '정본과 다른 칸', bad)
BK = WS/'백업/15-1/31-0_뜬것_전/region'; bad = 0
for q in o['되살릴잎']:
    bad += io.REG.names[C.load_box(AR, q[0], q[0]+1, q[2], q[2]+1, q[1], q[1]+1)[0, 0, 0]] != 'air' or io.REG.keys[C.load_box(BK, q[0], q[0]+1, q[2], q[2]+1, q[1], q[1]+1)[0, 0, 0]] != q[3]
print('되살릴 잎', len(o['되살릴잎']), '어긋난 칸', bad)
P = []
for x0, z0 in ((4096, 1536), (2560, 512), (3584, 512), (3072, 1024), (3072, 3072), (2560, 512), (3072, 512)):
    V = C.load_box(AR, x0, x0+512, z0, z0+512, -64, 319); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N); a = np.resize(T['air'], n); p = np.isin(N, ['dandelion', 'large_fern', 'snow', 'oxeye_daisy', 'cornflower', 'bush']); q = p[V]; q[1:] &= a[V[:-1]]; q[0] = 0
    P += [(int(x+x0), int(y-64), int(z+z0), str(N[V[y, z, x]])) for y, z, x in np.argwhere(q)]
P = sorted(set(P)); print('받침 없는 풀', len(P), P); o['받침없는풀'] = P; json.dump(o, open('고칠것.json', 'w', encoding='utf8'), ensure_ascii=False)
