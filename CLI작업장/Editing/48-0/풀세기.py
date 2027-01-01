"""소품·곰 자리 둘레에서 걷을 풀 칸 수(그림.py와 같은 규칙, 읽기만) → 본/걷을풀.json"""
from 자리잡기 import *
A=json.load(open(H+'/본/자리.json',encoding='utf8')); R={}
for k,d in A.items():
    s=판(int(k)); L=[d['곰자리'][:3]]; w=0 if d['퍼즐'] in('톡','살금') else 1; c=set()
    for q,v in d.items():
        if q in('깊이','물','보기','서는자리','길','고리','먼조각','문') or not isinstance(v,list) or not v: continue
        L+=[p[:3] for p in([v] if len(v)>=3 and isinstance(v[0],(int,float)) else v if isinstance(v[0],list) else [])]
    for p in L:
        for dx in range(-w,w+1):
            for dz in range(-w,w+1):
                for dy in(-1,0,1,2):
                    i=s.q(int(p[0])+dx,int(p[1])+dy,int(p[2])+dz)
                    if 0<=i[1]<s.V.shape[1] and 0<=i[2]<s.V.shape[2] and s.plant[i]: c.add(i)
    R[k]=len(c)
json.dump(R,open(H+'/본/걷을풀.json','w',encoding='utf8')); print(sorted(R.items(),key=lambda a:-a[1]),sum(R.values()))
