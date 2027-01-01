from 자리잡기 import *
def 칸(n,x0,x1,z0,z1,y):
    s=판(n); s.G.o=s.o; print('##',n); s.G.표(y,x0,x1,z0,z1)
def 높이(n,x0,x1,z0,z1):
    s=판(n); print('## 높이',n,'x',x0,'~',x1)
    for z in range(z0,z1+1): print(z,' '.join(f'{(max(s.ys(x,z)) if s.ys(x,z) else ("~" if s.wat[:,z-s.o[2],x-s.o[0]].any() else "#"))!s:>3}' for x in range(x0,x1+1)))
def 물깊이(n,x0,x1,z0,z1):
    s=판(n); print('## 물(윗면 깊이)',n,'x',x0)
    for z in range(z0,z1+1): print(z,' '.join(f'{(lambda w: f"{int(np.nonzero(w)[0].max())-64}/{int(w.sum())}" if w.any() else ".")(s.wat[:,z-s.o[2],x-s.o[0]]):>5}' for x in range(x0,x1+1)))
if __name__=='__main__':
    높이(24,878,900,3474,3494); 높이(15,1076,1098,204,226); 높이(3,3918,3938,3164,3184); 물깊이(3,3918,3930,3164,3176); 높이(27,2946,2968,2172,2200); 높이(36,592,612,966,986); 물깊이(36,592,612,970,986); 높이(6,5632,5662,1780,1789)
