# Confirm the current packaged setup protects an existing installation.
. .\scripts\bootstrap.ps1
$installer = Confirm-CoastPath 'dist/windows/CoastVisionAI-Setup-x64.exe'
$installedViewer = Confirm-CoastPath 'installed/CoastVisionAI.exe'
$installedRun = Confirm-CoastPath 'installed/run.txt'
if (!(Test-Path -LiteralPath $installedViewer) -or !(Test-Path -LiteralPath $installedRun)) {
    throw 'This check requires a working installation.'
}
$beforeViewer = (Get-FileHash -LiteralPath $installedViewer).Hash
$beforeRun = (Get-FileHash -LiteralPath $installedRun).Hash
$start = [Diagnostics.ProcessStartInfo]::new($installer)
$start.WorkingDirectory = Confirm-CoastPath 'dist/windows'
$start.ArgumentList.Add('--verify-install')
$start.UseShellExecute = $false
$start.CreateNoWindow = $true
$process = [Diagnostics.Process]::Start($start)
try {
    if (!$process.WaitForExit(15000)) { throw 'Setup verification timed out.' }
    if ($process.ExitCode -ne 12) { throw "Expected setup exit 12, got $($process.ExitCode)." }
} finally {
    $process.Dispose()
}
if ((Get-FileHash -LiteralPath $installedViewer).Hash -ne $beforeViewer -or
    (Get-FileHash -LiteralPath $installedRun).Hash -ne $beforeRun) {
    throw 'Existing installation changed during the check.'
}
'PASS packaged setup refused an existing installation with exit 12.'
