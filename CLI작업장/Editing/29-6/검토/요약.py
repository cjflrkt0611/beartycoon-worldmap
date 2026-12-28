from 공검 import *
c,b,a,_=diffs(); H=AR.parents[3]
print('오늘 고쳐진 파일'); 
for p in sorted(H.rglob('*')):
    if p.is_file() and time.time()-p.stat().st_mtime<3600*14 and p.suffix!='.mca': print('  ',p.relative_to(H),time.strftime('%d %H:%M',time.localtime(p.stat().st_mtime)))
print('mca',[p.relative_to(H/'dimensions').as_posix().replace('minecraft/','') for p in H.rglob('*.mca') if time.time()-p.stat().st_mtime<3600*14 and not (BK/p.name).exists()])
print(json.load(open(WS/'Editing/29-6/바이옴목록.json',encoding='utf8')).__class__)
for n,(x0,x1,z0,z1) in AREA.items():
    m=(c[:,0]>=x0)&(c[:,0]<x1)&(c[:,2]>=z0)&(c[:,2]<z1); print('=====',n,m.sum()); print('없앤 것',collections.Counter(b[m].tolist()).most_common(70)); print('넣은 것',collections.Counter(a[m].tolist()).most_common(110))
m=np.zeros(len(c),bool)
for (x0,x1,z0,z1) in AREA.values(): m|=(c[:,0]>=x0)&(c[:,0]<x1)&(c[:,2]>=z0)&(c[:,2]<z1)
print('구역 밖',(~m).sum(),c[~m][:5])
BE=json.load(open(HERE/'엔티티차이.json',encoding='utf8')); print(len(BE),collections.Counter(q[1] for q in BE)); print(BE[:3])
