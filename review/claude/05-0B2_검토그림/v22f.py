import numpy as np, os
from scipy import ndimage as ndi
D=os.path.dirname(os.path.abspath(__file__)); z=np.load(os.path.join(D,'b9','top.npz'))
def stat(f, w=32):
    out=[]
    for zz in range(0,f.shape[0]-w,w//2):
        for x in range(8,f.shape[1]-w-8,w//2):
            best=-1
            for dx in range(-8,9,2):
                win=f[zz:zz+w,x+dx:x+dx+w]; a=win-win.mean()
                if a.std()<0.2: continue
                best=max(best,(a*(np.flip(win,1)-win.mean())).mean()/a.var())
            if best>-1: out.append(best)
    return np.array(out)
VOL=['basalt','smooth_basalt','blackstone','tuff']
for nm,(x0,x1,z0,z1) in {'sym4창':(450,1850,700,1800),'도장자리':(1500,1700,1420,1680),'화산전체':(256,1940,227,2010)}.items():
    for s in 'ow':
        T=z[s]; real=np.isin(T,VOL).astype(float)[z0:z1,x0:x1]
        st=stat(real); print(nm,'전' if s=='o' else '후',f'재질 {real.mean():.1%} 창 {len(st)} 0.8↑ {np.mean(st>0.8) if len(st) else 0:.2%} 0.6↑ {np.mean(st>0.6) if len(st) else 0:.1%}')
    rng=np.random.default_rng(3); r=np.isin(z['w'],VOL)[z0:z1,x0:x1]; n=ndi.gaussian_filter(rng.standard_normal(r.shape),3)
    c=(n>np.quantile(n,1-max(r.mean(),1e-3))).astype(float); st=stat(c); print('  대조 0.8↑',f'{np.mean(st>0.8):.2%}')
# 재질 구성
for s in 'ow':
    T=z[s][227:2010,256:1940]; u,c=np.unique(T,return_counts=True); o=np.argsort(-c)[:12]
    print('전' if s=='o' else '후',' '.join(f'{u[i]}:{c[i]/T.size:.1%}' for i in o))
