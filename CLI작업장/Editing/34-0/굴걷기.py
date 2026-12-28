from 공 import *
import pathlib,gzip,re,struct
sv=pathlib.Path(L.AR).parent
while not (sv/'level.dat').exists() and sv.parent!=sv: sv=sv.parent
for p in list(sv.rglob('playerdata/*.dat'))+list(sv.rglob('players/**/*.dat')):
    r=gzip.decompress(p.read_bytes()); i=r.find(b'\x09\x00\x03Pos\x06\x00\x00\x00\x03'); print('플레이어',time.strftime('%m/%d %H:%M',time.localtime(p.stat().st_mtime)),[round(q,1) for q in struct.unpack('>3d',r[i+11:i+35])] if i>=0 else '자리 없음')
b=(3180,3570,3050,3300,40,140); V=rdw(*b); O=(b[0],b[4],b[2]); nm=names(V); V=V.copy(); ca=nm=='cave_air'; V[ca]=AIR
g=[(3233,None,3236)]
def fl(x,z,lo,hi):
    c=V[lo-O[1]:hi-O[1],z-O[2],x-O[0]]; a=(TT['air']|TT['plant'])[c]
    for y in range(1,len(c)-1):
        if a[y] and a[y+1] and not a[y-1] and not TT['fluid'][c[y-1]]: return lo+y
y=fl(3236,3222,84,104); D=walk(V,(y-O[1],3222-O[2],3236-O[0]))[0]; print('20번 방 바닥 y',y,'닿는 칸',int((D>=0).sum()))
for t,x,z,lo,hi in(('연못 방',3336,3192,70,90),('이끼 홀',3398,3165,60,95),('북쪽 가지 끝',3384,3134,60,100),('18번 우물 방',3526,3090,66,86)):
    y=fl(x,z,lo,hi); print(t,(x,y,z),'걸어서',int(D[y-O[1],z-O[2],x-O[0]]) if y else None)
# 북쪽 가지 끝 벽
print('가지 끝 단면(x3376~3392, z3134)')
for y in range(100,66,-1): print(y,' '.join(q[:7].ljust(7) for q in nm[y-O[1],3134-O[2],3376-O[0]:3390-O[0]]))
eyes(V,O,[('이끼 홀에서 북쪽 가지',(3400,80,3150),(3386,80,3134),75),('가지 끝',(3391,79,3139),(3380,79,3133),80),('능선 북쪽 밖',(3372,96,3112),(3384,84,3132),75),('이끼 홀',(3420,84,3175),(3390,76,3155),80)],'_굴끝.png')
