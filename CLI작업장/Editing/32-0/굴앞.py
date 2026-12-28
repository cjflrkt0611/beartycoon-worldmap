"""굴 입구 둘레 단면(벽 손질 얹은 뒤): . 빈칸, # 바위, ~ 물, o 사람 만든 것, t 나무"""
from 도구 import *
def load(n,x0,x1,z0,z1,y0,y1,apply=True):
    V=rdw(x0,x1,z0,z1,y0,y1); A=V.copy()
    if apply:
        d=np.load(f'벽손_{n}.npz'); c=d['c']; k=ids(d['keys']); m=((c>=[x0,y0,z0])&(c<[x1,y1,z1])).all(1); c=c[m]; V[c[:,1]-y0,c[:,2]-z0,c[:,0]-x0]=k[d['a'][m]]
    return A,V
def chars(V):
    c=np.full(V.shape,'#'); c[TT['air'][V]]='.'; c[TT['plant'][V]]=','; c[TT['fluid'][V]]='~'; c[TT['tree'][V]]='t'; c[TT['art'][V]]='o'; return c
if __name__=='__main__':
    B={'①입':('바람서',4280,4340,1945,2005,-20,30,[-6,-2,3]),'①출':('바람서',4290,4350,1935,1985,55,110,[76,80,98]),'②입':('바람남동',5315,5380,2225,2295,-15,35,[1,5]),'②출':('바람남동',5405,5470,2235,2300,15,60,[34,38])}[sys.argv[1]]; A,V=load(*B[:7]); x0,x1,z0,z1,y0,y1=B[1:7]; c=chars(V); a=chars(A)
    for y in B[7]:
        print('y',y,'x',x0,'z',z0,'(왼쪽 지금 / 오른쪽 벽 손질 뒤)')
        for z in range(0,z1-z0,2): print(z+z0,''.join(a[y-y0,z]),' ',''.join(c[y-y0,z]))
