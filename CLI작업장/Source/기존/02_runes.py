"""Produce the 15-block arena floor key, north up, one cell per block."""
from pathlib import Path
from PIL import Image, ImageDraw
import math
OUT = Path(__file__).resolve().parents[1]
def tile(x,z):
    radius = math.hypot(x,z)
    if radius > 7.52: return 'moat'
    if (abs(x)+abs(z)==3 or (x,z) in [(0,0),(-1,-1),(1,1)]): return 'smooth_stone'
    if ((x,z) in [(-5,-3),(-5,-2),(-4,-3),(4,-4),(5,-4),(4,-3),
                   (-5,2),(-4,3),(-5,3),(4,2),(5,3),(4,4),(0,-6),(1,-5),(0,5),(-1,6)]):
        return 'chiseled_stone_bricks'
    if radius>5.8 and math.sin(x*.6+z*.3)>.28: return 'mossy_stone_bricks'
    return 'stone_bricks'
if __name__ == '__main__':
    colors={'moat':'#397689','smooth_stone':'#d4d4c9','chiseled_stone_bricks':'#515350','mossy_stone_bricks':'#758164','stone_bricks':'#93928b'}
    im=Image.new('RGB',(450,450)); d=ImageDraw.Draw(im)
    for z in range(-7,8):
        for x in range(-7,8):
            a,b=(x+7)*30,(z+7)*30
            d.rectangle((a,b,a+29,b+29),fill=colors[tile(x,z)],outline='#646963')
    im.save(OUT/'Preview/02_제단_룬_도안.png')
