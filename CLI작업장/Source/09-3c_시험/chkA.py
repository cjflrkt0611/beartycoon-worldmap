import sys; sys.path.insert(0, sys.argv[1]); import blk, numpy as np
S = sys.argv[1]
X1,Y1,Z1,X2,Y2,Z2 = 3214,150,3419,3250,215,3462
a = blk.box(S+r'\snap0\r.6.6.mca', X1,Y1,Z1,X2,Y2,Z2); b = blk.box(S+r'\snap1\r.6.6.mca', X1,Y1,Z1,X2,Y2,Z2)
nm = lambda i: blk.name(i).split('[')[0]
AIR = {'air','cave_air','void_air'}
PL = {'short_grass','tall_grass','fern','large_fern','bush','leaf_litter','snow','dandelion','poppy','firefly_bush','oxeye_daisy','azure_bluet','cornflower','short_dry_grass'}
def top(v):
    H = np.zeros(v.shape[1:], int)
    for z in range(v.shape[1]):
        for x in range(v.shape[2]):
            col = [k for k in range(v.shape[0]) if nm(v[k,z,x]) not in AIR and nm(v[k,z,x]) not in PL]
            H[z,x] = (col[-1]+Y1) if col else -1
    return H
ha, hb = top(a), top(b)
print('before (top y - 178), rows z 3419..3462, cols x 3214..3250')
for z in range(ha.shape[0]): print(''.join('%3d' % (ha[z,x]-178) for x in range(ha.shape[1])))
print('after')
for z in range(hb.shape[0]): print(''.join('%3d' % (hb[z,x]-178) if not (3226<=x+X1<=3238 and 3431<=z+Z1<=3450) else '  #' for x in range(hb.shape[1])))
# 물 개수
w = lambda v: sum(1 for i in np.unique(v) if nm(i)=='water' for _ in [0]) 
wa = np.isin(a, [i for i in np.unique(a) if nm(i)=='water']).sum(); wb = np.isin(b, [i for i in np.unique(b) if nm(i)=='water']).sum()
print('water', wa, wb)
from collections import Counter
print('changed blocks', int((a!=b).sum()))
print('row178 yard names after', Counter(nm(i) for i in b[178-Y1, 3426-Z1:3456-Z1, 3221-X1:3244-X1].ravel()).most_common(6))
