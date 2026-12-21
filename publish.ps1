# Kör i Windows PowerShell med Git och GitHub CLI installerade.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Invoke-CheckedCommand {
    param([string]$Program,[string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed ($LASTEXITCODE)" }
}
$repo = 'jl98swe/USD_SEK_indicator'
if ((gh api user --jq .login) -ne 'jl98swe') { throw 'Sign in as jl98swe with gh auth login first.' }
if (!(Test-Path .git)) {
    Invoke-CheckedCommand git @('init','-b','main')
    Invoke-CheckedCommand git @('add','.github','.gitignore','README.md','build.py','model.py','template.html','update.py','test_model.py','data','docs','publish.ps1')
    Invoke-CheckedCommand git @('-c','user.name=jl98swe','-c','user.email=172584868+jl98swe@users.noreply.github.com','commit','-m','USD/SEK indicator since 2021')
}
if (!(git remote)) {
    Invoke-CheckedCommand gh @('repo','create',$repo,'--public','--source=.','--remote=origin')
}
$url = git remote get-url origin
if ($url -notmatch '^((https://github.com/)|(git@github.com:))jl98swe/USD_SEK_indicator(\.git)?$') { throw 'Check origin URL' }
Invoke-CheckedCommand git @('push','-u','origin','main')
$mode = $null
try { $mode = gh api "repos/$repo/pages" --jq .build_type 2>$null } catch { $mode = $null }
if (!$mode) { Invoke-CheckedCommand gh @('api','-X','POST',"repos/$repo/pages",'-f','build_type=workflow') }
elseif ($mode -ne 'workflow') { throw 'Check Pages source in Settings' }
Start-Sleep -Seconds 8
Invoke-CheckedCommand gh @('workflow','run','update.yml','--repo',$repo)
Write-Output "https://jl98swe.github.io/USD_SEK_indicator/"
