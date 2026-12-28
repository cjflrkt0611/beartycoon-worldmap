"""베른: 남은 기둥 둘레 재질·길 관계, 못 가게 된 자리, 눈높이 그림"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
bx = (2860, 3390, 4840, 5330, -45, 110); V, A, ch, _, _ = two('베른기둥', *bx); O = (bx[0], bx[4], bx[2]); h, ha = hmap(V, O), hmap(A, O); nm = LN(V)
for x, z in ((3228, 5014), (3241, 5012), (3348, 5012), (3224, 5284), (3239, 5029), (2984, 5083), (2923, 5016), (3104, 5017), (3050, 5151), (3209, 5237)):
    i, j = z-O[2], x-O[0]; b = V[max(h[i, j]-O[1]-12, 0):h[i, j]-O[1]+1, i-4:i+5, j-4:j+5]; s = np.s_[i-7:i+8, j-7:j+8]; print((x, z), '높이', int(h[i, j]), '둘레 낮은 땅', int(np.percentile(h[s], 15)), '재질', cnt([n for n in names(b).ravel() if n not in ('air', 'water')], 4), '물 열', int(TT['fluid'][V][:, i-7:i+8, j-7:j+8].any(0).sum()), '이번에 바뀜', bool(ch[:, i-6:i+7, j-6:j+7].any()))
# 못 가게 된 자리
for x, z, r in ((2967, 4872, 12), (3195, 4927, 8)):
    i, j = z-O[2], x-O[0]; s = np.s_[i-r:i+r, j-r:j+r]; print('자리', (x, z), '땅 후', int(h[s].min()), int(np.median(h[s])), int(h[s].max()), '전', int(ha[s].min()), int(np.median(ha[s])), int(ha[s].max()), '윗면', cnt(np.take_along_axis(nm.nm[V[:, s[0], s[1]]], (h[s]-O[1])[None], 0)[0], 5)); print('   단면 z', z, [int(q) for q in h[i, j-14:j+15]])
g = lambda x, z: float(h[int(z)-O[2], int(x)-O[0]])
E = [('남은 기둥 (3228~3241,5013) 남쪽에서', 3236, 5050, 3234, 8, 5014), ('골짜기 바닥 (2940,5180)', 2925, 5150, 2945, -6, 5190), ('골짜기 바닥 (3110,5158)', 3090, 5140, 3125, -3, 5164), ('북서 (2967,4872)', 2990, 4905, 2968, -14, 4874), ('남쪽 (3140,5262)', 3120, 5300, 3145, -4, 5258), ('서쪽 (2938,5047)', 2960, 5070, 2935, -8, 5042)]; I = []
sc = [(t, (ex+.5, g(ex, ez)+2.7, ez+.5), (lx, ly, lz), 80) for t, ex, ez, lx, ly, lz in E]
for q in sc:
    x, y, z = q[1]; a, b, c, d = int(max(x-110, bx[0])), int(min(x+110, bx[1])), int(max(z-110, bx[2])), int(min(z+110, bx[3])); W = V[:, c-O[2]:d-O[2], a-O[0]:b-O[0]]; I.append(eyes(W, (a, O[1], c), [q], '_t검B베.png', cols=1, size=(720, 450)))
W_ = Image.new('RGB', (1440, 1350)); [W_.paste(i, ((q % 2)*720, (q//2)*450)) for q, i in enumerate(I)]; W_.save('../../Preview/33-0/_검토B_베른눈.png'); os.remove('../../Preview/33-0/_t검B베.png')
