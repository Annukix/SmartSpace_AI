@echo off
setlocal
cd /d "%~dp0"
call build_exe.bat
echo.
echo If Inno Setup is installed, open installer\SmartSpaceAI.iss and press Compile.
pause
