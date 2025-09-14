# RainbowCrack Installation Helper Script
# This script helps install RainbowCrack tools on Windows

param(
    [switch]$AddToPath = $false,
    [string]$InstallPath = "C:\Users\user\Desktop\RainbowCrack Lab\tools"
)

Write-Host "RainbowCrack Installation Helper" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

# Check if tools directory exists
if (-not (Test-Path $InstallPath)) {
    Write-Host "Creating tools directory: $InstallPath" -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $InstallPath -Force | Out-Null
}

# Check if tools are already installed
$rtgenPath = Join-Path $InstallPath "rtgen.exe"
$rtsortPath = Join-Path $InstallPath "rtsort.exe"
$rcrackPath = Join-Path $InstallPath "rcrack.exe"

$toolsInstalled = $true
if (-not (Test-Path $rtgenPath)) { $toolsInstalled = $false }
if (-not (Test-Path $rtsortPath)) { $toolsInstalled = $false }
if (-not (Test-Path $rcrackPath)) { $toolsInstalled = $false }

if ($toolsInstalled) {
    Write-Host "RainbowCrack tools already installed in: $InstallPath" -ForegroundColor Green
} else {
    Write-Host "RainbowCrack tools not found in: $InstallPath" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please follow these steps:" -ForegroundColor Yellow
    Write-Host "1. Download RainbowCrack from: https://project-rainbowcrack.com/" -ForegroundColor Cyan
    Write-Host "2. Extract the ZIP file to: $InstallPath" -ForegroundColor Cyan
    Write-Host "3. Make sure these files are present:" -ForegroundColor Cyan
    Write-Host "   - rtgen.exe" -ForegroundColor White
    Write-Host "   - rtsort.exe" -ForegroundColor White
    Write-Host "   - rcrack.exe" -ForegroundColor White
    Write-Host ""
    Write-Host "After extraction, run this script again with -AddToPath to add to system PATH" -ForegroundColor Yellow
}

# Add to PATH if requested
if ($AddToPath -and $toolsInstalled) {
    Write-Host ""
    Write-Host "Adding RainbowCrack tools to system PATH..." -ForegroundColor Yellow
    
    try {
        # Get current PATH
        $currentPath = [Environment]::GetEnvironmentVariable("PATH", "User")
        
        # Check if already in PATH
        if ($currentPath -notlike "*$InstallPath*") {
            # Add to PATH
            $newPath = $currentPath + ";" + $InstallPath
            [Environment]::SetEnvironmentVariable("PATH", $newPath, "User")
            Write-Host "Successfully added to PATH!" -ForegroundColor Green
            Write-Host "Please restart your PowerShell/Command Prompt for changes to take effect." -ForegroundColor Yellow
        } else {
            Write-Host "Already in PATH!" -ForegroundColor Green
        }
    } catch {
        Write-Host "Error adding to PATH: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "You may need to run PowerShell as Administrator" -ForegroundColor Yellow
    }
}

# Test tools if installed
if ($toolsInstalled) {
    Write-Host ""
    Write-Host "Testing RainbowCrack tools..." -ForegroundColor Yellow
    
    # Test rtgen
    try {
        $rtgenOutput = & $rtgenPath 2>&1
        if ($LASTEXITCODE -eq 0 -or $rtgenOutput -like "*usage*") {
            Write-Host "✓ rtgen.exe - Working" -ForegroundColor Green
        } else {
            Write-Host "✗ rtgen.exe - Error" -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ rtgen.exe - Not accessible" -ForegroundColor Red
    }
    
    # Test rtsort
    try {
        $rtsortOutput = & $rtsortPath 2>&1
        if ($LASTEXITCODE -eq 0 -or $rtsortOutput -like "*usage*") {
            Write-Host "✓ rtsort.exe - Working" -ForegroundColor Green
        } else {
            Write-Host "✗ rtsort.exe - Error" -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ rtsort.exe - Not accessible" -ForegroundColor Red
    }
    
    # Test rcrack
    try {
        $rcrackOutput = & $rcrackPath 2>&1
        if ($LASTEXITCODE -eq 0 -or $rcrackOutput -like "*usage*") {
            Write-Host "✓ rcrack.exe - Working" -ForegroundColor Green
        } else {
            Write-Host "✗ rcrack.exe - Error" -ForegroundColor Red
        }
    } catch {
        Write-Host "✗ rcrack.exe - Not accessible" -ForegroundColor Red
    }
    }

Write-Host ""
Write-Host "Installation check complete!" -ForegroundColor Green
Write-Host "For detailed installation instructions, see: INSTALL_RAINBOWCRACK.md" -ForegroundColor Cyan
