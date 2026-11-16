"""05-0B3_설계.py → 05-0B4_설계.py 변환(조각 교체, 교체마다 원문이 꼭 하나 있어야 함)."""
from pathlib import Path
D = Path(__file__).resolve().parent
s = (D/'05-0B3_설계.py').read_text(encoding='utf8')
A = (D/'_b4_patch_A.txt').read_text(encoding='utf8'); Bp = (D/'_b4_patch_B.txt').read_text(encoding='utf8')
Dp = (D/'_b4_patch_D.txt').read_text(encoding='utf8'); Ep = (D/'_b4_patch_E.txt').read_text(encoding='utf8')
def cut(s, a, b, new, incl_b=False):
    i = s.index(a); j = s.index(b, i)
    if incl_b: j += len(b)
    assert s.count(a) == 1, a
    return s[:i] + new + s[j:]
def rep(s, a, b, cnt=1):
    assert s.count(a) == cnt, (a, s.count(a)); return s.replace(a, b)
# A: 머리 ~ 마스크
s = cut(s, '"""05-0B3 바이옴', 'NN = list(names)', A)
# 눈 장: 얼음·수관 위 눈
s = rep(s, "small_snow = (ssz < 784)[slab_] & snowc & (CV0 == NI['snow'])\n",
        "small_snow = (ssz < 784)[slab_] & snowc & (CV0 == NI['snow'])\n"
        "icec = isn(GI, ['ice', 'packed_ice', 'blue_ice']) & land\n"
        "topsnow = isn(TI, ['snow', 'snow_block', 'powder_snow']) & land & (TP > g)\n")
# B: 랜드마크
s = cut(s, '# ---------------- 랜드마크 잠금', '# 시험 구역(블록 잠금', Bp)
# C: 잠금
s = rep(s, 'hardlk = E16 | core | struct6 | LMK\n', 'hardlk = E16 | core | struct6 | LMK | CH31\n')
s = rep(s, "log('기본 장', dict(핵심층칸=int((core & ALLOW).sum()), 진입로16=int((E16 & ALLOW).sum())))",
        "log('기본 장', dict(핵심층칸=int((core & ALLOW).sum()), 진입로16=int((E16 & ALLOW).sum()), 설산9차=int((CH31 & ALLOW).sum())))")
# D: 바이옴 시작 ~ 로비 끝
s = cut(s, '# ---------------- 바이옴 ----------------', '# 2) 눈 바닥', Dp)
# E: 눈
s = cut(s, '# 2) 눈 바닥', '# 3) 높이 따라 오는 눈 금지', Ep)
s = rep(s, "log('눈·높이눈', BIONUM['눈'],", "log('눈·높이눈', BIONUM['눈'],")
s = rep(s, "D3 = np.load(ED/'05-0B3_3D바이옴_전.npz')", "D3 = np.load(ED/'05-0B4_3D바이옴_전.npz')")
# F: B1b 관련 제거
s = cut(s, '# 05-0B1b 칠한 칸 가장자리(바이옴만)', 'MARGX = ALc', '')
s = rep(s, 'CHX = ALc & ~keepb & (zfc > 0) & (ndi.distance_transform_edt(ALc) > 2)\n',
        'CHX = ALc & ~keepb & (zfc > 0) & (ndi.distance_transform_edt(ALc) > 2) & ~BIOFIX & ~SEAc\n')
s = rep(s, 'MARGX = ALc & ~keepb & landc          # 여유 띠 안 작은 섬도 둘레 바이옴으로(바이옴만)\n',
        'MARGX = ALc & ~keepb & landc & ~BIOFIX & ~SEAc          # 여유 띠 안 작은 섬도 둘레 바이옴으로(바이옴만)\n')
s = rep(s, "n0, l0, k0 = K.biome_lines(fin, ALc | B1BEDGE, 16, 0)       # 허용 칸과 05-0B1b 칸 사이 선도 잡도록(4차 실행에서 확인)\n",
        "n0, l0, k0 = K.biome_lines(fin, ALc, 16, 0)\n")
s = rep(s, "n1, l1, k1 = K.biome_lines(fin, ALc | B1BEDGE, 32, 1)\n", "n1, l1, k1 = K.biome_lines(fin, ALc, 32, 1)\n")
s = cut(s, '# 05-0B1b 짧은 곧은 경계(바이옴만, 블록 그대로)', "BIONUM['섬정리_0'] = islands_fix(T)", '')
# 끝: 바다·동굴 칸, BALc
s = rep(s, "CHF = CHB & ~ALc                  # 허용 밖(05-0B1b 칸) 바이옴만 바꾸는 칸: 짧은 곧은 경계 3곳 띠 + 가장자리 굽힘\n"
           "assert not (CHF & ~(FBAND | B1BEDGE)).any()\nBALc = ALc | CHF\n",
        "T[SEAc] = SEAV[SEAc]; np.logical_or(CHB, SEAc, out=CHB); CHB &= ~BIOFIX; fin = fin_of(T)\n"
        "CAVEY = np.load(ED/'05-0B4_동굴발자국.npz')['CAVEY'][sl]\n"
        "CAVEc = (CAVEY < 999).reshape(HC, 4, WC, 4).any((1, 3))\n"
        "rewrite |= CAVEc & ALc & ~BIOFIX & landc          # 폭포 동굴 발자국: 동굴 안도 지표 바이옴과 같게(적용에서 동굴 바닥부터 칠함)\n"
        "np.logical_or(CHB, CAVEc & ALc & ~BIOFIX & landc, out=CHB)\n"
        "BALc = ALc & ~BIOFIX\nCHF = np.zeros_like(ALc)\n")
s = rep(s, "BIONUM['3D추운칸_다시씀'] = int(rewrite.sum())", "BIONUM['3D추운칸_다시씀'] = int(rewrite.sum()); BIONUM['동굴발자국칸4'] = int((CAVEc & ALc).sum())")
s = rep(s, "BIONUM['바꿀칸'] = int((BIO >= 0).sum()); BIONUM['바꿀칸_B1b칸바이옴만'] = int(((BIO >= 0) & CHF).sum())",
        "BIONUM['바꿀칸'] = int((BIO >= 0).sum()); BIONUM['바다칸'] = int(((BIO >= 0) & SEAc).sum())")
s = rep(s, "BIONUM['구성'] = {RNAME.get(k, str(k)): dict(전=comp(cur, (RMc == k) & ALc & landc), 후=comp(fin, (RMc == k) & ALc & landc)) for k in (3, 6, 0, 102, 103, 104, 105, 106, 109, 111, 12, 4)",
        "BIONUM['구성'] = {RNAME.get(k, str(k)): dict(전=comp(cur, (RMc == k) & ALc & landc), 후=comp(fin, (RMc == k) & ALc & landc)) for k in (4, 5, 0, 102, 103, 105, 108, 111, 3)")
# 단언
s = rep(s, "assert not (((NT >= 0) | (NC >= 0)) & R3 & ~M3).any()\n", "assert not (((NT >= 0) | (NC >= 0)) & (CH31 | core | DONE)).any()\n")
s = rep(s, "assert not ((BIO >= 0) & (R3 & ~M3)[2::4, 2::4]).any()\n", "assert not ((BIO >= 0) & (BIOFIX | DONEc)).any()\n")
# 수치·저장
s = rep(s, "r3마스크=dict(칸=int(M3.sum()), 묶음칸=int((ZM & M3).sum()), 편집칸=int((EDIT & M3).sum())))",
        "B3남긴띠=dict(칸=int(M4.sum()), 묶음칸=int((ZM & M4).sum()), 편집칸=int((EDIT & M4).sum())), 툰드라눈층=int(ADDSNOW.sum()))")
s = rep(s, "np.savez_compressed(ED/'05-0B3_설계.npz'", "np.savez_compressed(ED/'05-0B4_설계.npz'")
s = rep(s, "ALLOW=ALLOW, M3=M3, DONE=DONE,", "ALLOW=ALLOW, M4=M4, DONE=DONE, CH31=CH31, BIOFIX=BIOFIX, SEAc=SEAc, CAVEc=CAVEc, ADDSNOW=ADDSNOW,")
s = rep(s, "SNOWCELL=snowcell, COLD3=cold3, B1BZM=B1BZM)", "SNOWCELL=snowcell, COLD3=cold3)")
s = rep(s, "(ED/'05-0B3_설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNL, 창=dict(x0=WX0, z0=WZ0, x1=WX1, z1=WZ1), 리전=RS, B3리전=RSB3, 마스크리전=RSM,",
        "(ED/'05-0B4_설계.json').write_text(json.dumps(dict(KEYS=KEYS, BIONAMES=BNL, 창=dict(x0=WX0, z0=WZ0, x1=WX1, z1=WZ1), 리전=RS, B4리전=RSB4, 남긴띠리전=RSM,")
s = rep(s, "np.savez_compressed(ED/'05-0B3_경계.npz', 창=np.array([WX0, WZ0, WX1, WZ1]), ZM=ZM, zf=zf.astype(np.float32), 남긴띠=ALLOW & ~ZM & land, 묶음리전=REG3 & ~ISL,",
        "np.savez_compressed(ED/'05-0B4_경계.npz', 창=np.array([WX0, WZ0, WX1, WZ1]), ZM=ZM, zf=zf.astype(np.float32), 남긴띠=ALLOW & ~ZM & land, 묶음리전=REG4 | M4,")
for bad in ('05-0B3', 'M3', 'REG3', 'B1B', 'FBAND', 'R3 ', 'ISL'):
    if bad in s: print('남은 문자열', bad, [l for l in s.splitlines() if bad in l][:5])
(D/'05-0B4_설계.py').write_text(s, encoding='utf8')
print('ok', len(s))
