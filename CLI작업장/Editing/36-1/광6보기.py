from 틀 import *
x,y,z=4308,-7,1928; O=(4215,-30,1860); V=rdw(4215,4360,1860,2010,-30,110); topmap(V,O,'_광6새_위.png',6,20)
h=hmap(V,O); q=range(-24,25,3); print('z\\x '+' '.join(f'{x+i:5d}' for i in q)); [print(z+j,' '.join(f'{int(h[z+j-O[2],x+i-O[0]]):5d}' for i in q)) for j in range(-30,31,3)]
E=lambda a,b,up=2.6:(a,max(int(h[b-O[2],a-O[0]])+up,-6),b)
찍기(V,O,[('서쪽 들에서',E(4268,1934),(4308,2,1928),80),('굴 앞 길에서',E(4262,1972),(4308,2,1930),80),('가까이',E(4288,1926),(4310,2,1928),90),('북서에서',E(4275,1896),(4308,2,1930),80)],'_광6새_눈.png')
n=names(V[:, 1895-1860:1962-1860,4285-4215:4335-4215]); print(collections.Counter(n.ravel().tolist()).most_common(40))
