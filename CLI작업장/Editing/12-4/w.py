import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
ok, h, n = wait(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1, float(sys.argv[3]) if len(sys.argv) > 3 else 200)
print('OK' if ok else 'TIMEOUT', n); [print(x[:400]) for x in h[-5:]]
