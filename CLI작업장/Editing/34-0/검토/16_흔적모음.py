import json,glob
R=[]
for f in glob.glob('_흔적*.json'): R+=json.load(open(f,encoding='utf8'))
print('덩이',len(R)); R.sort(key=lambda r:(r['z'][0]//150,r['x'][0]))
for r in R: print(r['n'],r['vis'],'x%d-%d y%d-%d z%d-%d'%(*r['x'],*r['y'],*r['z']),' '.join(f'{a}:{b}' for a,b in r['c']))
