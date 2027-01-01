from 공 import *
V=np.load('_언덕상자.npy'); [io.REG.get(k.split('[')[0].split(':')[-1],**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {})) for k in json.load(open('_언덕상자_이름.json'))]
n=names(V); g=hmap(V,(3040,40,3080))
print('땅 높이 (행 z, 열 x 4칸)'); print('      '+' '.join(f'{x:4d}' for x in range(3140,3324,8)))
for z in range(3164,3232,4): print(z,' '.join(f'{g[z-3080,x-3040]:4d}' for x in range(3140,3324,8)))
j=json.load(open('../37-1/자리39.json',encoding='utf8')); k=json.load(open('../37-1/새벽녘안자리.json',encoding='utf8')); k2=json.load(open('../37-1/방랑자자리.json',encoding='utf8'))['사람']
for d in (j,k,k2):
    for a,p in d.items():
        if 3130<p[0]<3330 and 3150<p[2]<3245 and p[1]<115: print('NPC',a,p[:3])
for q in json.load(open('../39-0/앞마당_자리.json',encoding='utf8')):
    if 3130<q['x']<3330 and 3150<q['z']<3245: print(q)
# 우물 동굴 천장·바닥: x 3276..3330
l,_=ND.label((TT['air']|TT['plant']|TT['water'])[V]&(np.arange(V.shape[0])[:,None,None]<(g-42)[None])); w=l==np.bincount(l.ravel())[1:].argmax()+1; np.save('_우물굴.npy',w)
print('우물굴',w.sum())
for x in range(3212,3336,6):
    c=w[:,:,x-3040]; q=np.argwhere(c); 
    if len(q): print(x,'z',q[:,1].min()+3080,q[:,1].max()+3080,'y',q[:,0].min()+40,q[:,0].max()+40)
