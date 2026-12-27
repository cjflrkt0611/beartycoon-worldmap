import sys; from pathlib import Path; H=Path(__file__).resolve().parent; sys.path.insert(0,str(H.parents[1]/'26-0')); from 걸음 import *
import collections
from collections import Counter
d=np.load(H/'_정본.npz'); _m=ids(d['keys']); V=_m[d['v']]; A=_m[d['o']]; NM=np.array(io.REG.names+['?']); PR=io.REG.props+[{}]; N=NM[V]; NA=NM[A]; T=C.tables()
rel=lambda s:(int(s[2]-170),int(s[0]-64),int(s[1]-170)); I=lambda x,y,z:(y+64,z+170,x+170)
half=lambda y:98-max(0,y-26)
