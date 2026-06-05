@echo off
schtasks /Create /TN "StartWSL-Hermes" /TR "wsl.exe -d Ubuntu" /SC ONSTART /RL HIGHEST /RU SYSTEM /F

if %ERRORLEVEL% EQU 0 (
    echo Done! WSL will auto-start on boot.
    echo Hermes will come online automatically.
) else (
    echo Failed - please right-click and "Run as Administrator"
    pause
    exit /b 1
)
echo.
pause
