import sys,os; sys.path[:0]=[os.getcwd()]
from 공용 import *; from 걷는땅 import walk; import numpy as np,math
PLN=set(('short_grass','tall_grass','fern','large_fern','dandelion','poppy','azure_bluet','oxeye_daisy','cornflower','allium','leaf_litter','wildflowers','pink_petals','bush','firefly_bush','orange_tulip','white_tulip','red_tulip','pink_tulip','lily_of_the_valley','peony','rose_bush','lilac','sunflower'))
class 땅:
    def __init__(s,x0,x1,z0,z1,y0,y1): s.V=rdw(x0,x1,z0,z1,y0,y1); nm=s.nm=np.append(np.array(io.REG.names).astype(str),'?'); s.o=(x0,y0,z0); s.air,s.sol,s.st,s.ok,s.L=walk(s.V,nm[:-1]); s.fre=(s.air>0)|np.array([k in PLN for k in nm])[s.V]; c=np.bincount(s.L[s.ok>0]); s.W=s.L==c.argmax(); s.big=c.max()
    def 표(s,y,x0,x1,z0,z1):
        leg={}; print('y',y,'x',x0,'~',x1); x_,y_,z_=s.o
        for z in range(z0,z1+1):
            r=''
            for x in range(x0,x1+1):
                q=(y-y_,z-z_,x-x_)
                if s.st[q] and s.fre[q]: r+=('.' if s.fre[y-y_+1,z-z_,x-x_] and s.fre[min(y-y_+2,s.V.shape[0]-1),z-z_,x-x_] else ',') if s.W[q] else 'o'
                else: n=s.nm[s.V[q]]; r+=leg.setdefault(n,(chr(65+len(leg)) if len(leg)<26 else chr(71+len(leg))))
            print(z,r)
        print({v:str(k) for k,v in leg.items()})
