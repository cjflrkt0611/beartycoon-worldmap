"""봇 체력이 어디서 깎이는지(시험 서버 25707, 지난 시험 세계 그대로)"""
import sys, time, re; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import 봇7 as B
s = B.Srv(); out = open(B.HERE / '체력시험_결과.txt', 'w', encoding='utf8')
def say(*a): t = ' '.join(map(str, a)); print(t, flush=True); out.write(t + '\n'); out.flush()
try:
    b = B.Bot('Tester'); time.sleep(3); say('접속 뒤', b.hp, b.pos)
    s.ask('gamemode adventure Tester'); time.sleep(1); say('모드 뒤', b.hp)
    s.ask('tp Tester 3051.5 33 4311.5'); time.sleep(3); say('입구 tp 뒤', b.hp, b.pos)
    time.sleep(16); say('입구 16초 뒤', b.hp)
    s.ask('tp Tester 3036.5 -5 4332.5'); time.sleep(3); say('금고 tp 뒤', b.hp)
    s.ask('tp Tester 3051.5 33 4311.5'); time.sleep(3); say('입구 tp 다시', b.hp)
    say('로그인 자리', [l for l in s.lines if 'logged in' in l])
finally:
    s.stop()
