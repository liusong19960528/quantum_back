@echo off
chcp 65001 > nul
echo 打包PY程序文件

:: 下载并更新QComposer.pyd到pyside6
echo 正在下载QComposer.pyd...
set QCOMPOSER_URL=http://192.168.30.35:18080/job/unitarylab/job/quantum-composer-build-for-win/lastSuccessfulBuild/artifact/python-module/win/Release/QComposer.pyd
set TEMP_PYD=%TEMP%\QComposer.pyd

powershell -Command "Invoke-WebRequest -Uri '%QCOMPOSER_URL%' -OutFile '%TEMP_PYD%'"
if %ERRORLEVEL% NEQ 0 (
    echo QComposer.pyd下载失败
    pause
    exit /b 1
)

echo 正在查找PySide6安装路径...
for /f "delims=" %%i in ('python -c "import PySide6; import os; print(os.path.dirname(PySide6.__file__))"') do set PYSIDE6_PATH=%%i

if "%PYSIDE6_PATH%"=="" (
    echo 无法找到PySide6安装路径
    pause
    exit /b 1
)

echo PySide6路径: %PYSIDE6_PATH%
echo 正在复制QComposer.pyd到PySide6目录...
copy /Y "%TEMP_PYD%" "%PYSIDE6_PATH%\QComposer.pyd"
if %ERRORLEVEL% NEQ 0 (
    echo QComposer.pyd复制失败
    pause
    exit /b 1
)
echo QComposer.pyd更新成功

pyinstaller.exe main.spec

:: 拷贝资源文件 image res translations UI

ren ".\dist\main\main.exe" "pdeClient.exe"

md algorithm_plugins
xcopy "..\algorithm_plugins\base_plugin.py" "algorithm_plugins\" /Y
xcopy "..\algorithm_plugins\README.md" "algorithm_plugins\" /Y
xcopy ".\algorithm_plugins\*" "dist/main/algorithm_plugins" /S /E /H /I /Y /V

:: 打包部署
ISCC.exe ".\inno_setup.iss"
pause



