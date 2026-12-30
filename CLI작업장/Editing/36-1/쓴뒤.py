"""정본에서 다시 읽어 잼과 그림: python 쓴뒤.py 광N. 포탈 자리·걸어서 닿음·뜬 것 + 정본을 읽어 그린 정면 그림"""
import sys; _n=sys.argv[1]; from 틀 import *
Q={'광1':((3241,90,3240),'north',(3234,90,3225)),'광3':((1136,-8,2523),'north',(1140,-8,2492)),'광4':((4974,-5,2865),'south',(4984,-5,2895)),'광5':((1110,43,1228),'west',(1050,41,1240)),'광6':((5037,45,1999),'west',(5008,24,2010)),'광7':((4054,-14,505),'west',(4030,-14,500)),'광8':((3311,-7,5210),'east',(3335,-13,5215)),'광9':((1868,-5,4467),'east',(1895,-10,4470)),'광10':((2861,-3,1370),'north',(2861,3,1335))}[_n]
(x,y,z),fc,S=Q; R=66 if _n=='광5' else 50; O=(x-R,max(-64,y-32),z-R); V=rdw(x-R,x+R+1,z-R,z+R+1,O[1],y+48); l=L_(V,O,x,y,z,fc); 
V0=V.copy(); d=np.load(f'합_{_n}.npz'); c=d['c']-np.array(O); b=[]; 
for k in d['keys']: k=str(k); b.append(io.REG.get(k.split('[')[0].split(':')[-1],**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {})))
b=np.array(b); assert (V[c[:,1],c[:,2],c[:,0]]==b[d['a']]).all(),'정본이 목록과 다름'; V0[c[:,1],c[:,2],c[:,0]]=b[d['b']]
r,D=걷기(V,O,S,{'포탈 자리':l.w(0,0,2),'굴 안쪽':l.w(0,0,8)}); _,D0=걷기(V0,O,S,{}); ch=V!=V0; lost=[k for k in D0 if k not in D and not ch[max(0,k[0]-3):k[0]+3,k[1]-1:k[1]+2,k[2]-1:k[2]+2].any()]
bad=[(u,h,v) for u in range(-2,3) for v in range(0,5) for h in range(0,6) if u*u+(v-2)**2<=1.7**2 and not l.air(u,h,v)]; f=뜬것(V,V0,O)
print(_n,'포탈 자리',l.w(0,0,2),'막힘',bad,'빈 바닥',[(u,v) for u in(-1,0,1) for v in(1,2,3) if l.soft(u,-1,v)],'걸음',r,'끊긴 칸',len(lost),'뜬 것',len(f))
if _n=='광5':
    찍기(V,O,[('광5 정본',tuple(np.array(l.w(1,1.8,-21),float)),tuple(np.array(l.w(0,10,0),float)),94)],f'_쓴_{_n}.png',cols=1,cave=True)
else: 찍기(V,O,[눈자리(l,O,_n+' 정본',7 if _n=='광1' else 0,-18 if _n!='광6' else -12,(7,5.5,0) if _n=='광1' else (0,9,0),94)],f'_쓴_{_n}.png',cols=1,cave=_n=='광1')
