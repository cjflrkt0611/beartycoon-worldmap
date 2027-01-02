import 곰그림 as G,numpy as np; from PIL import Image
def 그(b,nm,eye=(0,.7,2.2),at=(0,.3,0)):
    from 사람그림 import draw; from 몸 import Body
    g=lambda B:np.asarray(draw(None,None,B,eye,at,32,(300,300),ss=3).convert('RGB')).astype(float); z=Body(1); z.box((0,-400,0),(1,1,1),'888888','천'); A=g(b.world(0,0,0,-22,1.)); Z=g(z.world(0,0,0,0,1.)); al=np.clip((np.abs(A-Z).max(2)-3)/14,0,1)*255
    I=Image.fromarray(np.dstack([A,al]).astype('uint8'),'RGBA'); bb=Image.fromarray((al>40).astype('uint8')*255).getbbox(); I.crop(bb).save(G.OUT+'../'+nm); print(nm,bb)
if __name__=='__main__':
    import 소품; 그(소품.방울(),'방울.png')
    from 몸 import Body,mix; b=Body(28); b.box((0,2,0),(10.5,1.3,5),'6f8f5a','천')
    for s in(-1,1): b.box((s*3.9,4.3,0),(4,4.2,2),'a8744a','털',(0,0,-s*12)); b.box((s*3.9,4.1,1.),(2.2,2.4,.4),'e9b9a0','털',(0,0,-s*12))
    그(b,'귀띠.png',(0,.55,1.7),(0,.17,0))
    b=Body(28); [b.box(*q) for q in(((0,1,0),(11,2,10),'6d8f45','잎'),((-2,2.3,1),(6,1.4,6),'7fa352','잎'),((3,2.2,-2),(4,1.2,4),'8bb05c','잎'),((-3.6,3.5,0),(1,1.6,1),'d9c6e0','천'),((2.6,3.4,2),(1,1.4,1),'f3ecd0','천'))]; 그(b,'이끼.png',(0,.75,1.7),(0,.1,0))
    b=Body(28); c='8a5a34'; [b.box(*q) for q in(((0,1.2,0),(12,2.2,12),c,'나무'),((0,3,0),(10,2,10),mix(c,.92),'나무'),((0,4.6,0),(6.6,1.6,6.6),mix(c,.85),'나무'),((0,6.4,0),(1.5,2.6,1.5),'5f4126','나무',(0,0,14)))]; 그(b,'도토리.png',(0,.75,1.9),(0,.2,0))
