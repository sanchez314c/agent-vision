@echo off
echo === Running Agent Vision from source (Windows) ===

if not exist "venv" python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt -q
python src\app.py
