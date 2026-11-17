# START HERE — 베어타이쿤 건축물(구조물) 작업 인계 (2026-11-18)

**이 인계본**: 같은 PC·같은 프로젝트 폴더(`C:\Users\처리\Desktop\베어타이쿤 월드맵`)에서 **다른 계정의 Claude(Claude Code 데스크톱)**가 **건축물 만들기 작업**을 이어 맡기 위한 안내다. 파일은 복사하지 않았다. 모든 자료는 프로젝트 폴더에 그대로 있다.
- 지형·검토 세션 전체 인계는 `handoff/인계_Claude_20261117_v1/START_HERE.md`에 따로 있다. 이 인계본은 그 위에 더해진 **건축물 작업만** 다룬다.

## 대전제 (바꾸지 말 것)
- 사용자에게는 **한국어**로, 게임에서 보이는 말로 보고한다. 확인하지 않은 것은 "미확인"이라고 적는다.
- **월드맵(작업장·원본·취합본)에는 건축물을 넣지 않는다.** 사용자가 "맵에 설치하지 말고 건축물만 따로 확인"이라고 했다(11/17). 건축물은 설계도 파일(.schem)과 **건축물 확인용 평지 세계**에서만 보여 준다. 맵에 놓는 것은 사용자가 WorldEdit로 직접 한다.
- 원본은 고치지 않는다: `.claude/protected.txt` 목록, 사용자 세이브(`마술학원`, `바람의 수도원`, `나무 샘플용`, `W07_20시분기_확인용`, `BearTycoon_W07_6000`), 배치용 세이브 `BearTycoon_W07_건축배치`(사용자가 WorldEdit로 쓰는 중).
- 기준: 중세가 바탕이다. 야생의 숨결·엘든 링 건축은 참고만 한다. **마을마다 무역 건물 1개 + 상점처럼 보이는 건물 2개는 꼭 넣는다.**
- 품질 기준 `docs/QUALITY_BAR.md`, 피드백 기록 `docs/FEEDBACK_LOG.md`. 같은 지적이 두 번 나오면 규칙으로 만든다.
- 커밋은 큰 수정마다 한다.
  1. `git add -A`
  2. 비밀값 검사: 사용자 실제 이메일, `ghp_`, `sk-ant`, `github_pat_`를 grep한다. 실제 이메일 문자열은 검사 명령에서만 쓴다.
  3. 커밋 메시지: 한국어 한 줄 + 근거 문서 경로 + `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
  4. `git push`
  - 작성자 이메일은 `356567110+cjflrkt0611@users.noreply.github.com`이다.

## 폴더 지도 (먼저 볼 것 순)
| 경로 | 무엇 |
|---|---|
| `docs/현재상태.md`(이 인계본) | 만든 것 37개, 확인한 것, 기다리는 것, 다음 할 일 |
| `docs/결정기록.md`(이 인계본) | 다시 묻지 말 결정 |
| `review/claude/07-1_경유구조물/` | `schemlib.py`(공통 도구: 블록 모음·풍화·이음·.schem 쓰기·검사·시안 그림), `make.py`(경유 구조물 5종×2), `경유구조물_안내.md`, `블록속성_26.2_학원수도원팔레트.json`(블록 속성 검사 기준) |
| `review/claude/07-2_마을건축/` | `kit.py`(벽·지붕·기둥·폭발·화산재·관·톱니), `volcano.py`(화산 폐마을 16), `steampunk.py`(스팀펑크 10 + 부유 기지), `build.py`(만들기·검사·그림), `마을건축_안내.md` |
| `review/claude/07-3_건축시안월드/` | `make_showcase.py`(확인용 평지 세계 + 데이터팩), `확인맵_안내.md`, `확인맵_배치.json`(구조물 좌표) |
| `review/claude/07-0_건축세이브/` | WorldEdit 배치 안내·명령어(짧은 판·전체 판) |
| `%APPDATA%\.minecraft\saves\BearTycoon_건축물확인용` | 확인용 평지 세계("W07 건축물 확인용"). `shader-instance-26.2\saves`도 같은 목록이다 |
| `%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics\bt_*.schem` | 사용자가 WorldEdit로 불러올 설계도 37개 |

시안 그림(`out/` 아래 png)과 .schem은 git에 올리지 않는다(`.gitignore`). 스크립트로 언제든 다시 만들 수 있다.

## 확인 명령 (기대 결과)
| 하는 일 | 명령 | 기대 결과 |
|---|---|---|
| 경유 구조물 다시 만들기 | `review\claude\07-1_경유구조물`에서 `python -I make.py "%APPDATA%\.minecraft\versions\26.2\26.2.jar" 블록속성_26.2_학원수도원팔레트.json` | 10줄 모두 "뜬 0 오류 0 왕복 True" |
| 화산·스팀펑크 다시 만들기 | `review\claude\07-2_마을건축`에서 `python -I build.py "%APPDATA%\.minecraft\versions\26.2\26.2.jar" ..\07-1_경유구조물\블록속성_26.2_학원수도원팔레트.json volcano` (또는 `steampunk`, 뒤에 이름을 붙이면 그것만) | 모두 "뜬 0 [] 오류 0 왕복 True", 마지막 줄 `sheet (…)` |
| 확인용 세계 새로 만들기 | `review\claude\07-3_건축시안월드`에서 `python -I make_showcase.py "%APPDATA%\.minecraft\saves" <새 세이브 이름> "%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\level.dat"` | "구조물 37 범위 …". 같은 이름이 있으면 멈춘다(덮어쓰지 않음) |
| 게임에서 일어난 일 보기 | `%APPDATA%\.minecraft\shader-instance-26.2\logs\latest.log` (지난 것은 같은 폴더 `*.log.gz`) | 채팅·명령 결과가 남는다 |

## 다음 할 일 (우선순위)
1. **사용자 피드백 받기**: 사용자가 확인용 세계에서 37개를 보고 고칠 점을 말하면 번호마다 처리하고 표로 답한다(`feedback-round` 스킬). 고친 뒤 할 일:
   - .schem을 다시 만들어 WorldEdit 폴더 `bt_*.schem`을 바꾼다. 같은 이름이면 덮어써도 된다(검토 세션이 만든 파일).
   - 확인용 세계를 고친다. 데이터팩 구조물 파일(`datapacks/bt_show/data/bt_show/structure/<이름>.nbt`)을 바꾼 뒤, 게임에서 `/reload` → [다시 세우기]를 누른다. 또는 새 이름으로 세계를 다시 만든다.
2. 사용자가 다른 마을 건축물을 요청하면 같은 도구(`kit.py`)로 만든다. 마을마다 무역 1·상점 2를 넣는다.
3. 사용자가 WorldEdit로 맵에 배치를 마치면("배치 끝났어"), 검토·가져오기는 지형 검토 인계본(`인계_Claude_20261117_v1`)의 현재상태.md 3번 순서를 따른다.
