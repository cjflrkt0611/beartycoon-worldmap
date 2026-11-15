"""05-0A3 설계를 판독 배열에 얹어 '적용 후 예상' 배열을 만든다(월드 쓰기 없음). 설계 단계 미리 보기·검사용.
반환: (S2 dict, names2, bnames)"""
import json
import numpy as np
from b50_공통 import ED, load_read
def simulate(tag='05-0A3_전'):
    S, names, bnames = load_read(tag)
    J = json.loads((ED/'05-0A3_지면설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0A3_지면설계.npz')
    names2 = list(names); idx = {n: i for i, n in enumerate(names2)}
    def nid(k):
        n = k.replace('minecraft:', '').split('[')[0]
        if n not in idx: idx[n] = len(names2); names2.append(n)
        return idx[n]
    KID = np.array([nid(k) for k in J['KEYS']], np.int32)
    A = {k: S[k].copy() for k in S.files}
    for zn, zi in J['구역'].items():
        x0, z0 = zi['x0'], zi['z0']; nt = Z[f'{zn}|NT']; nc = Z[f'{zn}|NC']; h, w = nt.shape
        sl = (slice(z0, z0+h), slice(x0, x0+w))
        A['gid'][sl] = np.where(nt >= 0, KID[np.maximum(nt, 0)], A['gid'][sl])
        A['cov'][sl] = np.where(nc >= 0, KID[np.maximum(nc, 0)], A['cov'][sl])
    return A, names2, bnames
