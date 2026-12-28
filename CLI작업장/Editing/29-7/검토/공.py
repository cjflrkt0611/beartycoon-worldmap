"""검토 공용: 정본 A(백업)·V(정본) 읽기만"""
import sys,os; sys.dont_write_bytecode=True
from pathlib import Path; ME=Path(__file__).resolve().parent; sys.path[:0]=[str(ME.parent.parent/'29-6')]
import 공용; from 공용 import *; from 표 import tabs,tab
BK=C.WS/'백업/15-1/29-7_돌무지_전/region' if hasattr(C,'WS') else ME.parent.parent.parent/'백업/15-1/29-7_돌무지_전/region'
BB=(4872,5022,1878,1998,132,230)
def load(m=0,which='후'):
    b=(BB[0]-m,BB[1]+m,BB[2]-m,BB[3]+m,BB[4],BB[5]); return C.load_box(AR if which=='후' else BK,*b),(b[0],b[4],b[2])
def names(): return np.array(io.REG.names).astype(str)
