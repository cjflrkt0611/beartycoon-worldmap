from 도구 import *
def sec(V,O,axis,q,r,y0,y1):
    n=names(V)
    print(axis,q)
    for y in range(y1,y0-1,-1):
        s=''
        for u in r:
            x,z=(q,u) if axis=='x' else (u,q); m=n[y-O[1],z-O[2],x-O[0]]
            s+='.' if m in('air','cave_air') else '~' if 'water' in m else 'L' if 'leaves' in m else 'W' if m.endswith(('_log','_wood')) else 'g' if m in('grass_block','moss_block') else 'd' if m in('dirt','coarse_dirt','rooted_dirt','gravel') else 's' if m in('stone','andesite','cobblestone','mossy_cobblestone','tuff','stone_bricks','mossy_stone_bricks','diorite','calcite') else "'" if TT['plant'][V[y-O[1],z-O[2],x-O[0]]] else '?'
        print(f'{y:>4}',s)
if __name__=='__main__':
    k=sys.argv[1]
    if k=='1':
        b=(4290,4350,1945,2005,-20,45); V=rdw(*b); O=(b[0],b[4],b[2])
        for x in(4306,4312,4316,4322,4330): sec(V,O,'x',x,range(1952,2000),-10,16)
    else:
        b=(5315,5380,2225,2300,-20,45); V=rdw(*b); O=(b[0],b[4],b[2])
        for z in(2274,2266,2260,2255,2250,2244): sec(V,O,'z',z,range(5322,5372),-11,16)
