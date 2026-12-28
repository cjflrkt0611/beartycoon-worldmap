from 공 import *
b=(3060,3240,3170,3295,78,165); V=rdw(*b); O=(b[0],b[4],b[2]); V=put(V,O,sys.argv[1].split(',')) if len(sys.argv)>1 else V; nm=names(V)
Z=np.load('_마을뜬.npz'); p,n=Z['p'],Z['n']
if len(sys.argv)<2:
    # 노점별로 묶기
    m=n!='moss_carpet'; q=p[m]; t=n[m]; import scipy.cluster.hierarchy as H; k=H.fcluster(H.linkage(q[:,[2,1]].astype(float),'single'),7,'distance')
    for i in range(1,k.max()+1): w=q[k==i]; print('묶음',i,'칸',len(w),'x',w[:,2].min(),w[:,2].max(),'y',w[:,0].min(),w[:,0].max(),'z',w[:,1].min(),w[:,1].max(),dict(collections.Counter(t[k==i].tolist())))
    for y in range(132,124,-1): print(y,[' '.join(x[:9].ljust(9) for x in nm[y-O[1],z-O[2],3225-O[0]:3232-O[0]]) for z in(3229,3228)][0])
    for y in range(132,124,-1): print('z3228',y,' '.join(x[:9].ljust(9) for x in nm[y-O[1],3228-O[2],3225-O[0]:3232-O[0]]),'| z3229',' '.join(x[:7].ljust(7) for x in nm[y-O[1],3229-O[2],3225-O[0]:3232-O[0]]))
    for z in(3286,3288): 
        for y in range(152,142,-1): print('탑',z,y,' '.join(x[:8].ljust(8) for x in nm[y-O[1],z-O[2],3151-O[0]:3162-O[0]]))
eyes(V,O,[('노점 1',(3117,94.2,3256.5),(3117,92.5,3251),65),('노점 2',(3125.5,94.2,3260),(3129,92.5,3255),65),('천막(3069,91,3177)',(3076,94,3184),(3070,92.5,3178),65),('우물 지붕',(3222.6,128.3,3224.5),(3228,129,3231),80),('탑 꼭대기 (3153,147,3284)',(3172,156,3302),(3157,148,3288),55),('노점 3',(3082,94,3242),(3078,92.5,3237),65)],f'_뜬셋_{"후" if len(sys.argv)>1 else "전"}.png')
