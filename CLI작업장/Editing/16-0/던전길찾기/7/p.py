import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from q7 import S
a = sys.argv[1:]
x0,x1,y0,y1,z0,z1 = map(int, a)
for y in range(y0,y1+1):
  for z in range(z0,z1+1):
    for x in range(x0,x1+1):
      print(x,y,z,S(x,y,z))
