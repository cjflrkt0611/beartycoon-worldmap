import sys,json; E='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing'; sys.path[:0]=[E+'/43-0',E+'/38-0']; S='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing/51-0/'
from 끌림 import *; import collections
T=cKDTree(Q[RQ!=0]) if 0 else cKDTree(Q); J=json.load(open(S+'자리표.json',encoding='utf8')); 맞=0;t=0
for k,v in J.items():
    x,_,z=map(float,v['자리'].split()); r=이름[int(RQ[T.query((x,z))[1]])]
    if v['지역']=='꾸민 곳': v['지역']=r; v['꾸민곳']=v['곳']; print(k,v['곳'],r)
    else: t+=1; 맞+=r==v['지역']
print('다른 138곳 견줌',맞,t,collections.Counter(v['지역'] for v in J.values())); json.dump(J,open(S+'자리표.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
