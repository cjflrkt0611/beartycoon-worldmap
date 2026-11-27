import json,os
S=r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\agent2'
R=json.load(open(os.path.join(S,'검사결과.json'),encoding='utf-8'))['건물']
raw=json.load(open(os.path.join(S,'raw_all.json'),encoding='utf-8'))
dead=('bt_wind3_','bt_wind_monastery','bt_lob10_town','ultimate')
n=0;g=0;w=0
from collections import Counter
C=Counter()
for k,e in R.items():
    if k.startswith(dead): continue
    n+=1
    C[e['판정']]+=1
    m=[x for x in e['기타'] if '유리판' in x or '창 없는' in x]
    if m:
        g+=any('유리판' in x for x in m); w+=any('창 없는' in x for x in m)
        print(k,'|',e['묶음'],'|',m, raw[k]['check09'].get('창없는방예'), raw[k]['블록'])
print(n,g,w,C)
