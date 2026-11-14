# Claude Code(CLI)로 이어 작업하기

다른 계정의 Claude를 **웹**으로 열면 PC 폴더에 직접 접근하지 못할 수 있다. 월드 파일(약 600MB)을 다루는 작업은 PC에서 **Claude Code(CLI)** 로 하는 것이 가장 확실하다.

## 1. 설치 (처음 한 번)
1. Node.js 18 이상 설치 (https://nodejs.org)
2. PowerShell에서:
   ```
   npm install -g @anthropic-ai/claude-code
   ```
3. Python 3와 numpy·scipy·pillow가 필요하다:
   ```
   pip install numpy scipy pillow
   ```
   (Java 26.2 로더 검사를 하려면 기존 폴더의 Java 환경을 그대로 사용)

## 2. 실행
```
cd "C:\Users\처리\Desktop\베어타이쿤 월드맵"
claude
```
처음 실행하면 브라우저에서 이어받을 계정으로 로그인한다.

## 3. 첫 메시지 (그대로 붙여 넣기)
> 이 폴더는 베어타이쿤 월드맵 프로젝트야. `BearTycoon_월드맵_통합설정집_KO.md`, `제작프롬프트/00_공통지시.md`, `통합월드_W07/인계/인계_3단계시작_20261113.md`, 최신 2단계 보고서, `제작프롬프트/03_접경_하천.md`를 읽고, 작업 범위와 남은 항목을 먼저 요약해줘. 내가 확인하면 3단계를 시작해. 작업 월드는 `통합월드_W07/Minecraft/BearTycoon_W07_6000`이고 W05는 읽기 전용이야.

## 웹으로만 할 경우
- 문서는 `인계_업로드_문서.zip`을 올린다.
- 월드는 한 번에 올릴 수 없으므로, 첫 메시지에서 필요한 리전(r.X.Z.mca) 목록을 받아 나눠 올리고, 결과 리전을 받아 같은 경로에 덮어쓴다(덮어쓰기 전 백업).
