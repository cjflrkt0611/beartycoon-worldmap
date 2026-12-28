"""별채 둘레: /tp 자리 설 수 있음, 엔티티·데이터팩 좌표가 바뀐 땅 위에 걸리는지(읽기만)"""
from 공전 import *
import re,pathlib,glob
b=(1605,1935,4420,4960,-40,80); V=rdnow(*b); O=(b[0],b[4],b[2]); A=put(V.copy(),O,['다리밑흙','별채고침']+W5[::-1],'b'); E=(TT['air']|TT['plant'])
for x,y,z in((1815,-3,4486),(1905,-11,4600),(1755,-13,4586),(1868,-6,4520),(1720,-6,4660),(1868,-14,4915),(1795,3,4905),(1907,-11,4824)):
    i=(y-O[1],z-O[2],x-O[0]); f=[nx(V[i[0]+d,i[1],i[2]]) for d in(-1,0,1)]; g=hmap(V,O)[i[1],i[2]]; ok=bool(E[V[i]] and E[V[i[0]+1,i[1],i[2]]] and not E[V[i[0]-1,i[1],i[2]]] and not TT['fluid'][V[i[0]-1,i[1],i[2]]]); print((x,y,z),'설 수 있음' if ok else '안 됨 → 땅 '+str(int(g)+1),f)
ch=(A!=V).any(0); near=ND.binary_dilation(ch,np.ones((3,3))); sv=pathlib.Path(L.AR).parent
while not (sv/'level.dat').exists() and sv.parent!=sv: sv=sv.parent
print(sv.name)
n=0; hit=[]
for p in (sv/'datapacks').rglob('*'):
    if p.suffix not in('.mcfunction','.json') or p.stat().st_size>3_000_000: continue
    n+=1
    for m in re.finditer(r'(?<![\d.~^-])(1[6-9]\d\d(?:\.\d+)?)\s+(-?\d{1,3}(?:\.\d+)?)\s+(4[4-9]\d\d(?:\.\d+)?)(?![\d.])',p.read_text('utf8','ignore')):
        x,y,z=map(float,m.groups()); i,j=int(z)-O[2],int(x)-O[0]
        if 0<=i<ch.shape[0] and 0<=j<ch.shape[1]: hit.append((p.relative_to(sv/'datapacks').as_posix(),x,y,z,bool(near[i,j]),bool(E[V[int(y)-1-O[1],i,j]])))
print('데이터팩 파일',n,'이 상자 좌표',len(hit),'바뀐 땅 위',sum(h[4] for h in hit)); [print('  ',h) for h in hit if h[4]][:0]
for h in [h for h in hit if h[4]][:20]: print('  ',h)
