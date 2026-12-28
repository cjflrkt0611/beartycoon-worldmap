import json,glob,collections
A=[]
for f in glob.glob('모_*.json'):
    for e in json.load(open(f,encoding='utf8')): A.append((f[2:-5],e))
A=[(r,e) for r,e in A if e['lo'][0]<6000 and e['lo'][2]<6000]
F=lambda e:600<=e['lo'][0]<1420 and 2500<=e['lo'][2]<3240
g=collections.Counter(); c=collections.Counter()
for r,e in A: k=next(iter(e['kind'])); g[k]+=1; c[k]+=e['n']
print(len(A),g.most_common(40))
tree=lambda k:k.endswith(('_leaves','_log','_wood')) or 'stained_glass' in k or k=='glowstone'
print('--- 숲 밖, 잎·줄기·유리 아님(2칸 이상)'); by=collections.defaultdict(list)
for r,e in A:
    if not F(e) and not any(tree(k) for k in e['kind']): by[(r,next(iter(e['kind'])))].append(e)
for k,v in sorted(by.items(),key=lambda q:-sum(e['n'] for e in q[1]))[:45]: print(k,'덩이',len(v),'칸',sum(e['n'] for e in v),[(e['n'],e['lo']) for e in sorted(v,key=lambda e:-e['n'])[:3]])
print('--- 숲 밖, 잎 덩이 20칸 이상 닿은 칸 2 이하')
q=[(r,e) for r,e in A if not F(e) and any(tree(k) for k in e['kind']) and e['n']>=20 and e['c26']<=2]; print(len(q)); [print(r,e) for r,e in sorted(q,key=lambda q:-q[1]['n'])[:40]]
print('--- 숲 밖, 유리')
q=[(r,e) for r,e in A if not F(e) and any('stained_glass' in k or k=='glowstone' for k in e['kind'])]; print(len(q)); [print(r,e) for r,e in sorted(q,key=lambda q:-q[1]['n'])[:20]]
