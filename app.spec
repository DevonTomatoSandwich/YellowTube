# -*- mode: python ; coding: utf-8 -*-

# Add resources
#  first arg is src:    the file relative to the repo
#  second arg is dest:  the directory inside ...\AppData\Local\Temp\_MEI...\ where it will land
added_data = [
    ('resources/about.png', 'YellowTube/resources'),
    ('resources/icon.ico', 'YellowTube/resources'),
    ('resources/settings.png', 'YellowTube/resources'),
    ('resources/loading.gif', 'YellowTube/resources'),
]

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=added_data,
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='YellowTube',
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
    icon=['resources/icon.ico']
)
