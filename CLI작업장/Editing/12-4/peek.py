import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
w = World(sys.argv[1]); 
if not w.rd.exists(): w.rd = Path(sys.argv[1]) / 'region'
for a in sys.argv[2:]:
    x, y, z = map(int, a.split(',')); print(a, w.get(x, y, z))
