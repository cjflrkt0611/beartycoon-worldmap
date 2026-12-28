from 자동 import *
k=int(sys.argv[1]); X=[(x,z) for x in range(4270,5640,230) for z in range(1290,2420,230)]
for j,(x,z) in enumerate(X):
    if j%4!=k: continue
    run('바람벽',x-12,x+242,z-12,z+242,-40,200,most=6)
