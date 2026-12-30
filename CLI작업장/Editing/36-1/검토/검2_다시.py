import sys; sys.path.insert(0,'.')
exec(open('검토/공.py',encoding='utf8').read())
a=(1040,1135,1195,1262,28,75); O=(1040,28,1195); V=rdw(*a); BK=Path('../../백업/15-1/36-1_고침2_전'); BK=BK/'region' if (BK/'region').exists() else BK; B0=CC.C.load_box(BK,*a)[:V.shape[0],:V.shape[1],:V.shape[2]]
for t,U in(('고치기 전',B0),('지금 정본',V)):
    D,E=걸음판(U,O,[(1101,43,1230)],99); print(t,'난간 위 닿는 자리',sum(1 for k in D if k[2]%1==.5 and k[2]+O[1]>=44.5 and 1085<=k[1]+O[0]<=1106 and 1236<=k[0]+O[2]<=1241),'포탈 닿음',any(k[1]+O[0]==1112 and k[0]+O[2]==1228 for k in D))
