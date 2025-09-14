# Simple RainbowCrack Tools Checker
Write-Host "RainbowCrack Tools Status Check" -ForegroundColor Green
Write-Host "===============================" -ForegroundColor Green

$toolsPath = "C:\Users\user\Desktop\RainbowCrack Lab\tools"
$tools = @("rtgen.exe", "rtsort.exe", "rcrack.exe")

Write-Host "Checking tools in: $toolsPath" -ForegroundColor Yellow

foreach ($tool in $tools) {
    $toolPath = Join-Path $toolsPath $tool
    if (Test-Path $toolPath) {
        Write-Host "✓ $tool - Found" -ForegroundColor Green
    } else {
        Write-Host "✗ $tool - Missing" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "To install RainbowCrack tools:" -ForegroundColor Cyan
Write-Host "1. Download from: https://project-rainbowcrack.com/" -ForegroundColor White
Write-Host "2. Extract to: $toolsPath" -ForegroundColor White
Write-Host "3. Run this script again to verify" -ForegroundColor White