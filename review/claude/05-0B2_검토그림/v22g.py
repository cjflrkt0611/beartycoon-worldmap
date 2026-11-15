import numpy as np, os
D=os.path.dirname(os.path.abspath(__file__)); z=np.load(os.path.join(D,'b9','top.npz'))
VOL=['basalt','smooth_basalt','blackstone','tuff']
L=[]
f=np.isin(z['w'],VOL).astype(float); w=32; inn=out=0; ti=to=0
for zz in range(227,2010-w,16):
    for x in range(264,1940-w-8,16):
        best=-1
        for dx in range(-8,9,2):
            win=f[zz:zz+w,x+dx:x+dx+w]; a=win-win.mean()
            if a.std()<0.2: continue
            best=max(best,(a*(np.flip(win,1)-win.mean())).mean()/a.var())
        if best==-1: continue
        c=650<=x+16<=1500 and 680<=zz+16<=1480
        if c: ti+=1; inn+=best>0.8
        else:
            to+=1; out+=best>0.8
            if best>0.8: L.append((x,zz,int(f[zz:zz+w,x:x+w].sum())))
print('가운데(core31 근사) 창',ti,'0.8↑',inn,f'{inn/max(ti,1):.1%}','| 바깥 창',to,'0.8↑',out,f'{out/max(to,1):.1%}')
print('재질 비율 가운데',f"{f[680:1480,650:1500].mean():.1%}",'바깥', f"{(f[227:2010,256:1940].sum()-f[680:1480,650:1500].sum())/(1783*1684-800*850):.1%}")
import collections; print(sorted(L)); print(collections.Counter((x//200*200,z//200*200) for x,z,_ in L))
