# -*- coding: utf-8 -*-
import numpy as np
from pathlib import Path
from scipy import ndimage as nd
for n in ('1c','4'):
    s=np.load(Path(__file__).parent/f'설계_{n}.npz'); D=s['H']-s['ROCK']-s['G']; G=s['G']; ox,oz=s['origin']; P=s['WL']>-999
    rg=nd.maximum_filter(G,5)-nd.minimum_filter(G,5); st=(rg>=5)&(s['WT']>0)
    print(n,'땅 5칸 안 높이차 5↑ 열',int(st.sum()),'히스토',{int(k):int(((D==k)&~P).sum()) for k in np.unique(D)})
    lb,k=nd.label(nd.binary_dilation((D<=-6)&~P,iterations=3))
    for j,sl in enumerate(nd.find_objects(lb),1):
        m=(lb==j)&(D<=-6); z,x=np.nonzero(m); print('  깎음6↑',int(m.sum()),'x',x.min()+ox,x.max()+ox,'z',z.min()+oz,z.max()+oz,'G',G[m].min(),G[m].max(),'H',s['H'][m].min(),s['H'][m].max(),'둘레 G 5칸차',int(rg[m].max()))
