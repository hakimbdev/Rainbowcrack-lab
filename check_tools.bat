@echo off
echo RainbowCrack Tools Status Check
echo ===============================

set TOOLS_PATH=C:\Users\user\Desktop\RainbowCrack Lab\tools

echo Checking tools in: %TOOLS_PATH%
echo.

if exist "%TOOLS_PATH%\rtgen.exe" (
    echo [OK] rtgen.exe - Found
) else (
    echo [MISSING] rtgen.exe - Not found
)

if exist "%TOOLS_PATH%\rtsort.exe" (
    echo [OK] rtsort.exe - Found
) else (
    echo [MISSING] rtsort.exe - Not found
)

if exist "%TOOLS_PATH%\rcrack.exe" (
    echo [OK] rcrack.exe - Found
) else (
    echo [MISSING] rcrack.exe - Not found
)

echo.
echo To install RainbowCrack tools:
echo 1. Download from: https://project-rainbowcrack.com/
echo 2. Extract to: %TOOLS_PATH%
echo 3. Run this script again to verify
echo.
pause
