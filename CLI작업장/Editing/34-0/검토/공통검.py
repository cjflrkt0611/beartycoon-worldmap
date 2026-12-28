import sys,os; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H_,'..'))
from 공 import *
E=lambda W:(TT['air']|TT['plant'])[W]
def before(V,O,fs): return put(V.copy(),O,fs,'b')
