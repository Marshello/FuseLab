@echo off
cd /d "%~dp0"
title FuseLab
".venv\Scripts\python.exe" -m streamlit run app.py
pause