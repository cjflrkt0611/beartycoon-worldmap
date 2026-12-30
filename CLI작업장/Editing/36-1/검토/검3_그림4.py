exec(open('검토/검3_공.py',encoding='utf8').read())
I=[]
for n,t,e,l,fv in((2,'던2 동쪽 비탈',(1036,-5,2914),(1044,-5,2905),85),(9,'던9 뜬 응회암',(2889,-23,1626),(2885,-19.5,1620.5),60),(9,'던9 북쪽 드러난 빛 블록',(2878,-13,1592),(2878,-10,1605),75)):
    O,V,B,ch=싣기(n); w=걸(V,O); k=w.snap((e[0],e[1],e[2])); 찍기(V,O,[(t+f' ({k[0]},{k[2]:g},{k[1]})',(float(k[0]),float(k[2])+1.62,float(k[1])),tuple(map(float,l)),fv)],'검3_임.png',None,1,(900,570),False,1); I.append(Image.open(PV/'검3_임.png').copy())
(PV/'검3_임.png').unlink(); W_=Image.new('RGB',(900,1710)); [W_.paste(q,(0,570*i)) for i,q in enumerate(I)]; W_.save(PV/'검3_확대.jpg',quality=88)
