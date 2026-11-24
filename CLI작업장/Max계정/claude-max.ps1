# Max 계정으로 Claude Code CLI 대화형 창을 연다(Opus 고정).
# 사용: 이 파일을 PowerShell에서 실행. 처음 한 번은 창 안에서 /login 으로 Max 계정에 로그인.
# 추가 인자는 그대로 claude 에 넘긴다(예: -c 로 직전 대화 이어하기).
$root = "C:\Users\처리\Desktop\베어타이쿤 월드맵"
$env:CLAUDE_CONFIG_DIR = Join-Path $HOME ".claude-max"
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
[Console]::OutputEncoding = $OutputEncoding
# 링크가 끊겼으면 다시 건다(조용히)
& powershell -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\설치_링크.ps1" | Where-Object { $_ -match "^만듦|^건너뜀" }
Set-Location $root
$Host.UI.RawUI.WindowTitle = "Claude Max (Opus) - 베어타이쿤"
& claude --model opus @args
