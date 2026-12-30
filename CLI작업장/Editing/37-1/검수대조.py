"""Claude Docs 내보내기(마크다운, 도구 결과 파일)의 대사를 원본과 맞춰 보고, 채워진 '고칠 말'을 뽑음. python 검수대조.py <결과 파일>"""
import re,sys,json,base64; from 마을표 import 마을
t=open(sys.argv[1],encoding='utf8').read(); m=base64.b64decode(re.search(r'"bytes_b64":"([^"]+)"',t)[1]).decode()
un=lambda s:re.sub(r'\\([^\w\s])',r'\1',s).strip(); got=[]; h=''
for l in m.split('\n'):
    if l.startswith('### '): h=l[4:]
    if l.startswith('|'):
        r=[un(c) for c in re.split(r'(?<!\\)\|',l)[1:-1]]
        if r[1]!='**대사**' and not re.fullmatch(r'[:\- ]*',r[1]): got.append((h,*r))
G=json.load(open('../../../output/37-1_시범NPC/시범NPC.json',encoding='utf8')); nm=[x['이름'] for x in 마을]; exp=[]
for v in nm+sorted({g['마을'] for g in G}-set(nm),key=lambda v:min(g['번호'] for g in G if g['마을']==v)):
    for g in (g for g in G if g['마을']==v):
        f=lambda a,t:(a+': ' if len(g['사람'])>1 else '')+t
        for b in g['말']: exp+=[f(a,t) for a,t in b['줄']]+([f"{b['선물'][1]} {b['선물'][2]}개"] if b.get('선물') else [])
        for q in g['혼잣말']: exp+=[f(a,t) for a,t in q]
print('문서',len(got),'원본',len(exp),'다른 줄',sum(a[2]!=b for a,b in zip(got,exp)))
for a in got:
    if a[3]: print(a[0],'|',a[2],'→',a[3])
