"""설치팩 생성기 입력(레아루카리아) 3개를 휴지통에서 원래 자리로 복사(휴지통 것은 그대로 둠)"""
import shutil, os
B = r'C:\$Recycle.Bin\S-1-5-21-2969837875-3911279262-248623794-1001'
E = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing'
for r, n in (('$RI863LE.npz', '07-0C_칸.npz'), ('$RKHP60F.pkl', '07-0C_블록엔티티.pkl'), ('$RD9FM6Q.pkl', '07-0C_엔티티.pkl')):
    d = os.path.join(E, n)
    if os.path.exists(d): print('이미 있음', n); continue
    shutil.copy2(os.path.join(B, r), d); print('복사', n, os.path.getsize(d))
