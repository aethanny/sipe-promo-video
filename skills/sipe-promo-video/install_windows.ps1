# Installs Python, ffmpeg and the Python packages. Started by install_windows.bat.
$ErrorActionPreference = 'Continue'
function Update-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Test-Python {
  if (-not (Get-Command py -ErrorAction SilentlyContinue)) { return $false }
  py -c "import sys; sys.exit(sys.version_info < (3, 9))" 2>$null
  return $LASTEXITCODE -eq 0
}
function Install-App($id) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "winget is missing. Install 'App Installer' from the Microsoft Store, then run this again."; exit 1
  }
  winget install --id $id -e --source winget --accept-package-agreements --accept-source-agreements --disable-interactivity
  Update-Path
}
if (-not (Test-Python)) { Write-Host 'Installing Python...'; Install-App 'Python.Python.3.12' }
if (-not (Test-Python)) { Write-Host 'Python did not install. Get it from https://www.python.org/downloads/ and run this again.'; exit 1 }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Host 'Installing ffmpeg...'; Install-App 'Gyan.FFmpeg' }
py -m pip install --user -r "$PSScriptRoot\requirements.txt"
if ($LASTEXITCODE -ne 0) { Write-Host 'The Python packages did not install. Check the internet and run this again.'; exit 1 }
py "$PSScriptRoot\scripts\promo.py" setup
$code = $LASTEXITCODE
if ($code -eq 0) { Write-Host 'Done. Close and open your terminal or AI app once, so that it finds the new tools.' }
exit $code
