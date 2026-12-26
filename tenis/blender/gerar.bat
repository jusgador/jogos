@echo off
rem Gera de novo os modelos em tenis\modelos. Para refazer so alguns: gerar.bat guga nadal
setlocal
set "BLENDER=D:\Blender Foundation\Blender 5.3\blender.exe"
set "LISTA=%*"
if "%LISTA%"=="" set "LISTA=torcida estadio praia chicago juiz leonardo ricardo beatriz licia djokovic nadal federer guga alcaraz monteiro"
for %%m in (%LISTA%) do call :um %%m || goto erro
echo Pronto.
pause
exit /b 0
:um
if exist "%~dp0%1.py" (
  "%BLENDER%" -b --factory-startup --python-exit-code 1 --python "%~dp0%1.py"
) else (
  "%BLENDER%" -b --factory-startup --python-exit-code 1 --python "%~dp0personagem.py" -- --quem %1
)
exit /b %errorlevel%
:erro
echo Falhou. Veja a mensagem acima.
pause
exit /b 1
