@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion
rem 已经在使用的pyd需要停止程序，双击脚本后重启程序
rem 新增算法pyd文件无法停止程序，支持热加载
rem 获取当前脚本所在目录路径，并构建目标路径
set "current_dir=%~dp0"
set "target_dir=%current_dir%..\_internal\algorithm_plugins\"
set "target_dir2=%current_dir%..\algorithm_plugins\"

rem 检查目标目录是否存在，不存在则创建
if not exist "%target_dir%" (
    mkdir "%target_dir%"
    echo 已创建目标目录: %target_dir%
)

rem 使用xcopy命令复制所有.pyd文件（不包含子目录）
xcopy "%current_dir%*.pyd" "%target_dir2%" /Y /I /Q
xcopy "%current_dir%*.pyd" "%target_dir%" /Y /I /Q

echo 操作完成！所有.pyd文件已复制至:
echo %target_dir%
pause