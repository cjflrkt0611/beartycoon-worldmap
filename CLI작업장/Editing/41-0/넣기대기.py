"""게임이 꺼질 때까지 기다렸다가 합_물길동굴을 정본에 씀. 전 다름 0·잠금 없음일 때만. 끝나면 대조와 우물 확인"""
import subprocess,sys,time,pathlib,os
H=pathlib.Path(__file__).resolve().parent; SRC=H.parents[1]/'Source'; LK=H.parents[2]/'handoff/교신/세계잠금.md'; NPZ=str(H/'합_물길동굴.npz'); TAG='41-0_물길동굴'
on=lambda:'javaw.exe' in subprocess.run(['tasklist'],capture_output=True,text=True,errors='replace').stdout.lower()
run=lambda *a,cwd=SRC:(lambda r:(r.stdout+r.stderr)[-900:])(subprocess.run([sys.executable,'-X','utf8',*a],cwd=cwd,capture_output=True,text=True,encoding='utf8',errors='replace'))
free=lambda:LK.read_bytes().count(b'\n|')==2
t0=time.time(); calm=0
while calm<3:
    if time.time()-t0>10*3600: sys.exit('10시간 지나도 게임이 켜져 있어 그만둠. 쓰지 않음')
    calm=calm+1 if (not on() and free()) else 0; time.sleep(20)
p=run('22-7_배열쓰기.py','plan',TAG,NPZ); print('계획',p)
if "'전 다름': 0" not in p: sys.exit('그사이 세계가 바뀌어 쓰지 않음')
if on() or not free(): sys.exit('게임이나 잠금이 다시 생겨 쓰지 않음')
print('쓰기',run('22-7_배열쓰기.py','write',TAG,NPZ)); print('대조',run('22-7_배열쓰기.py','check',TAG,NPZ)); print('우물',run('우물확인.py',cwd=H.parent/'34-0')); print('잠금 남음',not free())
