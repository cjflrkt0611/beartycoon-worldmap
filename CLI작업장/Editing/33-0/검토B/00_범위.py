from 공B import *
for t in ['늪달문','늪온실','늪탑','산장호수','산장골짜기','베른기둥','기계철거','바람벽']:
    c,b,a=chg(t); lo,hi=c.min(0),c.max(0); print('==',t,len(c),'x',lo[0],hi[0],'y',lo[1],hi[1],'z',lo[2],hi[2]); print('  전',cnt(names(b),12)); print('  후',cnt(names(a),16))
    if t=='바람벽':
        r=collections.Counter(map(tuple,(c[:,[0,2]]//128*128).tolist())); print(len(r),sorted(r.items()))
