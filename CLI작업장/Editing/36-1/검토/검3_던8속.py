import sys; sys.argv=['x']; exec(open('검토/검3_칸대조.py',encoding='utf8').read().split("if __name__")[0])
b=(BK/'36-1_던8_전/region/r.3.9.mca').read_bytes(); L=set(map(tuple,np.load('합_던8.npz')['c'].tolist())); n=0
for i in range(1024):
    p=pay(b,i)
    if p is None or b'beehive' not in p and b'chiseled_bookshelf' not in p: continue
    for e in nbt(p).get('block_entities',[]):
        if (e['x'],e['y'],e['z']) in L: n+=1; q={k:v for k,v in e.items() if k not in('x','y','z','id','keepPacked','components')}; print(e['id'],e['x'],e['y'],e['z'],q) if n<30 else 0
print(n)
