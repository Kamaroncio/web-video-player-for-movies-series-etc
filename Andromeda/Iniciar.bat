@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 app.py
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo No se encontro Python. Instala Python 3.10 o posterior desde python.org.
        echo Marca la opcion Add Python to PATH durante la instalacion.
    ) else (
        python app.py
    )
)
echo.
pause
