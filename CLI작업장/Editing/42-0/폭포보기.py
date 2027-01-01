from 물 import *
B=(4960,5200,2300,2460,-30,150); O=(B[0],B[4],B[2]); V=rdw(*B); np.save('_폭V.npy',V.astype(np.uint16)); json.dump(list(io.REG.keys),open('_폭이름.json','w')); nm=NM()
so=~(TT['air']|TT['plant']|TT['tree']|TT['fluid'])[V]; g=len(V)-1-np.argmax(so[::-1],0)+B[4]; wa=TT['water'][V]; wt=np.where(wa.any(0),len(V)-1-np.argmax(wa[::-1],0)+B[4],-999); wb=np.where(wa.any(0),np.argmax(wa,0)+B[4],-999)
print('땅(~는 물 꼭대기)'); print('     '+''.join(f'{x:5d}' for x in range(5084,5172,4)))
for z in range(2372,2440,3): print(z,''.join((f'~{wt[z-2300,x-4960]:4d}' if wt[z-2300,x-4960]>=g[z-2300,x-4960] else f'{g[z-2300,x-4960]:5d}') for x in range(5084,5172,4)))
K=io.REG.keys; c=collections.Counter(K[i] for i in V[:,80:110,160:185][wa[:,80:110,160:185]]); print(c.most_common(8))
x0,z0=5132-4960,2397-2300
for z in(2390,2395,2400,2404): print(z,[(x,int(wb[z-2300,x-4960]),int(wt[z-2300,x-4960])) for x in range(5120,5146,2)])
eyes(V,O,[('지금: 남서쪽에서',(5085,40,2450),(5132,20,2395),80),('지금: 폭포 밑 못 안',(5131,11,2398),(5118,16,2408),90),('지금: 계단식 물가에서',(5060,34,2425),(5130,20,2395),80),('지금: 위에서',(5105,75,2435),(5128,8,2398),75)],'폭포_지금.png'); topmap(V,O,'폭포_위.png',5,20,100)
