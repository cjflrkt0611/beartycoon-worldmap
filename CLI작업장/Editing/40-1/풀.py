"""소품 자리의 발밑과 그 칸의 풀(키 큰 풀·꽃에 가리나), 16번 평면"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; os.chdir(H+'/../37-1'); from 읽기 import *; from 팩 import 자리읽기; 자=자리읽기(); from multiprocessing import Pool
def f(i):
    s=자[i]; P=[('곰',s['곰자리'])]+[(k,p) for k in('길','등','꽃') for p in s.get(k,[])]+[(k,s[k]) for k in('돌','그루터기','물건','본','판') if k in s]; x0=int(min(p[0] for _,p in P))-5; x1=int(max(p[0] for _,p in P))+6; z0=int(min(p[2] for _,p in P))-5; z1=int(max(p[2] for _,p in P))+6; y=int(s['곰자리'][1]); G=땅(x0,x1,z0,z1,y-14,y+14); ox,oy,oz=G.o; n=G.nm; R=[]
    for k,p in P:
        a,b,c=int(p[1])-oy,int(p[2])-oz,int(p[0])-ox; here,un=n[G.V[a,b,c]],n[G.V[a-1,b,c]]; bad=here in('tall_grass','large_fern','wheat','peony','rose_bush','lilac','sunflower') or (k=='꽃' and i==9 and un!='grass_block') or un=='wheat'
        if bad:
            B=[]
            for dz in range(-4,5):
                for dx in range(-4,5):
                    for dy in(0,-1,1):
                        q=(a+dy,b+dz,c+dx)
                        if 0<=q[1]<G.W.shape[1] and 0<=q[2]<G.W.shape[2] and G.W[q] and n[G.V[q]] in('air','short_grass','cave_air') and G.air[q[0]+1,q[1],q[2]] and n[G.V[q[0]-1,q[1],q[2]]]=='grass_block': B.append((dx*dx+dz*dz,(c+dx+ox+.5,a+dy+oy,b+dz+oz+.5)))
            R.append((i,k,p,here,un,'→',[b for _,b in sorted(B)[:3]]))
    return R
if __name__=='__main__':
    with Pool(6) as p: [print(*r) for R in p.map(f,자) for r in R]
    G=땅(3052,3082,3612,3642,98,112); G.표(103,3054,3080,3614,3640)
