"""4호: 한 번 뛰는 데 걸리는 틱과 착지 뒤 숨 고르기를 달리해 건널 수 있는지"""
import json; from collections import deque; from pathlib import Path
D=json.load(open(Path(__file__).resolve().parent.parent/'판/4.json',encoding='utf8')); D4=[(0,1),(1,0),(0,-1),(-1,0)]; al=lambda g,t:(t-g*20)%80<40
for dg in(0,1):
  mv=D4+[(1,1),(1,-1),(-1,1),(-1,-1)]*dg
  for n,d in enumerate(D,1):
      G=d['무리'];R=len(G)
      for hop,rest in((12,0),(12,1),(12,2),(12,3),(12,4),(12,6),(12,8),(13,0),(14,4)):
          S={};Q=deque()
          for t in range(80):
              for i in range(4):
                  a=(t+hop)%80
                  if all(al(G[0][i],a+k) for k in range(rest+1)): S[i,0,(a+rest)%80]=(1,hop+rest);Q.append((i,0,(a+rest)%80))
          best=None
          while Q:
              i,r,t=Q.popleft();h,T=S[i,r,t]
              if r==R-1: best=(h,round(T/20,1)); break
              nx=[]
              if al(G[r][i],t+1): nx.append((i,r,(t+1)%80,h,T+1))
              for a,b in mv:
                  I,K=i+a,r+b
                  if 0<=I<4 and 0<=K<R and all(al(G[K][I],t+hop+k) for k in range(rest+1)): nx.append((I,K,(t+hop+rest)%80,h+1,T+hop+rest))
              for q in nx:
                  if q[:3] not in S: S[q[:3]]=(q[3],q[4]);Q.append(q[:3])
          print('대각 포함' if dg else '앞뒤옆만',n,'번 방: 뛰기',hop,'틱 + 착지 뒤',rest,'틱 →',f'가능(뛰기 {best[0]}번, 약 {best[1]}초)' if best else '못 건넘')
