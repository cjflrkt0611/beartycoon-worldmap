"""안_*.npz → 정본에 쓸 칸 목록(실내목록.json)과 선반 물건"""
import json,glob,numpy as np,collections
O=[];C=collections.Counter(); BL=json.load(open('../../QA/12-4/reports/reports/blocks.json')); bad=set()
def ok(k):
    n,_,p=k.partition('['); n=n if ':' in n else 'minecraft:'+n; b=BL.get(n)
    if not b: return False
    P=dict(t.split('=') for t in p[:-1].split(',')) if p else {}; Q=b.get('properties',{}); return set(P)==set(Q) and all(v in Q[a] for a,v in P.items())
S=[]
for f in sorted(glob.glob('../37-1/안_*.npz')):
    z=np.load(f,allow_pickle=True); V,A,o,K=z['V'],z['A'],z['O'],z['keys']
    for y,zz,x in np.argwhere(V!=A):
        k=str(K[V[y,zz,x]]); C[k.split('[')[0]]+=1; ok(k) or bad.add(k); O.append(dict(x=int(x+o[0]),y=int(y+o[1]),z=int(zz+o[2]),전=str(K[A[y,zz,x]]),후=k))
    S+=json.load(open(f.replace('안_','물건_').replace('.npz','.json'),encoding='utf8'))
print(len(O),'칸, 틀린 상태',bad,'겹친 칸',len(O)-len({(q['x'],q['y'],q['z']) for q in O}),'선반',len(S),S[:2]); print(C.most_common(70)); json.dump(O,open('실내목록.json','w',encoding='utf8'),ensure_ascii=False); json.dump(S,open('실내물건.json','w',encoding='utf8'),ensure_ascii=False)
