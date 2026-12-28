import sys; sys.path.insert(0,'검토A'); from 공 import *
for t in sys.argv[1:]:
    print('=====',t); V,N,O,b=get([t]); print(' 상자',b,'바뀐 칸',int((V!=N).sum())); cnt(V,N,14); check(V,N,O)
