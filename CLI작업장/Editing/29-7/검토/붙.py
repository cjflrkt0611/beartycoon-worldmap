import sys; from PIL import Image
o,*k=sys.argv[1:]; I=[Image.open(f'눈_{q}.png') for q in k]; w,h=I[0].size; M=Image.new('RGB',(w*2,h*((len(k)+1)//2)))
for i,m in enumerate(I): M.paste(m,(w*(i%2),h*(i//2)))
M.save(f'모_{o}.png')
