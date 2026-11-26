@echo off
rem Abre a Clinica Julhy (precisa do Python 3.10 ou mais novo instalado)
cd /d "%~dp0"
python main.py
if errorlevel 1 pause
