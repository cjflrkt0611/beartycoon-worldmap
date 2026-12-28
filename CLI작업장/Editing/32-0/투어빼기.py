"""확인 투어에서 철거한 고대 기계 아홉 자리(소10–18)를 빼고 번호를 다시 매김.  투어빼기.py plan|write"""
import sys,re,shutil; sys.path.insert(0,'../../Source'); import b94_lib as L; from pathlib import Path
W=Path(L.AR)
while not (W/'datapacks').exists() and W!=W.parent: W=W.parent
R=W/'datapacks/bt_tour16'; F=R/'data/bt_tour16/function'; mode=sys.argv[1]; D=set(range(10,19)); out={}; rd=lambda n:(F/n).read_bytes().decode('utf8')
def seq(n):
    keep=[]; idx={}; k=0
    for l in rd(n).splitlines(True):
        m=re.search(r'bt16_i matches (\d+) run function bt_tour16:p/p(\d+)',l)
        if not m: keep.append(l); continue
        i,p=int(m[1]),int(m[2])
        if p in D: continue
        k+=1; idx[i]=k; keep.append(l.replace(f'bt16_i matches {i} run',f'bt16_i matches {k} run'))
    out[n]=''.join(keep); return idx,k
ia,na=seq('seq_all.mcfunction'); is_,ns=seq('seq_star.mcfunction'); print('전체',na,'★',ns)
for f in F.glob('start_g*.mcfunction'):
    t=rd(f.name); m=re.search(r'bt16_i (\d+)',t); i=int(m[1]); 
    if i in ia and ia[i]!=i: out[f.name]=t.replace(m[0],f'bt16_i {ia[i]}')
    elif i not in ia: print('묶음 시작 자리 없어짐',f.name,i)
for n in('ok','bad','result'):
    t=rd(n+'.mcfunction'); out[n+'.mcfunction']=''.join(l for l in t.splitlines(True) if not any(re.search(p,l) for q in D for p in(rf'bt16_c matches {q} run',rf'\bp{q} bt16_v'))); print(n,len(t.splitlines()),'→',len(out[n+'.mcfunction'].splitlines()))
oa,os_=171,63
for f in list(F.glob('*.mcfunction'))+list((F/'p').glob('*.mcfunction')):
    n=f.relative_to(F).as_posix(); t=out.get(n) or rd(n); u=t.replace(f' / {oa}  ',f' / {na}  ').replace(f' / {os_}  ',f' / {ns}  ').replace(f'{oa}곳',f'{na}곳').replace(f'★ {os_}곳',f'★ {ns}곳'); u=re.sub(rf'(#all bt16_n) {oa}\b',rf'\1 {na}',u); u=re.sub(rf'(#star bt16_n) {os_}\b',rf'\1 {ns}',u)
    u=u.replace('15-0 소재 18','15-0 소재 9')
    if u!=t or n in out: out[n]=u
print('고칠 파일',len(out),[l for l in out.get('load.mcfunction','').splitlines() if 'bt16_n' in l]); m=out.get('menu.mcfunction',''); print([x for x in re.findall(r'"text": "(\[[^"]+\])"',m)][:16]); print('남은 옛 수',sum(('171' in v) for v in out.values()),[l[:160] for v in out.values() for l in v.splitlines() if re.search(r'\bp1[0-8]\b',l)][:3])
if mode=='write':
    bk=Path('../../백업/32-0_투어빼기_전'); shutil.copytree(R,bk,dirs_exist_ok=False)
    for n,t in out.items(): (F/n).write_bytes(t.encode('utf8'))
    for q in D: (F/f'p/p{q}.mcfunction').unlink()
    print('썼음')
