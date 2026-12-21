@echo off
REM Local build of oil-spill-727 (Python 3.12 x64 required)
python -m pip install -r requirements-build.txt || exit /b 1
python -m pytest -q tests || exit /b 1
pyinstaller --noconfirm --clean --onedir --windowed --name OilSpill727 --icon web\icon.ico ^
  --add-data "web;web" --add-data "data;data" --add-data "licenses;licenses" --add-data "LICENSE;." ^
  --collect-submodules oilspill oilspill_main.py || exit /b 1
echo.
echo oil-spill-727 is in dist\OilSpill727\OilSpill727.exe
