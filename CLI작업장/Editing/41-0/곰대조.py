import json,numpy as np
d=np.load('합_물길동굴.npz')['c']; J=json.load(open('../40-1/자리.json',encoding='utf8')); print(type(J).__name__,len(J),str(J)[:700])
from scipy.spatial import cKDTree
T=cKDTree(d); R=[]
def walk(o,p):
    if isinstance(o,(list,tuple)):
        if len(o)>=3 and all(isinstance(q,(int,float)) for q in o[:3]) and 2400<o[0]<3900 and 2600<o[2]<3750: R.append((p,o[:3]))
        else: [walk(v,p+f'/{i}') for i,v in enumerate(o)]
    elif isinstance(o,dict):
        if all(k in o for k in 'xyz'): R.append((p,[o['x'],o['y'],o['z']]))
        [walk(v,p+'/'+str(k)) for k,v in o.items()]
walk(J,''); D=sorted((round(float(T.query([a[0]-.5,a[1],a[2]-.5])[0]),1),p,a) for p,a in R); print(len(R)); [print(q) for q in D[:14]]
