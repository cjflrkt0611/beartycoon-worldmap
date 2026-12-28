"""위그림.py <곳> <전|후> x0 x1 z0 z1 배율 이름 : 위에서 본 그림(풀·잎은 바이옴 색, 높이 음영)"""
from 공검 import *; from 위지도 import TINT,cof
def image(n,w,x0,x1,z0,z1,s,ruler=100,sh=.055):
    M=np.load(HERE/f'지도_{n}_{w}.npz'); o=M['o']; q=np.s_[z0-o[1]:z1-o[1],x0-o[0]:x1-o[0]]; nm=M['names']; sf=M['sf'][q]; b=M['bio'][q]; bn=M['bn']; col=np.array([cof(str(k)) for k in nm],np.float32); im=col[sf].copy(); D_=((145,189,89),(119,171,47)); gt=np.array([TINT.get(str(k),D_)[0] for k in bn],np.float32); ft=np.array([TINT.get(str(k),D_)[1] for k in bn],np.float32)
    g=np.isin(nm,['grass_block','short_grass','tall_grass','fern','large_fern','bush'])[sf]; l=np.isin(nm,['oak_leaves','dark_oak_leaves','jungle_leaves','acacia_leaves','mangrove_leaves','vine'])[sf]; im[g]=gt[b][g]*.86; im[l]=ft[b][l]*.72; wt=nm[sf]=='water'; im[wt]=(58,105,190)
    h=M['hs'][q].astype(float); gy,gx=np.gradient(h); S=np.clip(.92-(gx+gy)*sh,.35,1.4); im*=np.where(l,.6+.4*S,S)[...,None]; I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); I=I.resize((int(I.width*s),int(I.height*s)),Image.LANCZOS if s<1 else Image.NEAREST); d=ImageDraw.Draw(I); f=ImageFont.truetype('malgun.ttf',13)
    for x in range((x0//ruler+1)*ruler,x1,ruler): d.text(((x-x0)*s,2),str(x),font=f,fill='white',stroke_width=2,stroke_fill='black',anchor='ma')
    for z in range((z0//ruler+1)*ruler,z1,ruler): d.text((2,(z-z0)*s),str(z),font=f,fill='white',stroke_width=2,stroke_fill='black',anchor='lm')
    d.text((I.width-6,2),w,font=ImageFont.truetype('malgun.ttf',22),fill='white',stroke_width=3,stroke_fill='black',anchor='ra'); return I
if __name__=='__main__':
    n,x0,x1,z0,z1,s,out=sys.argv[1:8]; x0,x1,z0,z1=map(int,(x0,x1,z0,z1)); s=float(s); R=int(sys.argv[8]) if len(sys.argv)>8 else 100; A,B=[image(n,w,x0,x1,z0,z1,s,R) for w in('전','후')]; v=A.width>A.height*1.3
    W_=Image.new('RGB',(A.width,A.height*2+6) if v else (A.width*2+6,A.height),'white'); W_.paste(A,(0,0)); W_.paste(B,(0,A.height+6) if v else (A.width+6,0)); W_.save(HERE/f'{out}.png'); print(W_.size)
