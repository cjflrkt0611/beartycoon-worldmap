import sys
p = sys.argv[1]; s = open(p, encoding='utf8').read()
for a in ['서봉 정상', '77칸)', "높이바뀐열\"]}", '남쪽 끝)']:
    s = s.replace(a+chr(10), a+chr(92)+'n')
open(p, 'w', encoding='utf8').write(s)
