from 도구 import *
L=[('가',2262,2298,2155,2205,11),('나',3678,3722,1535,1565,5),('다',1225,1255,4268,4292,-9),('라',2198,2222,2589,2611,5),('마',3219,3245,3720,3740,-6),('바',4162,4198,2721,2747,-12)]
for k,x0,x1,z0,z1,y in L:
    b=(x0-14,x1+15,z0-14,z1+15,y-22,y+34); V=rdw(*b); O=(b[0],b[4],b[2]); n=names(V); a=TT['art'][V]; g=hmap(V,O); ins=np.s_[:,14:-14,14:-14]
    print(k,(x0,z0),f'{x1-x0}x{z1-z0}',collections.Counter(n[ins][~TT['air'][V[ins]]&(np.arange(b[4],b[5])[:,None,None]>=y-3)].tolist()).most_common(14)); yy=np.nonzero(np.isin(n,['tuff_bricks','cracked_tuff_bricks','polished_tuff','chiseled_tuff_bricks','mossy_stone_bricks','stone_bricks','cobbled_deepslate','deepslate_tiles']).any((1,2)))[0]; print('   벽돌 높이',yy.min()+b[4] if len(yy) else None,yy.max()+b[4] if len(yy) else None,'둘레 땅',int(np.median(np.r_[g[:8].ravel(),g[-8:].ravel()])))
