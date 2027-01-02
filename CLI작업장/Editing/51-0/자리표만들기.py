import re,json; from 곰이름 import 이름; 옛={w:o for o,w in 이름.items()}
J={}; 지=''
for l in open('C:/Users/처리/Desktop/베어타이쿤 월드맵/review/claude/50-0_맵전체곰돌이_자리표.md',encoding='utf8'):
    if l.startswith('## '): 지=l[3:].split(' (')[0]
    c=[x.strip() for x in l.strip().strip('|').split('|')]
    if len(c)>=5 and c[0].isdigit():
        m=re.match(r'(.+?)(?:\((.+)\))?$',c[1]); J[c[0]]={'곰':옛[m[1].strip()],'곳':m[2] or '','지역':지,'퍼즐':c[2],'자리':' '.join(re.findall(r'-?[\d.]+',c[3])),'법':c[4]}
print(len(J),J['140'],J['134']); json.dump(J,open('자리표.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
