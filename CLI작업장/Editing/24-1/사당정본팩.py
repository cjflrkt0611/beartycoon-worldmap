"""정본 데이터팩을 서른다섯 곳(배치안 자리)으로 바꿈. 앞 팩은 백업/24-1_정본팩_35전 에 둠. 게임이 꺼져 있어야 함"""
import sys,shutil,subprocess,pathlib; sys.argv=['x']; import 사당팩 as K, 입구쓰기 as I
if b'javaw.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq javaw.exe','/NH'],capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
D=I.L.AR.parents[3]/'datapacks'; assert (D/'bt_shrine').exists(),D; B=I.W/'백업/24-1_정본팩_35전'; B.exists() or shutil.copytree(D/'bt_shrine',B/'bt_shrine')
K.만들기(D/'bt_shrine',{k:tuple(I.자리(k)) for k in I.SITE},8,'@a',1200); [print(k,I.자리(k)) for k in I.SITE]; print('팩 목록',[p.name for p in D.iterdir()])
