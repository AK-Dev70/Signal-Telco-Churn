@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto ready
py -3.12 -c "import sys" >nul 2>&1
if errorlevel 1 goto fallback
py -3.12 -m venv .venv
if errorlevel 1 goto failed
goto ready
:fallback
python -c "import sys; sys.exit(sys.version_info[:2] != (3,12))" >nul 2>&1
if errorlevel 1 goto missing
python -m venv .venv
if errorlevel 1 goto failed
:ready
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import sys; sys.exit(sys.version_info[:2] != (3,12))"
if errorlevel 1 goto missing
echo [1/4] Checking dependencies in the local environment
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed
echo [2/4] Building the analysis and offline dashboard
"%PY%" pipeline.py
if errorlevel 1 goto failed
echo [3/4] Running tests
"%PY%" -m unittest discover -s tests -v
if errorlevel 1 goto failed
echo [4/4] Scoring the demonstration profiles
"%PY%" score.py examples\profiles.csv --out outputs\local\demo_scores.csv
if errorlevel 1 goto failed
echo Completed. See outputs\local\demo_scores.csv
start "" "%CD%\Dashboard.html"
pause
exit /b 0
:missing
echo Python 3.12 is required. See START_HERE.txt for manual setup.
goto failed
:failed
echo Setup stopped. Check the error above. You can still open Dashboard.html.
pause
exit /b 1
