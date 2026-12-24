import re,손님
src=open(손님.H/'t12.py',encoding='utf8').read()
def prep(F):
    p=F/'q/click.mcfunction'; t=p.read_text(encoding='utf8'); p.write_text('tag @a[tag=pusher] remove pusher\nexecute on target run tag @s add pusher\n'+t,encoding='utf8')
    p=F/'s12/click.mcfunction'; t=p.read_text(encoding='utf8').replace('tag @e[tag=pusher,distance=..12] remove pusher\nexecute on target run tag @s add pusher\n','').replace('execute on target run title @s','title @a[tag=pusher]'); p.write_text(t,encoding='utf8')
exec(src.replace("Srv('t12',25712,[12])","Srv('t12b',25713,[12],prep=prep)"))
