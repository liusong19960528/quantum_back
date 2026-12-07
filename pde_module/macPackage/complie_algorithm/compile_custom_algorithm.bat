:: 编译算法py文件 名字由配置文件参数的type决定 比如"type": "equation_heat" 就表示当前算法名称是heat取名就为heat.py ,需要将下面的custom_algotithm 修改为heat
:: 其中api接口参数请参照基类base_plugin.py编写
:: 参数配置区
set "target_py=custom_algotithm.py"
set "custom_name=custom_algotithm"

:: 安装编译器
pip install cython

:: 执行编译
cythonize -i .\%target_py%

:: 查找最新生成的pyd文件
set "newest_pyd="
for /f "delims=" %%i in ('dir /b /o-d *.pyd') do (
    if not defined newest_pyd set "newest_pyd=%%i"
)

:: 校验文件存在性
if not exist "%newest_pyd%" (
    echo 错误：未找到编译生成文件！
    pause
    exit /b 1
)

:: 执行重命名
ren "%newest_pyd%" "%custom_name%.pyd"

echo 已将 [!newest_pyd!] 重命名为 [%custom_name%.pyd]
pause
