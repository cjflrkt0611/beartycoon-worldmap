"""1호 왕묘 방향 퍼즐 액자 4개만 개체 파일에서 뺌(백업 먼저)"""
import sys,struct,shutil,os; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source')); import b31_io as io, b94_lib as L
f=L.AR.parent/'entities/r.7.4.mca'; bk=WS/'백업/15-1/23-0_던전철거_전/entities'; bk.mkdir(parents=True,exist_ok=True); (bk/f.name).exists() or shutil.copy2(f,bk/f.name)
raw=f.read_bytes(); P={}; n=0
for cx in range(3627>>4,(3722>>4)+1):
    for cz in range(2435>>4,(2541>>4)+1):
        i=(cz&31)*32+(cx&31); p=io.payload(raw,i)
        if not p: continue
        nm,r=io.parse(p)
        if 'Entities' not in r: continue
        et,arr=r['Entities'][1]; keep=[]
        for e in arr:
            x,y,z=[struct.unpack('>d',v)[0] for v in e['Pos'][1][1]]
            if e['id'][1]=='minecraft:item_frame' and 3699<=x<=3712 and -26<=y<=-23 and 2493<=z<=2506: n+=1
            else: keep.append(e)
        if len(keep)<len(arr): r['Entities']=(9,(et if keep else 0,keep)); P[i]=io.serialize(nm,r)
print('액자',n); io.write_region(f,raw,P) if P else None
