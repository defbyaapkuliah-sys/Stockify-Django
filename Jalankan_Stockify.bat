@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
.venv\Scripts\python.exe manage.py makemigrations inventory || goto error
.venv\Scripts\python.exe manage.py migrate || goto error
.venv\Scripts\python.exe manage.py check || goto error
echo Buat akun dan data demo sesuai README jika belum ada.
.venv\Scripts\python.exe manage.py runserver
:error
pause
