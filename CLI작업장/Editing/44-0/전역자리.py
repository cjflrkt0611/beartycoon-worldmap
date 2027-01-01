"""맵 전체 꾸밀 자리 후보: 지역마다 비고(지은 것·나무·물이 멂) 고른 땅. 이미 꾸민 곳은 뺌. python 전역자리.py → 표"""
import numpy as np, scipy.ndimage as ND, collections
d=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); s=8; C=lambda a,f: getattr(a.reshape(750,8,750,8),f)((1,3)).astype(float)
gr,fl,art,tk,B=(d[k] for k in('ground','fluid','art','trunk','biome')); nb=[str(q) for q in d['biomes']]; wet=C(fl>gr,'mean'); A=C(art,'sum'); T=C(tk,'sum'); g=C(gr,'mean'); rng=C(gr,'max')-C(gr,'min'); b=B[4::8,4::8]
G=dict(노을숲=['olive','copper','amber','maple','russet','old_lakebed'],들판=['plains','sunflower_plains'],숲=['forest','flower_forest'],깊은숲=['dark_forest','sparse_jungle','taiga'],재의땅=['pale_garden','windswept_hills'],늪=['swamp'],사막=['desert'],초원=['savanna'],악지=['badlands','wooded_badlands'],고원=['meadow','cherry_grove','stony_peaks'],설원=['snowy_plains','snowy_taiga','snowy_slopes','frozen_peaks'])
됨=[(2240,2960),(1556,1424),(714,1600),(604,975),(2954,2181),(3564,2042),(2586,2180)]
import json,glob
for f in glob.glob('본/*.json'):
    if f.endswith('_자리.json'): continue
    try: q=json.load(open(f,encoding='utf8')); 됨.append(tuple(q['가운데'])) if '가운데' in q else None
    except Exception: pass
w=15; f=lambda a: ND.uniform_filter(a,w,mode='nearest'); sc=f(np.minimum(rng,12))*.25+f(np.minimum(A,8))*.9+f(np.minimum(T,4))*.9+f(wet)*3; sc[:10]=sc[-10:]=99; sc[:,:10]=sc[:,-10:]=99; yy,xx=np.mgrid[:750,:750]
for x,z in 됨: sc[np.hypot(yy*8-z,xx*8-x)<260]=99
if __name__=='__main__':
    for k,v in G.items():
        m=np.isin(b,[nb.index(q) for q in v]); t=np.where(m&(wet<.3),sc+(1-f(m.astype(float)))*1.5,99); print('##',k,int(m.sum()*64/1e4),'만칸')
        for _ in range(10):
            j,i=np.unravel_index(t.argmin(),t.shape)
            if t[j,i]>4.5: break
            q=np.s_[max(j-8,0):j+8,max(i-8,0):i+8]; e=collections.Counter(b[q].ravel()).most_common(2); print(f'  {i*8+4} {j*8+4} 점{t[j,i]:.2f} 높이{g[q].min():.0f}~{g[q].max():.0f} 지은{int(A[q].sum())} 나무{int((T[q]>0).sum())} 물{wet[q].mean():.2f}',[(nb[a],n) for a,n in e]); t[np.hypot(yy-j,xx-i)<32]=99
