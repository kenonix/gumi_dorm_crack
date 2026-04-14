@echo off
echo Installing PyInstaller...
pip install pyinstaller

echo Building EXE...
pyinstaller --noconsole --onefile gumi_dorm_check.py

echo Build complete. Check the \dist 폴더 안에 생깁니다!
pause
