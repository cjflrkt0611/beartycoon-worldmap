import sys; from PIL import Image
n=sys.argv[1]; f=[f'../../Preview/31-2/_g_{a}.png' for a in sys.argv[2:]]; I=[Image.open(q) for q in f]; w,h=I[0].size; R_=(len(I)+1)//2; J=Image.new('RGB',(w*2+5,(h+5)*R_-5))
for i,m in enumerate(I): J.paste(m,(i%2*(w+5),i//2*(h+5)))
J.save(f'../../Preview/31-2/_{n}.png')
