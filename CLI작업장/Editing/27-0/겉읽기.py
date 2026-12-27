"""정본에서 피라미드와 둘레(±250)를 읽어 둠(읽기만). 겉재기도 함께."""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
E2=Path(__file__).resolve().parent; b=(4968-250,4968+251,3493-250,3493+251,-64,160); V=C.load_box(Path(L.AR),*b); u,i=np.unique(V,return_inverse=True)
np.savez_compressed(E2/'겉_지금.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]))
T=C.tables(); NM=np.array(io.REG.names+['?']); g=ground(V)-64
print(V.shape); print('가운데 줄 높이 x=0 z:',[(z,int(g[z+250,250])) for z in range(-160,170,6)]); print('z=0 x:',[(x,int(g[250,x+250])) for x in range(-160,170,6)])
print('넓은 자리',[[int(g[z+250,x+250]) for x in range(-240,250,30)] for z in range(-240,250,30)])
top=V[g+64,np.arange(501)[:,None],np.arange(501)[None]]; from collections import Counter
m=np.maximum(*np.abs(np.mgrid[-250:251,-250:251])); print('피라미드 겉',Counter(NM[top[m<=100]]).most_common(14)); print('둘레',Counter(NM[top[(m>100)&(m<250)]]).most_common(14))


s=~T['air'][V]; yy=np.nonzero(s[:,250-20:250+21,250-20:250+21].any((1,2)))[0].max()-64; print('꼭대기',yy)
