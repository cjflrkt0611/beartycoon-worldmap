from PIL import Image
P='../../Preview/30-0/_눈_'; K=list('01234567')
for j in(0,4):
    W=Image.new('RGB',(1608,4*418),'white')
    for i,k in enumerate(K[j:j+4]):
        for a,w in enumerate('전후'): W.paste(Image.open(P+k+'_'+w+'.png').resize((800,413)),(a*808,i*418))
    W.save(f'../../Preview/30-0/_견줌{j}.png')

W=Image.new('RGB',(1260,1508),'white'); [W.paste(Image.open(f'../../Preview/30-0/_위_{w}.png'),(0,i*758)) for i,w in enumerate('전후')]; W.save('../../Preview/30-0/_위견줌.png')
