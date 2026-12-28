import json,os; H=os.path.dirname(os.path.abspath(__file__)); R=[]
for i in range(4): R+=json.load(open(f'{H}/_계단{i}.json',encoding='utf8'))
R=[r for r in R if r[1]<=max(3,r[0]*.35)]; seen=set(); R.sort(key=lambda r:-r[0]); print('건물재가 둘레에 거의 없는 계단·반블록 덩이',len(R))
for r in R[:60]:
    k=(r[2][0],r[3][0],r[4][0])
    if k in seen: continue
    seen.add(k); print(r[0],'건물재',r[1],'x',r[2],'y',r[3],'z',r[4],r[5])
