import sys,os,collections,random,json,re; E='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Editing'; sys.path.insert(0,E+'/40-1'); from 팩 import 자리읽기; A=자리읽기()
md=open('C:/Users/처리/Desktop/베어타이쿤 월드맵/review/claude/50-0_맵전체곰돌이_자리표.md',encoding='utf8').read().splitlines(); print('\n'.join(md[:22])[:2500])
B=[v['곰'] for v in A.values()]; n=len(B); assert n==170
가=[1,2,2,3,4,5,6,7,8,8,9,9,9,9,9,9]; 가c=[sum(가[:i+1]) for i in range(len(가))]+[n]
나=[1,5,12,20,30,40,50,65,80,100,125,150,n]; 마=[1,5,12,25,40,60,80,100,120,145,n]
def 종(k): 
    s=collections.Counter(B[:k]); return sum(v>=3 for v in s.values())
pts=[1,5,10,20,30,50,80,100,130,170]; T=3000; R={q:{k:0 for k in pts} for q in '가나다마'}; gap={q:0 for q in '가나다마'}; 첫=collections.Counter(); random.seed(1)
종3={}
for t in range(T):
    random.shuffle(B); c=collections.Counter(); ev={'가':set(가c),'나':set(나),'다':set(),'마':set(마)}; cnt={q:0 for q in '가나다마'}; last={q:0 for q in '가나다마'}; g={q:0 for q in '가나다마'}; seen=0
    for k,b in enumerate(B,1):
        c[b]+=1; d=(c[b]==3); al=False
        if c[b]==1:
            seen+=1; al=seen==22
        add={'가':k in ev['가'],'나':k in ev['나'],'다':d+al+(k==n),'마':(k in ev['마'])+d+al}
        for q,a in add.items():
            if a: g[q]=max(g[q],k-last[q]); last[q]=k; cnt[q]+=a
            if k in R[q]: R[q][k]+=cnt[q]
        if al: 첫[k]+=1
    for q in g: gap[q]+=g[q]
for q in R: print(q,{k:round(v/T,1) for k,v in R[q].items()},'가장 긴 빈틈 평균',round(gap[q]/T,1))
print('22종 다 만나는 평균',sum(k*v for k,v in 첫.items())/T, '가 합',sum(가))
