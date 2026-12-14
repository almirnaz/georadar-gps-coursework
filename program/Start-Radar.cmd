@echo off
setlocal
pushd "%~dp0"
if errorlevel 1 exit /b 1
if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
  "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" radar.py --output results_new
) else (
  python radar.py --output results_new
)
set "radar_status=%errorlevel%"
echo.
if "%radar_status%"=="0" (
  echo Done. Open results_new. Original report data are in results.
) else (
  echo Run failed. See the error above.
)
popd
if /i not "%~1"=="--no-pause" pause
exit /b %radar_status%
