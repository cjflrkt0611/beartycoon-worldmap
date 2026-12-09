"""검토 0: 자료 형식 살펴보기(읽기만)."""
import json, os, numpy as np
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\나무2'

e = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\09-2\elder_wood.npy', allow_pickle=True)
print('elder', e.dtype, e.shape, e[:3] if e.ndim else e)
r = json.load(open(os.path.join(H, '빼는나무.json'), encoding='utf8')); print('빼는', len(r), r[0])
s = json.load(open(os.path.join(H, '심은나무.json'), encoding='utf8')); print('심은', {k: len(v) for k, v in s.items()}, s['엘프'][0])
m = np.load(os.path.join(H, '마스크_고목.npz')); print({k: (m[k].shape, m[k].dtype) for k in m.files}, m['origin'])
I = json.load(open(os.path.join(H, '설치상자_지금.json'), encoding='utf8'))
for b in I:
    x1, z1, x2, z2 = b['box'][:4]
    if x2 > 600 and x1 < 1800 and z2 > 1900 and z1 < 3600: print('엘프쪽 상자', b)
print('상자 수', len(I))
g = json.load(open(os.path.join(H, '지우는가문비나무.json'), encoding='utf8')); print('지우는가문비', len(g), g[0])
c = json.load(open(os.path.join(H, 'plan_황혼가문비.json'), encoding='utf8'))['칸']
import collections
print('C 후', collections.Counter(x['후'].split('[')[0] for x in c).most_common(12))
print('C 왜', collections.Counter(x['왜'] for x in c).most_common(8))
b = json.load(open(os.path.join(H, 'plan_고목_004.json'), encoding='utf8'))['칸']; print('B예', b[0], b[-1])
print('B 왜예', collections.Counter(x['왜'].split(' (')[0][:14] for x in b).most_common(5))
