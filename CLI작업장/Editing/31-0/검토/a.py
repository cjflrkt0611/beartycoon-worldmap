import json
o=json.load(open('유리남.json',encoding='utf8'))
print('붙은 면 줄어든 덩이'); 
for e in sorted([e for e in o if e['f']<.75*e['f0'] and e['f0']-e['f']>=1],key=lambda e:e['f']/e['f0']): print(e['n'],e['lo'],e['size'],e['main'],'면',e['f0'],'→',e['f'],'대각',e['c26'],'잎',e['leaf0'],'→',e['leaf'],'줄기',e['wood'])
print('잎 이웃 반 넘게 줄어든'); 
for e in sorted([e for e in o if e['leaf']<.6*e['leaf0'] and e['leaf0']>=3 and e['wood']<5],key=lambda e:-e['n'])[:60]: print(e['n'],e['lo'],e['main'],'면',e['f0'],'→',e['f'],'잎',e['leaf0'],'→',e['leaf'],'줄기',e['wood'],e['etc'])
