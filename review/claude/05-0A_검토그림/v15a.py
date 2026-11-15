import os, sys, hashlib, json, glob, numpy as np
from multiprocessing import Pool
B = os.path.join(os.path.expanduser('~'), 'Desktop', '베어타이쿤 월드맵'); C = os.path.join(B, 'CLI작업장')
sys.path.insert(0, os.path.join(C, 'Source'))
import b31_io as io
D = os.path.dirname(os.path.abspath(__file__))
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
W = os.path.join(C, '월드', 'BearTycoon_W07_6000'); R = os.path.join(W, 'dimensions', 'minecraft', 'overworld')
BK = os.path.join(C, '백업', '05-0시험')
OB = os.path.join(B, '통합월드_W07', 'Minecraft', 'BearTycoon_W07_6000')
def lst(p):
    d = {}
    for l in open(p, encoding='utf-8'):
        q = l.rstrip('\n').split('\t')
        if len(q) >= 3: d[q[0]] = q[-1]
    return d
if __name__ == '__main__':
    ws = lst(os.path.join(C, 'QA', '리전해시_작업장월드.txt')); orig = lst(os.path.join(C, 'QA', '리전해시_원본W07.txt'))
    bad = [k for k, v in orig.items() if h(os.path.join(OB, 'level.dat') if k == 'level.dat' else os.path.join(OB, 'dimensions', 'minecraft', 'overworld', *k.split('/'))) != v]
    print('원본 바뀐 파일', bad)
    diff = [k for k, v in ws.items() if h(os.path.join(W, 'level.dat') if k == 'level.dat' else os.path.join(R, *k.split('/'))) != v]
    lstf = set(l.strip() for l in open(os.path.join(C, '산출물', '05-0A_변경리전.txt')) if l.strip())
    print('04-1B 직후 대비 바뀐 파일', diff)
    print('목록과 같음', set(k.split('/')[-1] for k in diff if k.startswith('region/')) == lstf)
    print('백업', sorted(os.listdir(BK)), '백업=04-1B 직후 해시', all(h(os.path.join(BK, f)) == ws['region/' + f] for f in os.listdir(BK)))
