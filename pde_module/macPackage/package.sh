#!/bin/bash

set -e # Exit immediately if a command exits with a non-zero status.

# Download and update QComposer.so to PySide6
echo "=> Downloading QComposer.so..."
QCOMPOSER_URL="http://192.168.30.35:18080/job/unitarylab/job/quantum-composer-build-for-mac/lastSuccessfulBuild/artifact/python-module/mac/Release/QComposer.so"
TEMP_SO="/tmp/QComposer.so"

# Use wget or curl to download
if command -v wget &> /dev/null; then
    wget -O "$TEMP_SO" "$QCOMPOSER_URL"
elif command -v curl &> /dev/null; then
    curl -L -o "$TEMP_SO" "$QCOMPOSER_URL"
else
    echo "Error: wget or curl command not found, cannot download QComposer.so" >&2
    exit 1
fi

if [ ! -f "$TEMP_SO" ]; then
    echo "Error: QComposer.so download failed" >&2
    exit 1
fi

echo "=> Finding PySide6 installation path..."
# Use python to find the path. Assumes python is in the path and is the correct environment.
PYSIDE6_PATH=$(python -c "import PySide6; import os; print(os.path.dirname(PySide6.__file__))" 2>&1)

if [ -z "$PYSIDE6_PATH" ] || [ ! -d "$PYSIDE6_PATH" ]; then
    echo "Error: Cannot find PySide6 installation path" >&2
    exit 1
fi

echo "   PySide6 Path: $PYSIDE6_PATH"
echo "=> Copying QComposer.so to PySide6 directory..."
cp -f "$TEMP_SO" "$PYSIDE6_PATH/QComposer.so"

if [ $? -eq 0 ]; then
    echo "✅ QComposer.so updated successfully"
else
    echo "Error: Failed to copy QComposer.so" >&2
    exit 1
fi

echo "=> Running PyInstaller..."
# Clean build is often safer
rm -rf build dist
pyinstaller --clean --noconfirm main.spec

echo "=> Build complete."

