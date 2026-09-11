@echo off
title Smart AI Silage Quality Scanner - SIH 2026
echo ====================================================================
echo Starting Smart AI Silage & Feed Quality Scanner (SIH PS 26111)
echo ====================================================================
cd /d "%~dp0"
"D:\venv\Scripts\streamlit.exe" run app.py
pause
