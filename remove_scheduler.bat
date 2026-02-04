@echo off
chcp 65001 >nul
echo === Fund Alert Scheduler Remove ===

schtasks /delete /tn "FundAlert_1400" /f
schtasks /delete /tn "FundAlert_1430" /f
schtasks /delete /tn "FundAlert_1500" /f
schtasks /delete /tn "FundAlert_1515" /f

echo.
echo All tasks removed!
pause
