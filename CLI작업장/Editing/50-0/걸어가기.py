"""맵 전체를 땅 높이로 걸어 봄(한 걸음에 한 칸까지 오르고 세 칸까지 내려감, 물은 헤엄, 용암 막힘) → 본/닿음.npy(1 갈 수 있음, 2 돌아올 수 있음). 시작은 새벽녘 마을과 섬 마을들. 그리고 자리마다 검사. python 걸어가기.py [자리만]"""
import sys,os,json,math,subprocess,tempfile; H=os.path.dirname(os.path.abspath(__file__)); import numpy as np, scipy.ndimage as ND
def 걷기():
    Z=np.load(H+'/../35-0/판독_전체_20261229.npz',allow_pickle=True); g=Z['ground'].astype(np.int16); f=Z['fluid'].astype(np.int16); h=np.maximum(g,f); h[Z['lava']]=-999
    with tempfile.TemporaryDirectory() as T:
        h.astype('<i2').tofile(T+'/h'); print(subprocess.run(['java','-Dstdout.encoding=UTF-8','-Xmx2g',H+'/Walk.java',T+'/h','3145,3350;3065,4495;3145,5090;3860,5330;3600,4500',T+'/r','1','3'],capture_output=True,text=True,encoding='utf8').stdout); np.save(H+'/본/닿음.npy',np.fromfile(T+'/r',np.uint8).reshape(6000,6000))
if len(sys.argv)<2: 걷기()
R=np.load(H+'/본/닿음.npy'); ok=ND.binary_dilation(R==3,iterations=2); J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8')); 못=[]
for p in('40-1','49-0','50-0'):
    for i,s in J(p).items():
        L=[s['곰자리'],s['보기']]+[q for k in('길','등','꽃','북') for q in s.get(k,[])]+(s['고리'] if s['퍼즐']=='고리' else [])+[s[k] for k in('돌','가운데','그루터기','발판','앉는곳','서는자리') if k in s]
        if not all(ok[int(q[2]),int(q[0])] for q in L): 못.append(i); print(i,s.get('지역',p),s['퍼즐'],[round(v) for v in s['곰자리'][:3]],'갈 수 있음',bool(R[int(s['곰자리'][2]),int(s['곰자리'][0])]&1),'돌아올 수 있음',bool(R[int(s['곰자리'][2]),int(s['곰자리'][0])]&2))
print('걸어서 못 가는 자리',len(못))
if __name__=='__main__':
    from PIL import Image; Image.MAX_IMAGE_PIXELS=None; I=Image.open(H+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB'); 
    Image.MAX_IMAGE_PIXELS=None; a=np.asarray(I.resize((1500,1500))).astype(float); m=(R[2::4,2::4]!=3); a[m]=a[m]*.45+np.array((220,30,30))*.55; Image.fromarray(a.astype(np.uint8)).save(H+'/본/못가는땅.jpg',quality=88)
