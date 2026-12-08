import numpy as np, json, itertools
d=np.load("Editing/15-1/모자이크_후.npz")
hg=d['hg']; hs=d['hs']; hga=d['hga']; art=d['art']
base=np.load("Editing/15-2/조사/base4.npy")
S=[('①거인 뼈',2740,2088,'가운데들'),('②그루터기',1848,2348,'가운데들'),('③무너진 성문',2401,2557,'가운데들'),('④팔각 영묘',2134,2722,'가운데들'),
('⑦왕의 거상',1421,2633,'가운데들'),('⑧큰 구멍',3230,2324,'가운데들'),('⑤샘 단풍',2498,1410,'황혼'),('⑤샘 호박',2906,1274,'황혼'),('⑤샘 분홍',2505,1873,'황혼남'),
('⑥기계1',4742,3158,'사막'),('⑥기계2',1838,4454,'늪'),('⑥기계3',590,1406,'화산서'),('⑥기계4',3062,3758,'로비남'),('⑥기계5',4382,1118,'툰드라'),('⑥기계6',350,3134,'엘프서'),('⑥기계7',1646,350,'북해안'),('⑥기계8',5630,1838,'동해안'),('⑥기계9',5582,4070,'사막남동'),
('삼각7 봉화탑',1575,2228,'삼각'),('삼각15 표석',2421,1977,'삼각'),('삼각3 망루',1018,2302,'삼각'),('삼각1 망루',1538,3362,'삼각')]
out=[]
for n,x,z,g in S:
    r=40 if '뼈' not in n else 0
    if '뼈' in n: sl=np.s_[1870:2310,2660:2820]
    else: sl=np.s_[z-r:z+r+1,x-r:x+r+1]
    a=art[sl]; h=np.where(a,hs[sl],0); i=np.unravel_index(np.argmax(h),h.shape)
    topY=int(h[i]); b=float(base[z//4,x//4]); gz=int(hg[z,x])
    out.append(dict(이름=n,x=x,z=z,무리=g,바닥Y=gz,인공최고Y=topY,기준면=round(b),기준면위=round(topY-b),인공칸열=int(a.sum())))
for o in out: print(o)
P=[o for o in out if o['무리'] in('가운데들','삼각','황혼남') and o['이름'] not in('삼각3 망루','삼각1 망루')]
print('--- 가운데 들 소재 거리')
D=[]
for a,b in itertools.combinations(P,2):
    dd=int(np.hypot(a['x']-b['x'],a['z']-b['z'])); D.append((dd,a['이름'],b['이름']))
D.sort()
for r in D: print(r)
nn={o['이름']:min(dd for dd,a,b in D if o['이름'] in(a,b)) for o in P}
print('가장 가까운 이웃',nn)
json.dump(dict(소재=out,거리=D,가까운이웃=nn),open("Editing/15-2/조사/a3.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
