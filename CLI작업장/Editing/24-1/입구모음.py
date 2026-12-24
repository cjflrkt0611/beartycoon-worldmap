from PIL import Image,ImageDraw
d='../../Preview/24-1/입구_%d_%s.png'
for n,g in enumerate([(3,4,5,6,7,8),(9,10,11,12,13,14),(15,16,17,18,19,20)]):
    S=Image.new('RGB',(3*420,4*360))
    for i,k in enumerate(g):
        for j,t in enumerate(('뒤','걸어서')): x,y=420*(i%3),720*(i//3)+360*j; S.paste(Image.open(d%(k,t)).resize((420,360)),(x,y)); ImageDraw.Draw(S).text((x+6,y+6),str(k),fill='red')
    S.save('../../Preview/24-1/입구모음_%d.png'%n)
