import sys; from 공통 import *
nm = sys.argv[1]; V = snap(nm); x0, x1, z0, z1, y0, y1 = BOX[nm]; im = shade(V)
d = ImageDraw.Draw(im)
for x in range((x0//50+1)*50, x1, 50): d.line([(x-x0, 0), (x-x0, 6)], fill='yellow'); d.text((x-x0+2, 4), str(x), font=F(11), fill='yellow')
for z in range((z0//50+1)*50, z1, 50): d.line([(0, z-z0), (6, z-z0)], fill='yellow'); d.text((8, z-z0-7), str(z), font=F(11), fill='yellow')
im = im.resize((im.width*2, im.height*2), 0); im.save(PV/f'지금_{nm}_위.png'); g = ground(V)+y0; print(nm, V.shape, '최고', g.max(), np.argwhere(g == g.max())[0])
