@echo off
title Bokumono English Patch
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% --version >nul 2>nul || (echo Python was not found. Install it from https://www.python.org/downloads/ and tick "Add Python to PATH", then run this again. & pause & exit /b 1)
echo Installing the helper package (lz4)...
%PY% -m pip install --quiet lz4
%PY% patcher\apply_patch.py
