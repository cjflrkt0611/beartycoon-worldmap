import sys; from PIL import Image
P='../../Preview/27-0/'; n,js,o=sys.argv[1:4]; I=[Image.open(f'{P}{n}_{j}.png') for j in js.split(',')]; w,h=I[0].size; c=2; W=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for i,m in enumerate(I): W.paste(m,(i%c*w,i//c*h))
W.save(P+o)
