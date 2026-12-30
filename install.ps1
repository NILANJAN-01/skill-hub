# skill-hub for Windows PowerShell. Run this one line in any PowerShell window (not as administrator):
#
#   irm https://raw.githubusercontent.com/NILANJAN-01/skill-hub/main/install.ps1 | iex
#
# It finds Python 3.8+, downloads the installer to a temporary folder and opens the menu. Nothing is saved in the
# folder you are in, no execution policy has to be changed, and nothing is installed before you say yes.
# With options:  & ([scriptblock]::Create((irm <the address above>))) --setup --dry-run
# SKILLHUB_REF=<tag or branch> picks a version, SKILLHUB_REPO=<owner/name> a fork.
& {
    $ErrorActionPreference = 'Stop'
    $repo = if ($env:SKILLHUB_REPO) { $env:SKILLHUB_REPO } else { 'NILANJAN-01/skill-hub' }

    # The Microsoft Store puts a python.exe on PATH that only opens the Store: accept a command only if it runs.
    $python = $null
    foreach ($try in @(@('py', '-3'), @('python'), @('python3'))) {
        if (-not (Get-Command $try[0] -ErrorAction SilentlyContinue)) { continue }
        $rest = @($try | Select-Object -Skip 1)
        try { $ok = & $try[0] @rest -c 'import sys; print(sys.version_info >= (3, 8))' 2>$null } catch { $ok = '' }
        if ("$ok".Trim() -eq 'True') { $python = $try; break }
    }
    if (-not $python) {
        Write-Host 'Python 3.8 or newer was not found.' -ForegroundColor Red
        Write-Host 'Install it, open a new PowerShell window and run the same line again:'
        Write-Host '  winget install Python.Python.3.13' -ForegroundColor Cyan
        $global:LASTEXITCODE = 1
        return
    }

    $admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)
    if ($admin) {
        Write-Host 'Note: this is an administrator window. It is not needed: skills go into your own user folder.' -ForegroundColor Yellow
    }

    $folder = $null
    try {
        $clone = if ($PSScriptRoot) { Join-Path $PSScriptRoot 'tools\install.py' } else { '' }
        if ($clone -and (Test-Path $clone)) {
            $installer = $clone
        } else {
            # Windows PowerShell 5.1 may not offer TLS 1.2 by default, and GitHub requires it.
            [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072
            $folder = Join-Path ([IO.Path]::GetTempPath()) ('skill-hub-' + [Guid]::NewGuid().ToString('N'))
            New-Item -ItemType Directory -Path $folder | Out-Null
            $installer = Join-Path $folder 'install.py'
            $main = "https://raw.githubusercontent.com/$repo/main/tools/install.py"
            if ($env:SKILLHUB_REF) {
                Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/$repo/$($env:SKILLHUB_REF)/tools/install.py" -OutFile $installer
            } else {
                try { Invoke-WebRequest -UseBasicParsing "https://github.com/$repo/releases/latest/download/install.py" -OutFile $installer } catch { }
                # Releases before 2.0 have no --init and no menu like this one: use the current version instead.
                if (-not (Test-Path $installer) -or -not (Select-String -Path $installer -SimpleMatch '"--init"' -Quiet)) {
                    Invoke-WebRequest -UseBasicParsing $main -OutFile $installer
                }
            }
        }
        $rest = @($python | Select-Object -Skip 1)
        & $python[0] @rest -I $installer @args
    } catch {
        Write-Host "The installer could not be downloaded or started: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host 'Check your internet connection, proxy or VPN, then run the same line again.'
        $global:LASTEXITCODE = 1
    } finally {
        if ($folder) { Remove-Item -Recurse -Force $folder -ErrorAction SilentlyContinue }
    }
} @args
