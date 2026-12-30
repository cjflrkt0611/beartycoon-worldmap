exec(open('공용.py',encoding='utf8').read())
import 그림도구 as GD
def cave(V,O,L,f,cols=2,size=(720,450)):
    GD.CAVE=True; s=GD.Sc(V,O); I=[GD.pic(s,e,l,fv,size=size,ss=1,title=t) for t,e,l,fv in L]; GD.CAVE=False
    w,h=size; W_=Image.new('RGB',(w*cols,h*(-(-len(I)//cols)))); [W_.paste(i,(q%cols*w,q//cols*h)) for q,i in enumerate(I)]; W_.save(PV/f)
