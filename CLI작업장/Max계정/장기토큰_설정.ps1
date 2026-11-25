# (선택) Max 계정 1년짜리 토큰을 만들어 이 PC에 암호화 저장한다. 사용자가 직접 실행한다.
# 저장된 로그인(약 30일마다 갱신 필요할 수 있음) 대신 이 토큰을 쓰면 1년 동안 다시 로그인하지 않는다.
# 1) 브라우저가 열리면 **Max 계정**으로 로그인되어 있는지 확인하고 승인한다(다른 계정이면 로그아웃 후 Max로).
# 2) 화면에 나온 토큰(sk-ant-oat...)을 복사해 아래 입력칸에 붙여 넣는다. 입력은 화면에 보이지 않는다.
# 토큰은 Windows DPAPI로 암호화되어 ~/.claude-max/oauth_token.dpapi 에만 저장된다(이 PC·이 Windows 사용자만 풀 수 있음, git에 안 올라감).
# 지우려면: Remove-Item ~/.claude-max/oauth_token.dpapi
$ErrorActionPreference = "Stop"
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
[Console]::OutputEncoding = $OutputEncoding
$env:CLAUDE_CONFIG_DIR = Join-Path $HOME ".claude-max"
Remove-Item Env:\CLAUDE_CODE_OAUTH_TOKEN -ErrorAction SilentlyContinue
"브라우저에서 Max 계정으로 승인하세요..."
& claude setup-token
""
$sec = Read-Host "위에 나온 토큰을 붙여 넣고 Enter (화면에 안 보임)" -AsSecureString
if ($sec.Length -lt 20) { throw "토큰이 너무 짧습니다. 다시 실행하세요." }
$file = Join-Path $env:CLAUDE_CONFIG_DIR "oauth_token.dpapi"
$sec | ConvertFrom-SecureString | Set-Content $file -Encoding ASCII -NoNewline
"저장함: $file"
# 확인: 저장된 로그인(.credentials.json)을 쓰지 못하게 빈 폴더로 돌려 놓고, 토큰만으로 응답하는지 본다
. "$PSScriptRoot\공통.ps1"
if (-not $env:CLAUDE_CODE_OAUTH_TOKEN) { "토큰을 풀지 못했습니다. 다시 실행하세요."; return }
$empty = Join-Path $env:TEMP "claude-max-토큰시험"; New-Item -ItemType Directory -Force $empty | Out-Null
$env:CLAUDE_CONFIG_DIR = $empty
$r = "OK 한 단어만 답해" | & claude -p --model opus --max-turns 1 2>&1 | Select-Object -Last 1
Remove-Item $empty -Recurse -Force -Confirm:$false
"토큰만으로 시험 응답: $r   (OK면 성공)"
