import sys; from PIL import Image
o,*F=sys.argv[1:]; Q='../../Preview/34-0/'; I=[Image.open(Q+f).convert('RGB') for f in F]; I=[i.resize((1200,int(i.height*1200/i.width))) for i in I]; W=Image.new('RGB',(1200,sum(i.height for i in I))); y=0
for i in I: W.paste(i,(0,y)); y+=i.height
W.save(Q+o)
