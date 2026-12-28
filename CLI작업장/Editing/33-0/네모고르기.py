import numpy as np, scipy.ndimage as ND, json
from PIL import Image
N=np.zeros((6144,6144),np.int16); S=N.copy(); T=np.full_like(N,-99)
from pathlib import Path
for f in Path('_네모').glob('*.npz'):
    _,a,b,_=f.name.split('.'); a,b=int(a),int(b); d=np.load(f); q=np.s_[b*512:b*512+512,a*512:a*512+512]; N[q]=d['n']; S[q]=d['s']; T[q]=d['top']
np.savez_compressed('_네모합.npz',N=N,S=S,T=T)
m=ND.binary_closing(S>=3,iterations=3); m=ND.binary_opening(m,iterations=1); l,k=ND.label(m,np.ones((3,3))); print('덩이',k); sl=ND.find_objects(l); D=json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')); R=[]
for i,s in enumerate(sl):
    h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
    if max(h,w)<26 or min(h,w)<16: continue
    q=l[s]==i+1; fill=q.mean(); t=T[s][q]; z0,x0=s[0].start,s[1].start; nm=[r['이름'] for r in D if r['자리'][0]<x0+w and r['자리'][0]+r['크기'][0]>x0 and r['자리'][2]<z0+h and r['자리'][2]+r['크기'][2]>z0]
    R.append((h*w,x0,x0+w,z0,z0+h,w,h,round(float(fill),2),int(np.median(t)),int(t.max()),int(np.median(S[s][q])),','.join(sorted(set(nm)))[:60]))
for r in sorted(R,reverse=True): print(r[1:])
