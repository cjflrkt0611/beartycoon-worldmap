from PIL import Image; from pathlib import Path; O=Path(__file__).resolve().parents[2]/'Preview/22-8_계단'
for n,g in (('1',(5,4)),('2',(8,9,109)),('3',(23,142,136)),('4',(133,54)),('5',(49,55))):
    I=[Image.open(O/f'{i}.png') for i in g]; im=Image.new('RGB',(max(i.width for i in I),sum(i.height+10 for i in I)),(246,246,246)); y=0
    for i in I: im.paste(i,(0,y)); y+=i.height+10
    im.save(O/f'_모음_{n}.png')
