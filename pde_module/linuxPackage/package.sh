#!/bin/bash

set -e # 如果任何命令执行失败，则立即退出脚本

# 下载并更新QComposer.so到pyside6
echo "=> 正在下载QComposer.so..."
QCOMPOSER_URL="http://192.168.30.35:18080/job/unitarylab/job/quantum-composer-build-for-linux/lastSuccessfulBuild/artifact/python-module/linux/Release/QComposer.so"
TEMP_SO="/tmp/QComposer.so"

# 使用wget或curl下载文件
if command -v wget &> /dev/null; then
    wget -O "$TEMP_SO" "$QCOMPOSER_URL"
elif command -v curl &> /dev/null; then
    curl -L -o "$TEMP_SO" "$QCOMPOSER_URL"
else
    echo "错误: 未找到wget或curl命令，无法下载QComposer.so" >&2
    exit 1
fi

if [ ! -f "$TEMP_SO" ]; then
    echo "错误: QComposer.so下载失败" >&2
    exit 1
fi

echo "=> 正在查找PySide6安装路径..."
PYSIDE6_PATH=$(python -c "import PySide6; import os; print(os.path.dirname(PySide6.__file__))" 2>&1)

if [ -z "$PYSIDE6_PATH" ] || [ ! -d "$PYSIDE6_PATH" ]; then
    echo "错误: 无法找到PySide6安装路径" >&2
    exit 1
fi

echo "   PySide6路径: $PYSIDE6_PATH"
echo "=> 正在复制QComposer.so到PySide6目录..."
cp -f "$TEMP_SO" "$PYSIDE6_PATH/QComposer.so"

if [ $? -eq 0 ]; then
    echo "✅ QComposer.so更新成功"
else
    echo "错误: QComposer.so复制失败" >&2
    exit 1
fi

echo "pyinstaller main.spec"
pyinstaller main.spec
cp ./logo_temprary.png ./dist/main

# 拷贝算法插件帮助文件
echo "=> 正在拷贝算法插件帮助文件..."
mkdir -p algorithm_plugins
cp ../algorithm_plugins/base_plugin.py algorithm_plugins/
cp ../algorithm_plugins/README.md algorithm_plugins/
mkdir -p dist/main/algorithm_plugins
cp -r algorithm_plugins/* dist/main/algorithm_plugins/

cp $CONDA_PREFIX/lib/libGL.so.1.7.0 dist/main/_internal/PySide6/Qt/lib
cp $CONDA_PREFIX/lib/libGLdispatch.so.0.0.0 dist/main/_internal/PySide6/Qt/lib
cp $CONDA_PREFIX/lib/libGLX.so.0.0.0 dist/main/_internal/PySide6/Qt/lib

ORIGINAL_DIR=$(pwd)
cd dist/main/_internal/PySide6/Qt/lib/
ln -sf libGL.so.1.7.0 libGL.so.1
ln -sf libGLdispatch.so.0.0.0 libGLdispatch.so.0
ln -sf libGLX.so.0.0.0 libGLX.so.0
cd "$ORIGINAL_DIR"

# 应用名称，将用于安装目录、快捷方式等
APP_NAME="UnitaryLab"
# 源文件目录，即需要被打包的文件的存放位置
SOURCE_DIR="dist/main"
# 最终生成的安装脚本文件名
OUTPUT_SCRIPT="${APP_NAME}.sh"

# --- 脚本开始 ---

echo "=> 正在检查源文件..."

# 检查源目录和关键文件是否存在，确保打包不会出错
if [ ! -d "$SOURCE_DIR" ]; then
    echo "错误: 源目录 '$SOURCE_DIR' 不存在。请检查您的文件结构。" >&2
    exit 1
fi
if [ ! -f "$SOURCE_DIR/main" ]; then
    echo "错误: 主可执行文件 '$SOURCE_DIR/main' 未找到。" >&2
    exit 1
fi
if [ ! -d "$SOURCE_DIR/_internal" ]; then
    echo "错误: 依赖目录 '$SOURCE_DIR/_internal' 未找到。" >&2
    exit 1
fi
if [ ! -f "$SOURCE_DIR/logo_temprary.png" ]; then
    # 图标文件不是致命错误，只给出警告
    echo "警告: 图标文件 '$SOURCE_DIR/logo_temprary.png' 未找到。" >&2
fi

echo "=> 检查通过，开始创建安装包..."

# --- 1. 将应用文件压缩成 tar.gz 存档 ---
# 使用 mktemp 创建一个安全的临时文件来存放压缩包
PAYLOAD_FILE=$(mktemp)
echo "   - 正在压缩应用文件到临时存档..."
# 使用 -C 选项来改变工作目录，这样压缩包内的文件路径就不会包含 'dist/main' 前缀
tar -czf "$PAYLOAD_FILE" -C "$SOURCE_DIR" .

# --- 2. 生成安装器脚本的核心逻辑 ---
# 使用 'EOF' (带单引号的结束标记) 来创建一个 Here Document。
# 这可以防止此处的变量被立即展开，而是将它们作为纯文本写入到输出脚本中。
echo "   - 正在生成安装脚本逻辑..."
cat > "$OUTPUT_SCRIPT" << 'EOF'
#!/bin/bash

# ==============================================================================
# UnitaryLab 自动安装/卸载脚本 (用户模式)
#
# 用法:
#   安装: ./UnitaryLab.sh
#   卸载: ./UnitaryLab.sh uninstall
#
# 注意: 此脚本无需 sudo 权限。
# ==============================================================================

# --- 应用配置 (这些变量将在安装时被使用) ---
APP_NAME="UnitaryLab"
# 安装到用户的主目录下的指定文件夹
INSTALL_DIR="$HOME/$APP_NAME"
# 为可执行文件创建软链接到用户个人的 bin 目录 (符合Linux标准)
BIN_DIR="$HOME/.local/bin"
# 桌面快捷方式文件路径 (用户级别)
DESKTOP_ENTRY_FILE="$HOME/.local/share/applications/${APP_NAME}.desktop"
# 图标文件名
ICON_NAME="logo_temprary.png"


# --- 辅助函数 ---

# 查找用户的桌面目录
find_desktop_dir() {
    local desktop_path=""
    if command -v xdg-user-dir &> /dev/null; then
        desktop_path=$(xdg-user-dir DESKTOP 2>/dev/null)
    fi

    if [ -z "$desktop_path" ] || [ ! -d "$desktop_path" ]; then
        if [ -d "$HOME/Desktop" ]; then
            desktop_path="$HOME/Desktop"
        elif [ -d "$HOME/桌面" ]; then
            desktop_path="$HOME/桌面"
        else
            desktop_path=""
        fi
    fi
    echo "$desktop_path"
}


# 安装函数
do_install() {
    echo "--- Start installing for the current user $APP_NAME ---"

    # 1. 解压负载文件
    TMP_DIR=$(mktemp -d)
    echo "[1/7] Extracting files..."
    PAYLOAD_LINE=$(grep -na -m 1 "^__PAYLOAD_BELOW__$" "$0" | cut -d: -f1)
    tail -n +$((PAYLOAD_LINE + 1)) "$0" | tar -xzf - -C "$TMP_DIR"
    if [ $? -ne 0 ]; then
        echo "Error: File decompression failed! Installation aborted." >&2; rm -rf "$TMP_DIR"; exit 1;
    fi

    # 2. 创建安装目录并复制文件
    echo "[2/7] Creating installation directory and copying files to $INSTALL_DIR..."
    mkdir -p "$INSTALL_DIR"
    rsync -a "$TMP_DIR/" "$INSTALL_DIR/"

    # 3. 设置文件权限
    echo "[3/7] Setting executable permissions..."
    chmod +x "$INSTALL_DIR/main"

    # 4. 创建终端命令的符号链接
    echo "[4/7] Creating terminal command '$APP_NAME'..."
    mkdir -p "$BIN_DIR"
    ln -sf "$INSTALL_DIR/main" "$BIN_DIR/$APP_NAME"

    # 5. 创建应用程序菜单快捷方式
    echo "[5/7] Creating application menu shortcut..."
    mkdir -p "$(dirname "$DESKTOP_ENTRY_FILE")"
    cat > "$DESKTOP_ENTRY_FILE" << DESKTOP_EOF
[Desktop Entry]
Version=1.0
Name=$APP_NAME
Comment=运行 $APP_NAME 应用程序
Exec=$INSTALL_DIR/main
Path=$INSTALL_DIR
Icon=$INSTALL_DIR/$ICON_NAME
Terminal=false
Type=Application
Categories=Utility;Application;
DESKTOP_EOF

    # 6. 在桌面上创建快捷方式并设为可信
    echo "[6/7] Creating desktop icon..."
    DESKTOP_DIR=$(find_desktop_dir)
    if [ -n "$DESKTOP_DIR" ] && [ -d "$DESKTOP_DIR" ]; then
        local desktop_icon_path="$DESKTOP_DIR/${APP_NAME}.desktop"
        cp "$DESKTOP_ENTRY_FILE" "$desktop_icon_path"
        chmod +x "$desktop_icon_path"

        # 标记桌面图标为“可信”，以允许双击运行
        if command -v gio &> /dev/null; then
            gio set "$desktop_icon_path" "metadata::trusted" true
            echo "      Desktop icon has been created and set as trusted: $desktop_icon_path"
        else
            echo "      Desktop icon has been created on: $desktop_icon_path"
            echo "      Note: You may need to right-click on the icon and select "Allow Launch" or "Trust This App" to double-click and run it."
        fi
    else
        echo "      Warning: Unable to locate desktop directory, skipping creating desktop icon."
    fi

    # 7. 检查 PATH 环境变量并提示用户
    echo "[7/7] Check environment variables..."
    if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
        echo ""
        echo "⚠️  Note: The directory '$BIN-DIR' may not be in your PATH environment variable."
        echo "   In order to run the '$APP-NAME' command directly in the terminal, you may need to"
        echo "   Add the following line to your~/. bashrc or~/. zshrc file:"
        echo "   export PATH=\"\$HOME/.local/bin:\$PATH\""
        echo "   Please restart your terminal or run after adding 'source ~/.bashrc'。"
    fi
    sudo apt-get install xclip
    # 更新桌面数据库
    if command -v update-desktop-database &> /dev/null; then
        update-desktop-database "$HOME/.local/share/applications"
    fi

    # 清理
    rm -rf "$TMP_DIR"

    echo ""
    echo "🎉 $APP_NAME installed successfully!"
    echo "--------------------------------------------------"
    echo "You can now find and launch it from the system's' Applications' menu or desktop."
    echo "To uninstall, please run: $0 uninstall"
    echo "--------------------------------------------------"
}

# 卸载函数
do_uninstall() {
    echo "--- Start uninstalling $APP_NAME ---"

    if [ ! -d "$INSTALL_DIR" ]; then
        echo "$APP_NAME It seems that it has not been installed in the $INSTALL-DIR directory." >&2; exit 1;
    fi

    echo "[1/4] Deleting application directory: $INSTALL_DIR"
    rm -rf "$INSTALL_DIR"

    echo "[2/4] Deleting terminal command: $BIN_DIR/$APP_NAME"
    rm -f "$BIN_DIR/$APP_NAME"

    echo "[3/4] Deleting application menu shortcuts..."
    rm -f "$DESKTOP_ENTRY_FILE"

    echo "[4/4] Deleting desktop icon..."
    DESKTOP_DIR=$(find_desktop_dir)
    if [ -n "$DESKTOP_DIR" ]; then
        rm -f "$DESKTOP_DIR/${APP_NAME}.desktop"
    fi

    # 更新桌面数据库
    if command -v update-desktop-database &> /dev/null; then
        update-desktop-database "$HOME/.local/share/applications"
    fi

    echo ""
    echo "✅ $APP_NAME Finished"
}


# --- 脚本主逻辑 ---
ACTION=${1:-install}
case "$ACTION" in
    install) do_install ;;
    uninstall) do_uninstall ;;
    *) echo "用法: $0 [install|uninstall]" >&2; exit 1 ;;
esac

exit 0

#===============================================================================
# 注意: 请不要在此标记线下方手动添加任何内容。
# 这里是二进制数据负载的开始。
#===============================================================================
__PAYLOAD_BELOW__
EOF

# --- 3. 将压缩包数据附加到脚本末尾 ---
echo "   - 正在附加数据负载到脚本..."
cat "$PAYLOAD_FILE" >> "$OUTPUT_SCRIPT"

# --- 4. 清理并设置最终权限 ---
echo "   - 正在清理临时文件..."
rm "$PAYLOAD_FILE"
echo "   - 正在为安装脚本添加执行权限..."
chmod +x "$OUTPUT_SCRIPT"

echo ""
echo "================================================="
echo "✅ 成功! 安装脚本已生成: ./${OUTPUT_SCRIPT}"
echo "================================================="
echo "现在您可以将 ${OUTPUT_SCRIPT} 文件分发给您的用户了。"
echo "请告知用户，新版安装脚本无需 sudo 权限。"