import sys; from 보기 import *
L=[('물가',(3493,-9,2546),(3515,-10,2553),70),('과수',(3489,3,3703),(3482,0.5,3696),60),('과수',(3488,1.6,3685),(3486,0,3675),75),('바위숲',(2731,-1.2,2643),(2721,-2,2645),80)]
def w(a):
    k,e,l,f=a; d=np.load(H44+f'/본/_{k}.npz',allow_pickle=True); V=GD.ids([str(q) for q in d['keys']])[d['V']]; return 그림(V,[int(v) for v in d['O']],e,l,f,(900,560),2,sun=(-.45,.62,.6))
if __name__=='__main__':
    with Pool(4) as p: R=p.map(w,L,chunksize=1)
    I=Image.new('RGB',(1806,1126)); [I.paste(o,(i%2*903,i//2*563)) for i,o in enumerate(R)]; I.save(sys.argv[1],quality=90)
