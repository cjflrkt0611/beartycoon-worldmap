import json
o=json.load(open('덩이.json',encoding='utf8')); F=lambda e:600<=e['lo'][0]<1420 and 2500<=e['lo'][2]<3240
for t,k in(('숲 안 떠 있던',True),('숲 밖 떠 있던',False)):
    q=sorted([e for e in o if e['c26']==0 and F(e)==k],key=lambda e:-e['n']); print('==',t,len(q),sum(e['n'] for e in q))
    for e in q[:70 if k else 90]:
        if e['n']>=(6 if k else 2): print(e['n'],e['lo'],[h-l+1 for l,h in zip(e['lo'],e['hi'])],e['kind'])
