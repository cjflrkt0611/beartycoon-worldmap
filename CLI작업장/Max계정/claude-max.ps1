# Max 계정으로 Claude Code CLI 대화형 창을 연다(Opus 고정).
# 사용: 이 파일을 PowerShell에서 실행. 처음 한 번은 창 안에서 /login 으로 Max 계정에 로그인.
# 추가 인자는 그대로 claude 에 넘긴다(예: -c 로 직전 대화 이어하기).
$root = "C:\Users\처리\Desktop\베어타이쿤 월드맵"
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
[Console]::OutputEncoding = $OutputEncoding
# 이 창(프로세스) 안에서만 Max 설정 폴더·장기 토큰을 쓴다. 창을 닫으면 원래대로.
$oldDir = $env:CLAUDE_CONFIG_DIR; $oldTok = $env:CLAUDE_CODE_OAUTH_TOKEN; $oldLoc = Get-Location
. "$PSScriptRoot\공통.ps1"
# 링크가 끊겼으면 다시 건다(조용히)
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\설치_링크.ps1" | Where-Object { $_ -match "^만듦|^건너뜀" }
$st = Get-MaxLoginState; "Max 계정: $($st.text)"
Set-Location $root
$Host.UI.RawUI.WindowTitle = "Claude Max (Opus) - 베어타이쿤"
try { & claude --model opus @args }
finally { $env:CLAUDE_CONFIG_DIR = $oldDir; $env:CLAUDE_CODE_OAUTH_TOKEN = $oldTok; Set-Location $oldLoc }
