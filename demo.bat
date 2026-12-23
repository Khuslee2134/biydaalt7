@echo off
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  py -3 simulator.py --algo All --q 2 --proc A:4:0,B:6:1,C:2:2,D:7:4 --html gantt.html
  py -3 test_simulator.py
) else (
  python simulator.py --algo All --q 2 --proc A:4:0,B:6:1,C:2:2,D:7:4 --html gantt.html
  python test_simulator.py
)
if exist gantt.html start "" gantt.html
pause
