import sys,re
t=sys.stdin.read(); g=lambda k:[int(v) for v in re.findall('"'+k+r'": (\d+)',t)]
print(sys.argv[1],'리전',len(g('씀')),'씀',sum(g('씀')),'불일치',sum(g('다시읽기_불일치')),'건너뜀',sum(g('건너뜀_수')), '' if len(g('씀')) else t[-400:])
