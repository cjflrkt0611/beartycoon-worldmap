import sys; from 틀 import *
def 층(V,O,y,x0,x1,z0,z1,f,s=9):
    C={}; I=np.zeros((z1-z0,x1-x0,3),np.uint8)
    for z in range(z0,z1):
        for x in range(x0,x1):
            n=io.REG.names[V[y-O[1],z-O[2],x-O[0]]]
            if n not in C:
                try: C[n]=(255,255,255) if n in('air','cave_air') else tuple((GD.alb(n,False)[...,:3].mean((0,1))*(255 if GD.alb(n,False).max()<=1.01 else 1)).astype(int))
                except Exception: C[n]=(255,0,255)
            I[z-z0,x-x0]=C[n]
    im=Image.fromarray(I).resize(((x1-x0)*s,(z1-z0)*s),0); d=ImageDraw.Draw(im)
    for x in range(x0-x0%10+10,x1,10): d.line([((x-x0)*s,0),((x-x0)*s,im.height)],fill=(255,80,80)); d.text(((x-x0)*s+2,1),str(x),fill=(255,0,0))
    for z in range(z0-z0%10+10,z1,10): d.line([(0,(z-z0)*s),(im.width,(z-z0)*s)],fill=(255,80,80)); d.text((1,(z-z0)*s+1),str(z),fill=(255,0,0))
    d.text((40,20),f'y={y}',fill=(0,0,255)); return im
w=sys.argv[1]
if w=='8':
    b=(1715,1790,4795,4885,50,110); O=(b[0],b[4],b[2]); V=rdw(*b); I=[층(V,O,y,1716,1788,4798,4884,'',9) for y in(63,65,70)]; W=Image.new('RGB',(sum(i.width for i in I)+20,I[0].height)); x=0
    for i in I: W.paste(i,(x,0)); x+=i.width+10
    W.save(PV/'_층8.png'); 찍기(V,O,[('서쪽 곁방 남쪽으로',(1734,65,4838),(1732,68,4856),85),('서쪽 곁방 벽',(1737,65,4846),(1728,69,4846),88),('동쪽 곁방 벽',(1765,65,4846),(1774,69,4846),88),('남쪽 끝',(1751,66,4858),(1751,71,4878),88),('서쪽 날개',(1745,65,4838),(1728,68,4838),85),('남서',(1745,66,4862),(1735,69,4872),88)],'_보8c.jpg',None,2,(720,450),True)
if w=='3':
    b=(4930,5006,3398,3480,-10,60); O=(b[0],b[4],b[2]); V=rdw(*b); 찍기(V,O,[('북쪽 방 들어서서',(4968,7,3444),(4968,11,3410),85),('북쪽 방 서쪽',(4975,7,3426),(4948,10,3426),85),('북쪽 방 뒤돌아',(4968,8,3411),(4968,10,3444),85),('북쪽 방 끝벽',(4968,7,3424),(4968,11,3407),80)],'_보3c.jpg',None,2,(720,450),True)
    im=층(V,O,7,4932,5004,3400,3478,'',10); im.save(PV/'_층3.png')
if w=='9':
    b=(2820,2930,1555,1660,-45,50); O=(b[0],b[4],b[2]); V=rdw(*b); so=TT['air'][V]|TT['plant'][V]; T=np.where(so.all(0),0,V.shape[0]-1-np.argmax(~so[::-1],0))+O[1]+1
    print('z\\x '+''.join(f'{x:4d}' for x in range(2856,2904,3))); [print(z,''.join(f'{T[z-O[2],x-O[0]]:4d}' for x in range(2856,2904,3))) for z in range(1578,1632,3)]
    r,D=걷기(V,O,(2874,-12,1605),{}); print('운석 위에서 이어지는',len(D))
    P=np.array(list(D)); print(P.min(0)+[O[1],O[2],O[0]],P.max(0)+[O[1],O[2],O[0]])
    lo=[(int(T[z-O[2],x-O[0]]),x,z) for x in range(2850,2905) for z in range(1580,1632)]; print(sorted(lo)[:5])
    E=lambda x,z:(x,T[z-O[2],x-O[0]]+1.7,z)
    찍기(V,O,[('구덩이 남쪽 바닥에서',E(2882,1628),(2874,-16,1606),85),('남서쪽 바닥',E(2866,1600),(2874,-18,1590),88),('위에서',(2868,35,1650),(2874,-18,1605),65),('위 서쪽',(2830,30,1600),(2876,-18,1605),65)],'_보9c.jpg',None,2,(720,450),False)
