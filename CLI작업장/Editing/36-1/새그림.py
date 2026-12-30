"""정본에서 읽어 사용자에게 보낼 그림: 새 광6과 가운데 레일 아홉 곳"""
from 틀 import *
Q={'광1 물레방아':((3241,90,3240),'north'),'광3 고목 뿌리':((1136,-8,2523),'north'),'광4 태양 신전':((4974,-5,2865),'south'),'광5 용광로':((1110,43,1228),'west'),'광6 쌍풍차(새 자리)':((4310,-7,1928),'west'),'광7 빙벽':((4054,-14,505),'west'),'광8 해문':((3311,-7,5210),'east'),'광9 버섯':((1868,-5,4467),'east'),'광10 결정궁':((2861,-3,1370),'north')}
I=[]
for i,(n,((x,y,z),fc)) in enumerate(Q.items()):
    O=(x-45,y-14,z-45); V=rdw(x-45,x+46,z-45,z+46,y-14,y+50); l=L_(V,O,x,y,z,fc); c=n[:2] in('광1','광5') and not n.startswith('광10'); 
    e=(0,3.2,-19) if n[:3]!='광10' else (0,5.2,-17)
    찍기(V,O,[(n,tuple(float(q) for q in l.w(*e)),tuple(float(q) for q in l.w(0,3.8,2)),72)],f'_r{i}.png',cols=1,cave=c,size=(640,420)); I.append(PV/f'_r{i}.png')
W=Image.new('RGB',(1920,1260)); [W.paste(Image.open(f),(i%3*640,i//3*420)) for i,f in enumerate(I)]; W.save(PV/'레일_가운데_아홉곳.jpg',quality=88); [f.unlink() for f in I]
