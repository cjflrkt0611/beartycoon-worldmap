import sys,glob,collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b31_io as io
from multiprocessing import Pool
B=r'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/백업/높이낮춤_전/BearTycoon_W07_건축배치/dimensions/minecraft/overworld/region/'
def one(f):
    c=collections.Counter(); raw=open(f,'rb').read()
    for i in range(1024):
        p=io.payload(raw,i)
        if not p: continue
        for b in io.parse(p)[1]['block_entities'][1][1]:
            x,y,z=io.gint(b,'x'),io.gint(b,'y'),io.gint(b,'z')
            if y-48<-59: c[(b['id'][1], 0<=x<6000 and 0<=z<6000)]+=1
    return c
if __name__=='__main__':
    t=collections.Counter()
    with Pool(10) as p:
        for c in p.imap_unordered(one, glob.glob(B+'*.mca')): t+=c
    print(t)
