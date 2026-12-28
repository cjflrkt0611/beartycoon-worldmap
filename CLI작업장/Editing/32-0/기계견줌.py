from 도구 import *
from 기계목록 import M
BK=Path('../../백업/15-0/가운데들_전/region'); I=Image.new('RGB',(3*300,3*300)); 
for k,(x,z) in enumerate(M):
    x0,z0=x-50,z-50; V=rdw(x0,x0+100,z0,z0+100,-60,200); A=CC.C.load_box(BK,x0,x0+100,z0,z0+100,-60,319)[:379]; O=(x0,-60,z0); h=hmap(V,O); a=hmap(A,O); zz,xx=np.mgrid[z0:z0+100,x0:x0+100]; r=np.hypot(xx-x,zz-z); far=(r>40); d=(a-h)[far]; md=collections.Counter(d.tolist()).most_common(4)
    s=md[0][0]; df=h+s-a; dif=(np.stack([A[np.clip(h+s+60+q,0,378),zz-z0,xx-x0]!=V[h+60+q,zz-z0,xx-x0] for q in(0,)]).any(0)); near=ND.binary_dilation(np.zeros(1)) if 0 else None
    print(k+1,'낮춤',md,'먼 곳 다른 높이',int((df[far]!=0).sum()),'/',int(far.sum()),'가운데 다른 높이',int((df[r<34]!=0).sum()), '고리30-40',int((df[(r>30)&(r<40)]!=0).sum()))
    im=np.zeros((100,100,3),np.uint8)+60; im[df>0]=(220,90,60); im[df<0]=(70,120,230); im[(df==0)&dif]=(120,120,60); I.paste(Image.fromarray(im).resize((296,296),0),((k%3)*300,(k//3)*300))
I.save(PV/'_기계견줌.png')
