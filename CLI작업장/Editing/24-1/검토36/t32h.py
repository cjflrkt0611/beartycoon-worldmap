from rvlib import *
def gate(s,q,A,d,t=25):
    x0,z0=next((x0,z0) for c,x0,z0,*_ in d['문'] if c==q); return s.wait(lambda:s.blk(32,x0,1,A+z0,'air'),t)
def solid_live(s,g,A,d):
    for q,x0,z0,x1,z1 in d['문']:
        op=s.blk(32,x0,1,A+z0,'air')
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                for y in range(3): g.O[x,y,A+z]=[] if op else FULL
