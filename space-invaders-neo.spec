# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [
    ('fonts', 'fonts'),
    ('sprites', 'sprites'),
    ('assets', 'assets'),
    ('ajustes.json', '.'),
    ('progreso.json', '.'),
    ('logros.json', '.'),
    ('high_scores.json', '.'),
    ('tools/ffmpeg.exe', 'tools'),
    ('tools/ffprobe.exe', 'tools'),
    ('tools/ffplay.exe', 'tools'),
]
binaries = []
hiddenimports = [
    'pygame',
    'pygame.font',
    'pygame.mixer',
    'pygame.image',
    'numpy',
    'cv2',
    'media_capture',
    'galeria',
    'menu',
    'core.game',
    'core.renderer',
    'systems.powerup_system',
    'systems.climate_system',
    'sprites_powerups',
    'fondo_animado',
    'animacion_destruccion',
    'sistema_notificaciones',
    'PIL',
    'PIL.Image',
]
tmp_ret = collect_all('pygame')
datas += tmp_ret[0]
binaries += tmp_ret[1]
hiddenimports += tmp_ret[2]


a = Analysis(
    ['main.py'],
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
    name='space-invaders-neo',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='space-invaders-neo',
)
