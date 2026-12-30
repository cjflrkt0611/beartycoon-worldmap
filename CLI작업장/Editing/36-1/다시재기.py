"""쓴 뒤 정본에서: 레일이 가운데로 곧게 이어지는지, 포탈 자리, 걸어서 닿음. 옛 광6 자리가 스냅숏과 같은지"""
from 틀 import *
Q={'광1':((3241,90,3240),'north',(3234,90,3225)),'광3':((1136,-8,2523),'north',(1140,-8,2492)),'광4':((4974,-5,2865),'south',(4984,-5,2895)),'광5':((1110,43,1228),'west',(1050,41,1240)),'광6':((4310,-7,1928),'west',(4262,1,1948)),'광7':((4054,-14,505),'west',(4030,-14,500)),'광8':((3311,-7,5210),'east',(3335,-13,5215)),'광9':((1868,-5,4467),'east',(1895,-10,4470)),'광10':((2861,-3,1370),'north',(2861,3,1335))}
for n,((x,y,z),fc,S) in Q.items():
    R=64; O=(x-R,max(-64,y-24),z-R); V=rdw(x-R,x+R+1,z-R,z+R+1,O[1],y+34); l=L_(V,O,x,y,z,fc)
    tr=[v for v in range(-12,14) if l.g(0,0,v)=='rail']; side=[(u,v) for u in(-3,-2,-1,1,2,3) for v in range(-8,14) if l.g(u,0,v)=='rail']; br=[u for u in range(-12,13) if l.g(u,0,-9)=='rail']; sh=sorted({io.REG.keys[int(V[l.idx(0,0,v)])].split('shape=')[1].split(',')[0] for v in tr})
    bad=[(u,h,v,l.g(u,h,v)) for u in range(-2,3) for v in range(0,5) for h in range(0,6) if u*u+(v-2)**2<=1.7**2 and not l.air(u,h,v) and l.g(u,h,v)!='rail']; r,_=걷기(V,O,S,{'포탈':l.w(0,0,2)})
    print(n,'가운데 레일',tr[0],'~',tr[-1],len(tr)==tr[-1]-tr[0]+1,'옆 줄',side,'갈래',br,sh,'| 포탈 자리',l.w(0,0,2),'막힘',bad,'바닥',l.g(0,-1,2),'걸음',r['포탈'])
b=(5010,5075,1965,2035,18,92); A=rdw(*b); sn=Path('../../../output/월드정본/BearTycoon_W07_건축배치_정본_20261230_1839/dimensions/minecraft/overworld/region'); B=CC.C.load_box(sn,*b)[:A.shape[0],:A.shape[1],:A.shape[2]]; d=A!=B; print('옛 자리: 짓기 전과 다른 칸',int(d.sum()),collections.Counter(names(A[d]).tolist()))
