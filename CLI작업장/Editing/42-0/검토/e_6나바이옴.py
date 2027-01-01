from 읽기 import *
from scipy import ndimage as ND
from collections import Counter
p=P('6나'); o=np.load('검토/바이옴_6나.npy'); nn=json.load(open('검토/바이옴이름_6나.json')); w=p.F['wat']; i=nn.index('minecraft:snowy_taiga'); m=(o==i)&w; a=np.argwhere(m); print('눈 타이가 물 x',a[:,1].min()+p.O[0],a[:,1].max()+p.O[0],'z',a[:,0].min()+p.O[2],a[:,0].max()+p.O[2])
e=m&~ND.binary_erosion(w,border_value=1); print('그 가운데 물가 칸',int(e.sum()))
for z in range(0,w.shape[0],6): print(''.join('S' if m[z,x] else 'w' if w[z,x] else '.' for x in range(70,190,3)))
print('상자 안 눈 재질',Counter(p.nm[p.V][np.isin(p.nm[p.V],['snow','snow_block','ice','packed_ice'])].tolist()))
