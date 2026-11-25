import sys,os,re
S=sys.argv[1]; L=open(os.path.join(S,'srv','out.log'),encoding='utf8').read().splitlines()
F=os.path.join(S,'srv','world','datapacks','bt_place','data','bt_place','function')
da_main=[l.split('contents: ',1)[1] for l in L if 'contents: [{width: 140, tooltip: "로비' in l][-1]
da_log=[l.split('contents: ',1)[1] for l in L if '여기로 이동' in l and 'contents: [{' in l][-1]
c=[l.split('contents: ',1)[1] for l in L if 'contents: {mt:' in l][-1]
cmds=[]
t=open(os.path.join(F,'dmainm.mcfunction'),encoding='utf8').read().strip()[1:]
cmds.append(t.replace('$(a)',da_main).replace('@s','@a'))
t=open(os.path.join(F,'logdm.mcfunction'),encoding='utf8').read().strip()[1:]
cmds.append(t.replace('$(a)',da_log).replace('$(cnt)','1').replace('@s','@a'))
BS=chr(92)
def top_items(s):
    s=s.strip()[1:-1]; out={}; i=0; depth=0; key=None; start=0; q=False
    while i<len(s):
        ch=s[i]
        if q:
            if ch==BS: i+=2; continue
            if ch=='"': q=False
        elif ch=='"': q=True
        elif ch in '{[': depth+=1
        elif ch in '}]': depth-=1
        elif ch==':' and depth==0 and key is None: key=s[start:i].strip(); start=i+1
        elif ch==',' and depth==0: out[key]=s[start:i].strip(); key=None; start=i+1
        i+=1
    out[key]=s[start:].strip(); return out
cv=top_items(c); cv['info']='정보 시험'
t=open(os.path.join(F,'dctlm.mcfunction'),encoding='utf8').read().strip()[1:]
for k,v in cv.items():
    if v.startswith('"'): v=v[1:-1]
    t=t.replace(f'$({k})',v)
cmds.append(t.replace('@s','@a'))
t=open(os.path.join(F,'ask.mcfunction'),encoding='utf8').read()
cmds.append('dialog show @a '+re.search(r'dialog show @s (.*)$',t,re.M).group(1))
cmds.append('dialog show @a bt_place:main'); cmds.append('dialog show @a bt_place:cat_3')
open(os.path.join(S,'srv','in','14.txt'),'w',encoding='utf8').write('\n'.join(cmds)+'\n')
print([len(c) for c in cmds], '$(' in ''.join(cmds))
