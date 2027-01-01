"""시안 저장본을 위에서 본 그림(재질색+그늘). python 위그림.py <저장> <이름…>"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44+'/../39-0',H44+'/../37-1']
av=sys.argv[:]; from 놓기 import *; from PIL import Image
I=Image.new('RGB',(len(av[2:])*804,800))
for n,k in enumerate(av[2:]):
    d=np.load(H44+f'/본/_{k}.npz',allow_pickle=True); V=d['V']; K=[str(q).split('[')[0].replace('minecraft:','') for q in d['keys']]
    def c(s):
        for w,v in (('water',(60,120,220)),('snow',(232,238,244)),('ice',(165,205,240)),('wheat',(225,195,85)),('farmland',(100,70,45)),('pale_moss',(140,148,138)),('red_sand',(200,110,50)),('calcite',(228,228,222)),('sulfur',(215,205,90)),('basalt',(85,85,92)),('deepslate',(75,75,82)),('red_mushroom_block',(200,45,45)),('brown_mushroom_block',(150,110,80)),('mycelium',(125,110,120)),('mud_',(140,110,85)),('packed_mud',(150,115,85)),('mud',(75,70,72)),('terracotta',(175,100,70)),('leaf_litter',(135,95,55)),('pale_oak',(150,155,150)),('fern',(95,150,65)),('short_grass',(110,165,72)),('tall_grass',(105,160,70)),('dry_grass',(205,185,120)),('dead_bush',(150,110,60)),('cactus',(70,130,50)),('pumpkin',(225,135,30)),('sugar_cane',(140,200,90)),('hay',(215,180,50)),('spruce_leaves',(45,85,60)),('leaves',(60,130,40)),('log',(110,80,45)),('wood',(95,65,35)),('planks',(150,110,60)),('spruce_slab',(150,110,60)),('fence',(190,150,80)),('brick',(130,130,135)),('cobble',(125,125,125)),('stone',(140,140,140)),('andesite',(145,145,145)),('tuff',(120,120,110)),('gravel',(150,140,135)),('sand',(220,205,150)),('dirt',(135,95,60)),('podzol',(110,75,35)),('grass_block',(115,170,75)),('moss',(90,120,45)),('dandelion',(250,220,40)),('daisy',(245,245,245)),('bluet',(230,235,220)),('cornflower',(80,110,240)),('allium',(190,120,230)),('lily',(240,255,250)),('orchid',(60,200,240)),('sugar',(150,210,90)),('fern',(85,140,60)),('grass',(95,150,60)),('litter',(150,100,50)),('hay',(210,180,40))):
            if w in s: return v
        return (170,120,120)
    C=np.array([c(s) for s in K]+[(255,0,255)],float); air=np.array([s in('air','cave_air') for s in K]); s=~air[V]; top=V.shape[0]-1-np.argmax(s[::-1],0); im=C[np.take_along_axis(V,top[None],0)[0]]; gz,gx=np.gradient(top.astype(float)); im=im*np.clip(.95-.13*(gx+gz),.5,1.25)[...,None]
    I.paste(Image.fromarray(im.clip(0,255).astype(np.uint8)[50:250,50:250]).resize((800,800),0),(n*804,0))
I.save(av[1],quality=90)
