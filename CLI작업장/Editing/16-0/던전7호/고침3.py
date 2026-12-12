from pathlib import Path
def rep(f, a, b):
    t = Path(f).read_text(encoding='utf8'); assert t.count(a) == 1, (f, t.count(a), a[:50]); Path(f).write_text(t.replace(a, b), encoding='utf8')
rep('만들기7.py', "SHUT = 82; CYC = 100", "SHUT = 74; CYC = 100")
f = '시험7.py'
rep(f, "SL = [(40, 58), (59, 77), (78, 86)]", "SL = [(40, 58), (59, 74)]                             # 땅속만(겉은 풀이 저절로 자라 비교 안 됨)")
rep(f, "s.ask('setworldspawn 2954 64 4413');", "s.ask('setworldspawn 2954 64 4413'); s.ask('difficulty peaceful');")
