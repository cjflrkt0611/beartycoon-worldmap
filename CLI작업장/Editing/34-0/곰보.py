"""절벽 열마다 돌↔빈칸이 몇 번 바뀌는지(세로) 세어 곰보 띠를 찾음. 인자: 조각 0~11"""
from 공 import *
k=int(sys.argv[1]); XS=list(range(4280,5641,227))+[5640]; XS=[4280,4507,4734,4961,5188,5415,5642]; ZS=[1270,1850,2430]; b=(XS[k%6],XS[k%6+1],ZS[k//6],ZS[k//6+1],-5,165)
R=[]
for z in range(b[2],b[3],145):
    V=rdw(b[0],b[1],z,min(z+145,b[3]),b[4],b[5]); s=~(TT['air']|TT['plant']|TT['fluid']|TT['tree'])[V]; cav=np.zeros_like(s); R.append((s[1:]!=s[:-1]).sum(0).astype(np.int16))
np.save(f'_곰보{k}.npy',np.concatenate(R))
