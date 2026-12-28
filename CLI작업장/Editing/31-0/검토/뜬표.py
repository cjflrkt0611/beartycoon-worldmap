import json,glob,collections
A=[]
for f in glob.glob('뜬_*_*.json'):
    for e in json.load(open(f,encoding='utf8')): e['r']=f[2:-5]; A.append(e)
I=[e for e in A if 0<=e['lo'][0]<6000 and 0<=e['lo'][2]<6000]; print('전체',len(A),sum(e['n'] for e in A),'맵 안',len(I),sum(e['n'] for e in I))
by=collections.defaultdict(lambda:[0,0]); 
for e in I: by[e['r']][0]+=1; by[e['r']][1]+=e['n']
print(dict(by)); g=collections.defaultdict(lambda:[0,0])
for e in I: k=next(iter(e['kind'])); g[k][0]+=1; g[k][1]+=e['n']
print(sorted(g.items(),key=lambda q:-q[1][1]))
for e in sorted(I,key=lambda e:-e['n']):
    if 'mangrove_log' in e['kind'] or 'mangrove_roots' in e['kind']: continue
    if e['n']>=3 or not next(iter(e['kind'])) in(): print(e['r'],e['n'],e['lo'],e['size'],e['kind'])
print('맹그로브',[(e['r'],e['n'],e['lo'],e['kind']) for e in I if 'mangrove_log' in e['kind'] or 'mangrove_roots' in e['kind']][:20])
