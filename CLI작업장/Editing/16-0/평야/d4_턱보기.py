# -*- coding: utf-8 -*-
"""새로 생긴 한 칸 넘는 턱이 어디서 나는지 보기(세계 읽기 없음)"""
import numpy as np, sys
from pathlib import Path
from scipy import ndimage as nd
for n in sys.argv[1:]:
    s=np.load(Path(__file__).parent/f'설계_{n}.npz'); H=s['H']-s['ROCK']; G=s['G']; WT=s['WT']; W=s['WL']>-999; ox,oz=s['origin']; mR=s['ROCK']>0
    z,x=np.nonzero(np.abs(np.diff(H,axis=0))>np.maximum(1,np.abs(np.diff(G,axis=0)))); print(n,len(z),'겹침: 두 칸 다 바꿀수있음',int(((WT[z,x]>0)&(WT[z+1,x]>0)).sum()),'못',int((W[z,x]|W[z+1,x]).sum()),'바위옆',int(nd.binary_dilation(mR,iterations=2)[z,x].sum()))
    for a,b in list(zip(z,x))[::max(1,len(z)//6)]: print(b+ox,a+oz,'WT',WT[a:a+2,b].round(3),'H\n',H[a-2:a+4,b-2:b+3],'\nG\n',G[a-2:a+4,b-2:b+3])
