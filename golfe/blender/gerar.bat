@echo off
rem Gera de novo os modelos em golfe\modelos. Para refazer so alguns: gerar.bat licia ricardo
rem Usa os scripts de tenis\blender: mudou o corpo ou o cabelo la, rode aqui tambem.
setlocal
set "BLENDER=D:\Blender Foundation\Blender 5.3\blender.exe"
set "LISTA=%*"
if "%LISTA%"=="" set "LISTA=leonardo ricardo beatriz licia"
for %%m in (%LISTA%) do "%BLENDER%" -b --factory-startup --python-exit-code 1 --python "%~dp0turma.py" -- --quem %%m || goto erro
echo Pronto.
pause
exit /b 0
:erro
echo Falhou. Veja a mensagem acima.
pause
exit /b 1
