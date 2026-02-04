@echo off
chcp 65001 >nul
echo === Fund Alert Scheduler Setup (Weekdays Only) ===

REM 14:00 (Mon-Fri)
schtasks /create /tn "FundAlert_1400" /tr "\"c:\dev_jlee\gmail_crawler\venv\Scripts\python.exe\" \"c:\dev_jlee\gmail_crawler\main_fund.py\"" /sc weekly /d MON,TUE,WED,THU,FRI /st 14:00 /f

REM 14:30 (Mon-Fri)
schtasks /create /tn "FundAlert_1430" /tr "\"c:\dev_jlee\gmail_crawler\venv\Scripts\python.exe\" \"c:\dev_jlee\gmail_crawler\main_fund.py\"" /sc weekly /d MON,TUE,WED,THU,FRI /st 14:30 /f

REM 15:00 (Mon-Fri)
schtasks /create /tn "FundAlert_1500" /tr "\"c:\dev_jlee\gmail_crawler\venv\Scripts\python.exe\" \"c:\dev_jlee\gmail_crawler\main_fund.py\"" /sc weekly /d MON,TUE,WED,THU,FRI /st 15:00 /f

REM 15:15 Final Check (Mon-Fri)
schtasks /create /tn "FundAlert_1515" /tr "\"c:\dev_jlee\gmail_crawler\venv\Scripts\python.exe\" \"c:\dev_jlee\gmail_crawler\main_fund.py\"" /sc weekly /d MON,TUE,WED,THU,FRI /st 15:15 /f

echo.
echo === Registered Tasks ===
schtasks /query /tn "FundAlert_1400" /fo list | findstr "TaskName Status"
schtasks /query /tn "FundAlert_1430" /fo list | findstr "TaskName Status"
schtasks /query /tn "FundAlert_1500" /fo list | findstr "TaskName Status"
schtasks /query /tn "FundAlert_1515" /fo list | findstr "TaskName Status"

echo.
echo Done! Schedule: Mon-Fri 14:00, 14:30, 15:00, 15:15 (final)
pause
