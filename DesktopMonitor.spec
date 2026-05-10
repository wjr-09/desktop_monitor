# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec for Desktop Monitor
Windows: pyinstaller DesktopMonitor.spec
Linux:   pyinstaller DesktopMonitor.spec
macOS:   pyinstaller DesktopMonitor.spec
"""

import sys
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

# 需要强制包含的隐藏模块
hidden_imports = [
    'psutil',
    'psutil._pswindows',
    'psutil._pslinux',
    'psutil._psosx',
    'pyqtgraph',
    'pyqtgraph.graphicsItems',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'sqlite3',
]

# GPUtil 是可选的（只有 NVIDIA GPU 需要）
try:
    import GPUtil
    hidden_imports.append('GPUtil')
except ImportError:
    pass

a = Analysis(
    ['main.py'],
    pathex=[SPECPATH],
    binaries=[],
    datas=[],
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy.tests',
        'scipy',
        'pandas',
        'PIL',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 根据平台选择选项
if sys.platform == 'darwin':
    # macOS: .app bundle
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name='DesktopMonitor',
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
    )
    app = BUNDLE(
        exe,
        name='DesktopMonitor.app',
        icon=None,
        bundle_identifier='com.desktopmonitor.app',
        version='1.0.0',
    )
elif sys.platform == 'win32':
    # Windows: single .exe
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='DesktopMonitor',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=None,
    )
else:
    # Linux: single executable
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='DesktopMonitor',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=None,
    )
