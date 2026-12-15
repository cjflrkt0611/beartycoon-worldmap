r"""3·4호 공용 함수(load·off·now3·now4) 줄 고침. 공용줄_<N>.md 의 목록과 같음. 고침(함수폴더, N)"""
from pathlib import Path
DEL = {
    '3': {'load': ['scoreboard players add #d3_t1 bt_dg 0', 'scoreboard players add #d3_t2 bt_dg 0', 'scoreboard players add #d3_t3 bt_dg 0',
                   'scoreboard players add #d3_loot bt_dg 0', 'scoreboard players add #d3_ice bt_dg 0'],
          'off': ['schedule clear bt_dungeon:d3/fast']},
    '4': {'load': ['scoreboard players add #d4_frog bt_dg 0', 'scoreboard players add #d4_pipe bt_dg 0', 'scoreboard players add #d4_ph bt_dg 0',
                   'scoreboard players add #d4_wt bt_dg 0', 'scoreboard players add #d4_key bt_dg 0', 'scoreboard players add #d4_lvl bt_dg 0',
                   'execute unless score #d4_y bt_dg matches -64.. run scoreboard players set #d4_y bt_dg 60',
                   'execute unless score #d4_t bt_dg matches -64.. run scoreboard players set #d4_t bt_dg 60'],
          'off': []},
}
REP = {
    '3': {'now3': [('# 관리자: 3호를 바로 되돌림(안에 사람이 있어도 함. 짐 썰매 방에 사람이 있으면 다음 초에 벽이 다시 열림)',
                    '# 관리자: 3호를 바로 되돌림(길찾기형: 지름길 레버 문 둘을 닫고 상자·표지를 다시. 길은 늘 열려 있음)')]},
    '4': {'now4': [('# 관리자: 4호를 바로 되돌림(안에 사람이 있어도 함. 우물에 사람이 있으면 물이 다시 참)',
                    '# 관리자: 4호를 바로 되돌림(길찾기형: 지름길 레버 다락문 둘을 닫고 상자·표지를 다시. 물 높이는 보통 고정)')]},
}
def 고침(F, N):
    F = Path(F)
    for fn, lines in DEL[N].items():
        p = F / f'{fn}.mcfunction'; L = p.read_text(encoding='utf8').splitlines()
        for l in lines: assert L.count(l) == 1, (fn, l); L.remove(l)
        p.write_text('\n'.join(L) + '\n', encoding='utf8')
    for fn, pairs in REP[N].items():
        p = F / f'{fn}.mcfunction'; t = p.read_text(encoding='utf8')
        for a, b in pairs: assert t.count(a) == 1, (fn, a); t = t.replace(a, b)
        p.write_text(t, encoding='utf8')
