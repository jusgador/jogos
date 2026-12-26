@echo off
rem Gera de novo os modelos em tenis\modelos. Para refazer so um: gerar.bat leonardo
setlocal
set "BLENDER=D:\Blender Foundation\Blender 5.3\blender.exe"
set "LISTA=%*"
if "%LISTA%"=="" set "LISTA=leonardo torcida estadio"
for %%m in (%LISTA%) do "%BLENDER%" -b --factory-startup --python-exit-code 1 --python "%~dp0%%m.py" || goto erro
echo Pronto.
pause
exit /b 0
:erro
echo Falhou. Veja a mensagem acima.
pause
exit /b 1
