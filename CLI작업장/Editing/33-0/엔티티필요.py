import numpy as np, collections, json
L=['용암잇기','등줄이기','신전새얼굴','숲동선','입구길1','입구길2','32-0/합_출구2손질','풍화바위_서','풍화바위_북서','풍화바위_북동','풍화바위_남동','풍화바위_남','분수깃발']+['폐허_'+k for k in '가나다라마바']
W=('campfire','chest','barrel','sign','banner','head','skull','bell','furnace','shulker','bed','pot','bookshelf','shelf','beacon','brewing','enchant','lectern','hopper','dispenser','dropper','jukebox','spawner','conduit','sculk','golem','command','smoker','comparator','daylight','structure')
for f in L:
    p=('../'+f if '/' in f else '합_'+f)+'.npz'; d=np.load(p,allow_pickle=True); K=[str(k) for k in d['keys']]; o={}
    for w,q in (('빠짐','b'),('놓임','a')):
        c=collections.Counter(d[q].tolist()); o[w]={K[i][:60]:n for i,n in c.items() if any(x in K[i].split('|')[0].split('[')[0] for x in W) and 'brick' not in K[i][:4]}
    print(f,o)
