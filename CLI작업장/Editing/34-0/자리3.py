"""별채 언덕을 볼 /tp 자리: 설 수 있는 가장 가까운 칸"""
from 공 import *
S=[('못 건너 북쪽 둑 위(별채가 정면)',1815,4486),('못가 동쪽 풀밭',1868,4520),('별채 동쪽 아래',1905,4600),('별채 서쪽 아래',1748,4590),('서쪽 언덕 위',1720,4660),('별채 길 위',1820,4590)]
for t,x,z in S:
    V=rdw(x-8,x+9,z-8,z+9,-60,220); T=TT; s=~(T['air']|T['plant'])[V]; best=None
    for i in range(17):
        for j in range(17):
            c=s[:,i,j]; g=len(c)-1-c[::-1].argmax()
            if T['fluid'][V[g,i,j]] or T['tree'][V[g,i,j]]: continue
            d=(i-8)**2+(j-8)**2
            if best is None or d<best[0]: best=(d,x-8+j,g-60+1,z-8+i,str(names(V[g:g+1,i,j])[0]))
    print(t,'/tp',*best[1:4],best[4])
