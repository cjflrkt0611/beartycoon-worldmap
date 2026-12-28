from 도구 import *
V,O=rd('_숲마을.npz'); h=hmap(V,O)
def e(x,z,u): return (x,int(h[z-O[2],x-O[0]])+u,z)
if __name__=='__main__':
    n=names(V)
    for x,z in((1356,2696),(1358,2713),(1376,2727),(1388,2782),(1395,2763)): b=n[:,z-O[2]-3:z-O[2]+4,x-O[0]-3:x-O[0]+4]; print((x,z),[(k,c) for k,c in collections.Counter(b[25:60].ravel().tolist()).most_common(14) if k not in('air','stone','dirt')])
    eyes(V,O,[('광장에서 북쪽',e(1405,2778,3),e(1405,2750,4),85),('굴 앞에서',e(1369,2749,3),e(1395,2768,3),85),('하늘에서',(1450,55,2830),(1395,-8,2755),60),('서쪽 길',e(1356,2783,3),e(1395,2773,3),85)],'_숲눈전.png')
