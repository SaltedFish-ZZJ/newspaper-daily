@echo off
cd /d D:\Claude_Code\workspace\hermes\newspaper-daily
set PYTHON=C:\Users\win\AppData\Local\Programs\Python\Python313\python.exe

echo ============================================
echo   newspaper-daily - daily run
echo   date: %date%
echo ============================================

echo.
echo [Step 1/2] Newspapers + Signals + Dashboard
echo --------------------------------------------
%PYTHON% daily_run.py
if %errorlevel% neq 0 (
    echo [WARNING] partial fail, check output above
)

echo.
echo ============================================
echo   ALL DONE. Press any key to exit...
echo ============================================
pause
