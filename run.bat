@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt && py -m unittest discover && py app.py
