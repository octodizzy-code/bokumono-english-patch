@echo off
title Bokumono English Patch - Restore
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% patcher\apply_patch.py --restore
