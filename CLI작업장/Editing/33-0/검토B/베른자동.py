from 자동 import *
k=int(sys.argv[1]); X=[(x,z) for x in(2880,3040,3200) for z in(4860,5010,5160)]
for j,(x,z) in enumerate(X):
    if j%2==k: run('베른기둥',x-12,x+176,z-12,z+166,-50,120,most=6)
