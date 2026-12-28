"""새 이름으로 팩을 임시 폴더에 다시 만들어 정본(또는 준 세계) 팩과 견줌. 이름바꾸기.py plan|write <임시폴더> [세계폴더]. write = 이름만 다른 파일을 덮어씀(팩 백업 먼저)"""
import re,sys,shutil,subprocess,pathlib,difflib,collections; md,tmp=sys.argv[1:3]; ar=sys.argv[3:]; sys.argv=['x']; import 사당팩 as K, 입구쓰기 as I; from 사당이름 import NAME,OLD
W=pathlib.Path(ar[0]) if ar else I.L.AR.parents[3]; D=W/'datapacks/bt_shrine'; assert D.exists(),D; T=pathlib.Path(tmp)/'bt_shrine'
if not T.exists(): K.만들기(T,{k:tuple(I.자리(k)) for k in I.SITE},8,'@a',1200)
A={p.relative_to(D).as_posix():p.read_bytes() for p in D.rglob('*') if p.is_file()}; B={p.relative_to(T).as_posix():p.read_bytes() for p in T.rglob('*') if p.is_file()}
print('파일',len(A),len(B),'한쪽만',list(set(A)^set(B))[:6]); ch=[k for k in A if k in B and A[k]!=B[k]]; print('다른 파일',len(ch),collections.Counter(k.split('/')[-1] if 's/' not in k else k.split('/')[-1] for k in ch).most_common(12)); odd=[]
for k in ch:
    if not k.endswith('.mcfunction'): odd.append(k); continue
    m=re.search(r'/function/s(\d+)/',k); s=int(m[1]) if m else None; a,b=A[k].decode(),B[k].decode()
    if s is None or a.replace(OLD[s]+' 사당의 증표',NAME[s]+' 증표').replace('"'+OLD[s]+'"','"'+NAME[s]+'"').replace('"'+OLD[s]+' — ','"'+NAME[s]+' — ')!=b: odd.append(k)
print('이름 말고 다른 파일',len(odd),odd[:8]); left=[k for k in B if k.endswith('.mcfunction') and any('"'+o+q in B[k].decode() for o in OLD.values() for q in('"',' —',' 사당'))]; print('옛 이름 남은 파일',left[:5])
if md=='write':
    if b'javaw.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq javaw.exe','/NH'],capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
    assert not odd and set(A)==set(B); bk=I.W/f'백업/24-1_이름바꾸기_전/{W.name}/bt_shrine'; bk.exists() or shutil.copytree(D,bk)
    for k in ch: (D/k).write_bytes(B[k])
    print('씀',len(ch),'다시 읽어 다른 파일',sum((D/k).read_bytes()!=B[k] for k in B))
