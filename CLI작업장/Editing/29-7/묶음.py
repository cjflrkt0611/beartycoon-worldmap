import sys; from PIL import Image; P='../../Preview/29-7/'; K=['들','다리','가까이','하늘','마을','안']
for n in sys.argv[1:]:
    W=Image.new('RGB',(1608,1516),'white'); [W.paste(Image.open(P+f'_{n}_{k}.png'),(i%2*808,i//2*508)) for i,k in enumerate(K)]; W.save(P+f'{n}.png')
