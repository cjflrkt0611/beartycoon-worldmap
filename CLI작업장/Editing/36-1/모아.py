import sys; from PIL import Image; D='../../Preview/36-1/'; import glob
L=sys.argv[2:]; I=[Image.open(glob.glob(D+f'{n}_*_시안.jpg')[0]).resize((1000,634)) for n in L]; W=Image.new('RGB',(1000,640*len(I))); [W.paste(a,(0,640*i)) for i,a in enumerate(I)]; W.save(D+f'_모음{sys.argv[1]}.jpg',quality=88)
