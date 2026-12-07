from PyInstaller.utils.hooks import collect_all

block_cipher = None
import os
import sys

import importlib
import sysconfig
import site
qiskit = importlib.import_module('qiskit')
qiskit_path = os.path.dirname(qiskit.__file__)

def _resolve_quantum_machineL_path():
    """Resolve the absolute path to quantum_machineL inside site-packages on macOS.

    Tries, in order:
    1) sysconfig purelib / platlib
    2) site.getsitepackages / site.getusersitepackages
    3) Constructed conda-style path under CONDA_PREFIX
    4) Fallback to CONDA_PREFIX/quantum_machineL
    """
    # 1) sysconfig paths
    try:
        paths = sysconfig.get_paths()
        for key in ('purelib', 'platlib'):
            lib_dir = paths.get(key)
            if lib_dir:
                candidate = os.path.join(lib_dir, 'quantum_machineL')
                if os.path.isdir(candidate):
                    return candidate
    except Exception:
        pass

    # 2) site module paths
    try:
        site_paths = []
        try:
            site_paths.extend(site.getsitepackages())
        except Exception:
            pass
        try:
            user_site = site.getusersitepackages()
            if user_site:
                site_paths.append(user_site)
        except Exception:
            pass
        for p in site_paths:
            candidate = os.path.join(p, 'quantum_machineL')
            if os.path.isdir(candidate):
                return candidate
    except Exception:
        pass

    # 3) Construct under CONDA_PREFIX: lib/pythonX.Y/site-packages
    conda_prefix = os.environ.get('CONDA_PREFIX', os.path.dirname(sys.executable))
    version_dir = f"python{sys.version_info.major}.{sys.version_info.minor}"
    conda_site_pkg = os.path.join(conda_prefix, 'lib', version_dir, 'site-packages', 'quantum_machineL')
    if os.path.isdir(conda_site_pkg):
        return conda_site_pkg

    # 4) Fallback: direct under CONDA_PREFIX
    return os.path.join(conda_prefix, 'quantum_machineL')

qml_path = _resolve_quantum_machineL_path()

datas = [
    (os.path.join(qiskit_path, 'VERSION.txt'), 'qiskit'),
    (os.path.join(qiskit_path, 'visualization', 'circuit', 'styles', '*'), 'qiskit/visualization/circuit/styles'),
    ('../init/*', 'init'),
    ('../res/*.json', 'res'),
    # IDE help files for algorithm plugin development
    ('../algorithm_plugins/base_plugin.py', 'algorithm_plugins'),
    ('../algorithm_plugins/README.md', 'algorithm_plugins'),
    # Add quantum_machineL resources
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
    pathex=['../'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    cipher=block_cipher
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)


exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='UnitaryLab',  # The name of the final executable
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Set to False if you are building a GUI application
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='UnitaryLab',
)
app = BUNDLE(
    coll,
    name='UnitaryLab.app',  # The name of your .app bundle
    icon='logo_temprary.icns',  # Path to your application's icon file
    bundle_identifier='com.SCIAI.UnitaryLab',  # A unique identifier for your app
)

