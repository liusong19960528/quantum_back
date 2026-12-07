# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all
import os
import sys

import importlib
qiskit = importlib.import_module('qiskit')
qiskit_path = os.path.dirname(qiskit.__file__)
conda_env_path = os.environ.get('CONDA_PREFIX', os.path.dirname(sys.executable))
qml_path = os.path.join(conda_env_path, 'quantum_machineL')

datas = [
    (os.path.join(qiskit_path, 'VERSION.txt'), 'qiskit'),
    (os.path.join(qiskit_path, 'visualization', 'circuit', 'styles', '*'), 'qiskit/visualization/circuit/styles'),
    ('../init/*', 'init'),
    ('../res/*.json', 'res'),
    # IDE help files for algorithm plugin development
    ('../algorithm_plugins/base_plugin.py', 'algorithm_plugins'),
    ('../algorithm_plugins/README.md', 'algorithm_plugins'),
    ('../quantum_machineL/res/*', 'quantum_machineL/res/'),
    ('../quantum_machineL/data/*', 'quantum_machineL/data/'),
    ('../quantum_machineL/checkpoints/*', 'quantum_machineL/checkpoints/'),
]
binaries = []
hiddenimports = ['testAlgorithm.classical.equation', 'testAlgorithm.trotter.equation', 'testAlgorithm.block.equation','matplotlib.backends.backend_svg','matplotlib.backends.backend_pdf','matplotlib.backends.backend_agg']
tmp_ret = collect_all('openqasm3')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('antlr4')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('cqlib')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('pennylane')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('autoray')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]

a = Analysis(
    ['../main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='logo_temprary.ico',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='main',
)
