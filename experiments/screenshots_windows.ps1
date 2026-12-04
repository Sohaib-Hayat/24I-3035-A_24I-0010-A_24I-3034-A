# Runs the report's CLI commands in THIS PowerShell window and saves a real screen
# capture of the window after each one (results/screenshots_windows/<name>.png).
# Usage (from the project folder, window maximised):
#   Set-ExecutionPolicy -Scope Process Bypass; . .\experiments\screenshots_windows.ps1
param([string]$Py = "")
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class WinCap {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  public struct RECT { public int Left, Top, Right, Bottom; }
}
"@
[WinCap]::SetProcessDPIAware() | Out-Null
# This script's own window = the window in front when it starts (the window just opened).
$script:Me = [WinCap]::GetForegroundWindow()

if (-not $Py) {
  if (Get-Command python -ErrorAction SilentlyContinue) { $Py = "python" }
  elseif (Get-Command py -ErrorAction SilentlyContinue) { $Py = "py" }
  else { Write-Host "Python was not found on PATH." -ForegroundColor Red; return }
}
$logDir = Join-Path (Get-Location).Path "results\screenshots_windows"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir "setup_log.txt"
"python command: $Py" | Out-File $log -Encoding utf8
(Get-Command $Py).Source | Out-File $log -Append -Encoding utf8
& $Py -c "import sys; print(sys.executable); print(sys.version)" 2>&1 | Out-File $log -Append -Encoding utf8
& $Py -c "import openpyxl, pytest" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
  Write-Host "Installing openpyxl and pytest (this can take a minute) ..." -ForegroundColor Yellow
  & $Py -m pip install openpyxl pytest 2>&1 | Tee-Object -FilePath $log -Append
  & $Py -c "import openpyxl, pytest" 2>&1 | Out-Null
  if ($LASTEXITCODE -ne 0) {
    Write-Host "Normal install did not work; trying a per-user install ..." -ForegroundColor Yellow
    & $Py -m pip install --user openpyxl pytest 2>&1 | Tee-Object -FilePath $log -Append
  }
  & $Py -c "import openpyxl, pytest; print('packages OK')" 2>&1 | Tee-Object -FilePath $log -Append
  if ($LASTEXITCODE -ne 0) { Write-Host "Packages still missing - see results\screenshots_windows\setup_log.txt" -ForegroundColor Red; return }
}

$root = (Get-Location).Path
$out = Join-Path $root "results\screenshots_windows"
New-Item -ItemType Directory -Force $out | Out-Null
$tmp = Join-Path $env:TEMP "lifeline_shot"

function Shot([string]$name, [string]$shown, [scriptblock]$run) {
  Clear-Host
  Write-Host ("PS " + $root + "> " + $shown)
  & $run
  Start-Sleep -Milliseconds 900
  $h = $script:Me
  [WinCap]::SetForegroundWindow($h) | Out-Null
  Start-Sleep -Milliseconds 300
  $r = New-Object WinCap+RECT
  [WinCap]::GetWindowRect($h, [ref]$r) | Out-Null
  $bmp = New-Object System.Drawing.Bitmap ($r.Right - $r.Left), ($r.Bottom - $r.Top)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $hdc = $g.GetHdc()
  # PW_RENDERFULLCONTENT (2): draws this window even if another window covers it
  $ok = [WinCap]::PrintWindow($h, $hdc, 2)
  $g.ReleaseHdc($hdc)
  if (-not $ok) { $g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size) }
  $bmp.Save((Join-Path $out "$name.png"), [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  Write-Host "saved $name.png"
  Start-Sleep -Milliseconds 400
}

Shot "02_module_A_case47" "$Py run.py module A --case 7-47" { & $Py run.py module A --case 7-47 }
Shot "03_module_B_case48" "$Py run.py module B --case 4-48" { & $Py run.py module B --case 4-48 }
Shot "05_module_H_case40" "$Py run.py module H --case 1-40" { & $Py run.py module H --case 1-40 }
Shot "08_invalid_case" "$Py run.py module A --case 99-99 2>&1" { & $Py run.py module A --case 99-99 2>&1 | ForEach-Object { "$_" } }
Shot "09_tests" "$Py -m pytest -q -p no:cacheprovider tests | Select-Object -Last 4" { & $Py -m pytest -q -p no:cacheprovider tests 2>&1 | Select-Object -Last 4 }
Shot "06_campaign_case40_days1to3" "$Py run.py campaign --case 1-40 --out $tmp | Select-Object -First 34" { & $Py run.py campaign --case 1-40 --out $tmp | Select-Object -First 34 }
Write-Host "done: $out" -ForegroundColor Green
Write-Host "You can close this window."
