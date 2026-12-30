exec(open('검토/공.py',encoding='utf8').read())
from collections import Counter
for n in SITE:
    b=SITE[n][2]; C=Counter()
    for cx in range(b[0]>>4,(b[1]>>4)+1):
        for cz in range(b[4]>>4,(b[5]>>4)+1):
            r=[]
            for D in(OLD,AR):
                R=io.parse(io.payload((D/f'r.{cx>>5}.{cz>>5}.mca').read_bytes(),(cx&31)+(cz&31)*32))[1]; L=[s for s in R['sections'][1][1]]; r.append((int(repr(R.get('isLightOn')).endswith("x01')")) if 'isLightOn' in R else None,sum('BlockLight' in s for s in L),sum('SkyLight' in s for s in L),io.chunk_volume(R)))
            C[('바뀜' if (r[0][3]!=r[1][3]).any() else '그대로',)+('전',)+r[0][:3]+('후',)+r[1][:3]]+=1
    print(n,dict(C))
