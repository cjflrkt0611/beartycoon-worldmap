# -*- coding: utf-8 -*-
"""자료 살피기: 판독.npz·구분.npz·조사.npz 안 배열 이름과 크기(세계 읽기 없음)"""
import numpy as np, os, json
H=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(H,'..','길지우기')
for p in (os.path.join(G,'판독.npz'),os.path.join(G,'구분.npz'),os.path.join(H,'조사.npz'),os.path.join(H,'시안_합친.npz')):
    z=np.load(p,allow_pickle=True)
    print(os.path.basename(p),os.path.getmtime(p))
    for k in z.files:
        a=z[k]; print('  ',k,a.dtype,a.shape, a.ravel()[:4] if a.size<9 else '')
