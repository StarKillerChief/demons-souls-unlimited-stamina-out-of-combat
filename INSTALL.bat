@echo off
setlocal
chcp 65001 >nul
title Unlimited Stamina Out of Combat
if not exist "%~dp0tools\install_mod.py" goto extract
set "PY=%~dp0python\python.exe"
if exist "%PY%" (
  "%PY%" -I -X utf8 "%~dp0tools\install_mod.py" install %*
  goto end
)
where py >nul 2>nul
if errorlevel 1 (
  echo This is the source code, without the parts that make it run by itself.
  echo Download "Unlimited-Stamina-Out-of-Combat-1.0.1.zip" from the Releases page of this project instead,
  echo and extract the whole zip before you start this file.
  echo.
  echo Este e o codigo-fonte. Baixe "Unlimited-Stamina-Out-of-Combat-1.0.1.zip" na pagina de Releases
  echo e extraia o zip inteiro antes de abrir este arquivo.
  goto end
)
py -3 -I -X utf8 "%~dp0tools\install_mod.py" install %*
goto end
:extract
echo Extract the whole zip into a folder first, then start this file from there.
echo Extraia o zip inteiro para uma pasta antes, e abra este arquivo de la.
set "CODE=1"
goto last
:end
set "CODE=%errorlevel%"

:last
echo.
if not defined STAMINA_NO_PAUSE pause
exit /b %CODE%
