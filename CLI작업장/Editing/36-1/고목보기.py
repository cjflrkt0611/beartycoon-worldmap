from 틀 import *
b=(960,1085,2815,2955,-30,60); O=(b[0],b[4],b[2]); V=rdw(*b); n=names(V); so=TT['air'][V]|TT['plant'][V]
_,D=걷기(V,O,(1024,-6,2866),{}); print('속에서 걸어 닿는 칸',len(D))
wood=np.char.endswith(n,'_log')|np.char.endswith(n,'_wood')|np.char.endswith(n,'planks')
H=np.full(V.shape[1:],-99); 
for (y,z,x),d in D.items(): H[z,x]=max(H[z,x],y+O[1]) if y+O[1]<=6 else H[z,x]
print('발 높이 지도(2칸마다) . =못 감, #=원목(발높이 -4)')
for z in range(0,V.shape[1],2): print(z+O[2],''.join(('#' if wood[-4-O[1],z,x] else '.' if so[-4-O[1],z,x] else '=') if H[z,x]==-99 else chr(ord('a')+min(25,max(0,H[z,x]+16))) for x in range(0,V.shape[2],1)))
c=collections.Counter(n[(-6-O[1]):(20-O[1]),20:95,30:100][~so[(-6-O[1]):(20-O[1]),20:95,30:100]].tolist()); print(c.most_common(30))

찍기(V,O,[('남쪽 멀리',(1024.,2.,2945.),(1024.,8.,2885.),80),('동쪽',(1080.,4.,2880.),(1040.,8.,2880.),85),('서쪽',(964.,4.,2880.),(1000.,8.,2880.),85),('북쪽',(1024.,4.,2817.),(1024.,8.,2850.),85)],'_고목.jpg',None,2,(720,450))
