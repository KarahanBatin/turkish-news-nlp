@echo off
cd /d "%~dp0"
title Turkce Haber Analiz Sitesi
python3 src\web_app.py
if errorlevel 1 (
  echo.
  echo Site baslatilamadi. Yukaridaki hatayi kontrol et.
  pause
)
