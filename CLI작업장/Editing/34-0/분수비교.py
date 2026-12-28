from 공 import *
b=(3050,3180,3090,3275,74,150); N=rdw(*b); O=(b[0],b[4],b[2]); V=put(N.copy(),O,['분수'],sys.argv[1] if len(sys.argv)>1 else 'a'); A=N
if len(sys.argv)>1: A,V=V,N
EE=[('분수 남쪽 물가',(3119,92.6,3238),(3116,95,3224),75),('위층 모서리 기둥',(3131,101.5,3233),(3118,102,3219),60),('분수 테',(3142,95,3216),(3137,92,3206),70),('노점',(3125.5,94.2,3260),(3129,92.5,3255),65),('노점 북서',(3070,94.6,3158),(3076,92,3163),65)]
import PIL.Image as PI
ims=[]
for W in(A,V): ims.append(eyes(W,O,EE,'_t.png',cols=1,size=(640,360)))
w,h=ims[0].size; J=PI.new('RGB',(w*2,h)); J.paste(ims[0],(0,0)); J.paste(ims[1],(w,0)); J.save(PV.parent/'34-0'/'보고_분수_전후.png')
