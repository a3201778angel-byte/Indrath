@echo off
REM Debug build wrapper for PyInstaller with logs
REM Usage: run from project root (Windows cmd/powershell)

REM Ensure PyInstaller is installed: pip install pyinstaller

set LOGFILE=pyinstaller_build_log.txt
if exist %LOGFILE% del %LOGFILE%

pyinstaller --noconfirm --onefile --windowed --clean --log-level=DEBUG --add-data "template.png;." aim_assist_gui.py > %LOGFILE% 2>&1

echo Build finished. See %LOGFILE% for details.
pause