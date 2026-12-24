from PIL import Image
d='../../Preview/24-1/방_%d.png'
for n,g in enumerate([(3,4,5,6),(7,8,9,10),(11,12,13,14),(15,16,17),(18,19,20)]):
    I=[Image.open(d%k) for k in g]; h=sum(i.height for i in I); w=max(i.width for i in I); S=Image.new('RGB',(w,h)); y=0
    for i in I: S.paste(i,(0,y)); y+=i.height
    S.save('../../Preview/24-1/방모음_%d.png'%n)
