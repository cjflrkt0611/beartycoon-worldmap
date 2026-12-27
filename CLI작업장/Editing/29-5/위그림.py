import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
from 위지도 import *; from 그림도구 import ids
M=load('사막'); d=np.load('위_사막.npz'); o=M['o']; N={k:v.copy() for k,v in M.items()}; s=np.s_[2660-o[1]:4070-o[1],4260-o[0]:5620-o[0]]; nm=list(N['names']); sf=d['sf']; u,i=np.unique(sf,return_inverse=True); ix=[]
for q in u:
    if q not in nm: nm.append(q)
    ix.append(nm.index(q))
N['names']=np.array(nm); c=np.load('안_사막.npz')['c']; m=np.zeros(sf.shape,bool); m[c[:,2]-2660,c[:,0]-4260]=1; S=N['sf'][s].astype(np.int32); S[m]=np.array(ix)[i.reshape(sf.shape)][m]; N['sf']=N['sf'].astype(np.int32); N['sf'][s]=S; H=N['hs'][s]; H[m]=(d['hn']+64)[m]; N['hs'][s]=H
a=image(M,4260,5620,2660,4070,.85); b=image(N,4260,5620,2660,4070,.85); W=Image.new('RGB',(a.width*2+8,a.height),'white')
for k,(p,t) in enumerate(((a,'지금'),(b,'시안'))): ImageDraw.Draw(p).text((14,10),t,font=F(34),fill='white',stroke_width=4,stroke_fill='black'); W.paste(p,(k*(a.width+8),0))
W.save('../../Preview/29-5/사막_위.png')
