from PIL import Image
P='../../Preview/30-0/'
for a in('섬','늪'):
    W=Image.new('RGB',(1608,5*418),'white'); [W.paste(Image.open(f'{P}_{a}{t}_{i}.png').resize((800,413)),(j*808,i*418)) for i in range(5) for j,t in enumerate(('지금','예상'))]; W.save(f'{P}_{a}견줌.png')
