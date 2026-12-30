from 홀눈 import *
O=(3350,55,3110); V=rdw(3350,3450,3110,3215,55,115); t=time.time()
cave(V,O,[('남쪽에서 북쪽 벽',(3400,76.5,3176),(3400,79,3146),75),('서쪽에서',(3380,76.5,3168),(3402,78,3146),75),('동쪽에서',(3424,76.5,3166),(3400,78,3146),75),('마당 앞',(3400,76,3162),(3400,78,3144),80)],'_던1눈.png'); print(time.time()-t)
h=np.zeros(1)
n=names(V)
for z in range(3138,3152): print(z,''.join('.' if n[75-55,z-3110,x-3350] in('air','cave_air') else '#' if n[75-55,z-3110,x-3350] in('stone','tuff','andesite','dirt') else 'o' for x in range(3376,3432)),''.join('.' if n[82-55,z-3110,x-3350] in('air','cave_air') else '#' for x in range(3376,3432)))
