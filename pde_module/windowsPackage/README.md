1、进入当前的cmd命令行环境
2、通过conda或其他方式激活当前的虚拟编译环境 conda activate pdeClient-dev
3、运行打包脚本 ./package.bat 根据提示修改（需安装 Inno setup 以及 pip install pyinstaller）
4、生成windwos安装部署文件在当前目录的Output文件中