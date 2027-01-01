"""자리마다 마을에서 걸어올 때 꼭 지나야 하는 가장 가파른 곳(7칸 안 높낮이). python 편한길.py → 본/가파름.npy"""
import sys,os,json,math,subprocess; H=os.path.dirname(os.path.abspath(__file__)); import numpy as np, scipy.ndimage as ND
from concurrent.futures import ThreadPoolExecutor; T=sys.argv[1]
Z=np.load(H+'/../35-0/판독_전체_20261229.npz',allow_pickle=True); g=Z['ground'].astype(np.int16); f=Z['fluid'].astype(np.int16); h=np.maximum(g,f); r=ND.maximum_filter(h,7)-ND.minimum_filter(h,7); lava=Z['lava']
시작='3145,3350;3065,4495;3145,5090;3860,5330;3600,4500;4800,1850;5354,1500;4384,1958;5076,2300;4950,2279;5161,2237'   # 바람 고원은 폭포 동굴·다리로 오르므로 고원 위도 시작점
def 한(t):
    k=h.copy(); k[lava|(r>t)]=-999; k.astype('<i2').tofile(f'{T}/h{t}'); subprocess.run(['java','-Xmx1500m',H+'/Walk.java',f'{T}/h{t}',시작,f'{T}/r{t}','1','3'],capture_output=True); return t,np.fromfile(f'{T}/r{t}',np.uint8).reshape(6000,6000)==3
S=np.full((6000,6000),99,np.uint8)
with ThreadPoolExecutor(3) as p:
    for t,m in p.map(한,(3,4,5,6,7,9)): S=np.minimum(S,np.where(ND.binary_dilation(m,iterations=2),t,99).astype(np.uint8))
np.save(H+'/본/가파름.npy',S); J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8')); import collections; C=collections.defaultdict(list)
for p in('40-1','49-0','50-0'):
    for i,s in J(p).items(): x,y,z=s['곰자리'][:3]; C[int(S[int(z),int(x)])].append((int(i),s.get('지역','')[:4] if p=='50-0' else p,round(y)))
for t in sorted(C): print(t,len(C[t]),C[t] if t>4 else '')
from PIL import Image; Image.MAX_IMAGE_PIXELS=None; a=np.asarray(Image.open(H+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB').resize((1500,1500))).astype(float); m=S[2::4,2::4]; 
for lo,c in((5,(240,200,40)),(6,(240,130,20)),(7,(220,30,30)),(99,(120,0,120))): q=(m>=lo) if lo==99 else (m==lo) if lo<7 else (m>=7)&(m<99); a[q]=a[q]*.45+np.array(c)*.55
Image.fromarray(a.astype(np.uint8)).save(H+'/본/가파름.jpg',quality=88)
