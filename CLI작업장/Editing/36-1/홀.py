exec(open('공용.py',encoding='utf8').read())
O=(3350,55,3110); V=rdw(3350,3450,3110,3215,55,115); np.savez_compressed('_던1.npz',V=V); n=names(V); air=TT['air'][V]|TT['plant'][V]|TT['fluid'][V]
# 홀 바닥/천장
f=np.full(V.shape[1:],-1); c=f.copy()
y0=74-55
for j in range(V.shape[1]):
    for i in range(V.shape[2]):
        for y in range(y0+8,3,-1):
            if air[y,j,i] and not air[y-1,j,i]: 
                f[j,i]=y+55; q=y
                while q<len(V) and air[q,j,i]: q+=1
                c[j,i]=q+55; break
print('바닥 (z 3110~, 4칸씩), x 3350~ 4칸씩'); print(f[::4,::4]); print('천장'); print(c[::4,::4])
a=n[70-55:98-55,3130-3110:3190-3110,3366-3350:3430-3350]; print(collections.Counter(a.ravel()).most_common(40))
fl=np.take_along_axis(n,np.clip(f-55-1,0,None)[None],0)[0]; print('마당',collections.Counter(fl[3138-3110:3158-3110,3384-3350:3412-3350].ravel()).most_common(8))
