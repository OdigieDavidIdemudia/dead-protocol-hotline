# Dead Protocol Hotline - one command start (Windows)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

# Returns $true if the given interpreter runs and is Python 3.12 or newer.
function Test-Python([string]$exe, [string[]]$extra = @()) {
    try {
        $out = & $exe @extra -c "import sys; print(int(sys.version_info >= (3, 12)))" 2>$null
        return ($LASTEXITCODE -eq 0 -and "$out".Trim() -eq "1")
    } catch {
        return $false
    }
}

# The Microsoft Store 'python' alias is a stub that opens the Store, so it is skipped.
function Find-Python {
    $candidates = @()
    foreach ($name in "py", "python", "python3") {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source -notmatch "WindowsApps") {
            $extra = @()
            if ($name -eq "py") { $extra = @("-3") }
            $candidates += , @($cmd.Source, $extra)
        }
    }
    $roots = @("$env:LOCALAPPDATA\Programs\Python", "$env:ProgramFiles\Python*")
    foreach ($root in $roots) {
        foreach ($dir in (Get-ChildItem -Path $root -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending)) {
            $exe = Join-Path $dir.FullName "python.exe"
            if (Test-Path $exe) { $candidates += , @($exe, @()) }
        }
    }
    foreach ($candidate in $candidates) {
        if (Test-Python $candidate[0] $candidate[1]) { return $candidate }
    }
    return $null
}

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

# A venv copied from another machine, or whose base interpreter moved, will not run.
if ((Test-Path $venvPython) -and -not (Test-Python $venvPython)) {
    Write-Host "  The existing .venv does not run here. Rebuilding it." -ForegroundColor DarkYellow
    Remove-Item -Recurse -Force (Join-Path $PSScriptRoot ".venv")
}

if (-not (Test-Path $venvPython)) {
    $found = Find-Python
    if (-not $found) {
        Write-Host ""
        Write-Host "  No usable Python 3.12+ found." -ForegroundColor Red
        Write-Host "  Install it from https://www.python.org/downloads/ and run this again."
        Write-Host "  (The Microsoft Store 'python' alias does not count.)"
        exit 1
    }
    & $found[0] @($found[1]) -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create .venv" }
}

& $venvPython -m pip install --quiet --upgrade pip
& $venvPython -m pip install --quiet -e ".[dev]"
if ($LASTEXITCODE -ne 0) { throw "Dependency install failed" }

Write-Host ""
Write-Host "  DEAD PROTOCOL HOTLINE" -ForegroundColor Yellow
Write-Host "  http://127.0.0.1:8000" -ForegroundColor DarkYellow
Write-Host "  Story start: http://127.0.0.1:8000/intro" -ForegroundColor DarkYellow
Write-Host ""
& $venvPython -m uvicorn hotline.main:app --reload --port 8000
