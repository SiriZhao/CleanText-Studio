import sys

from PyInstaller.utils.hooks import collect_data_files
from pathlib import Path
import runpy

version = runpy.run_path('src/cleantext_studio/version.py')['__version__']
is_windows = sys.platform == 'win32'
is_macos = sys.platform == 'darwin'
version_file = None
if is_windows:
    # FixedFileInfo needs four integers. Keep the full prerelease string in StringFileInfo.
    version_core = version.partition('-')[0].partition('+')[0]
    version_tuple = tuple(int(part) for part in version_core.split('.')) + (0,)
    version_file = Path('build/version_info.txt')
    version_file.parent.mkdir(parents=True, exist_ok=True)
    version_file.write_text(f'''VSVersionInfo(
      ffi=FixedFileInfo(filevers={version_tuple}, prodvers={version_tuple}, mask=0x3f,
        flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
      kids=[StringFileInfo([StringTable('080404b0', [
        StringStruct('CompanyName', 'SiriZhao'),
        StringStruct('FileDescription', 'CleanText Studio'),
        StringStruct('FileVersion', '{version}'),
        StringStruct('InternalName', 'CleanText Studio'),
        StringStruct('LegalCopyright', 'Copyright (c) 2026 SiriZhao'),
        StringStruct('OriginalFilename', 'CleanText Studio.exe'),
        StringStruct('ProductName', 'CleanText Studio'),
        StringStruct('ProductVersion', '{version}')])]),
        VarFileInfo([VarStruct('Translation', [2052, 1200])])]
    )''', encoding='utf-8')

datas = collect_data_files('emoji') + collect_data_files('keyring') + [('assets/icon.png', 'assets'), ('assets/icons/*.svg', 'assets/icons'), ('assets/icons/LUCIDE-LICENSE.txt', 'assets/icons'), ('LICENSE', '.'), ('src/cleantext_studio/i18n/translations/*.json', 'cleantext_studio/i18n/translations'), ('src/cleantext_studio/llm/prompts/*.txt', 'cleantext_studio/llm/prompts')]
hidden_imports = ['PySide6.QtSvg', 'openai', 'anthropic', 'certifi']
if is_windows:
    hidden_imports.append('keyring.backends.Windows')
datas += [
    ('assets/design-system/tokens.json', 'assets/design-system'),
    ('assets/sponsors/config.json', 'assets/sponsors'),
]
for extension in ('png', 'jpg', 'jpeg', 'webp'):
    if list(Path('assets/sponsors').glob(f'*.{extension}')):
        datas.append((f'assets/sponsors/*.{extension}', 'assets/sponsors'))

a = Analysis(['src/cleantext_studio/main.py'], pathex=['src'], binaries=[('src/cleantext_studio/_native/*', 'cleantext_studio/_native')], datas=datas, hiddenimports=hidden_imports, hookspath=[], runtime_hooks=[], excludes=['PySide6.QtVirtualKeyboard', 'PySide6.QtVirtualKeyboard.Styles'], noarchive=False)
GPL_ONLY_QT_MODULES = (
    'qt6canvaspainter',
    'qt6coap',
    'qt6graphs',
    'qt6grpc',
    'qt6httpserver',
    'qt6lottie',
    'qt6mqtt',
    'qt6networkauth',
    'qt6networkauthorization',
    'qt6qmlcompiler',
    'qt6quick3d',
    'qt6quick3dphysics',
    'qt6quicktimeline',
    'qt6virtualkeyboard',
    'qt6waylandcompositor',
    'qtvirtualkeyboard',
    'virtualkeyboard',
)

def is_gpl_only_qt_asset(entry):
    destination = entry[0].replace('\\', '/').casefold()
    return any(module in destination for module in GPL_ONLY_QT_MODULES)

a.binaries = [entry for entry in a.binaries if not is_gpl_only_qt_asset(entry)]
a.datas = [entry for entry in a.datas if not is_gpl_only_qt_asset(entry)]
if any(is_gpl_only_qt_asset(entry) for entry in [*a.binaries, *a.datas]):
    raise SystemExit('Unlicensed GPL-only Qt module assets must not be packaged.')
pyz = PYZ(a.pure)
exe_options = dict(
    exclude_binaries=True,
    name='CleanText Studio',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
if is_windows:
    exe_options['icon'] = 'assets/icon.ico'
    exe_options['version'] = str(version_file)
if is_macos:
    exe_options['icon'] = 'assets/icon.icns'
exe = EXE(pyz, a.scripts, [], **exe_options)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='CleanText Studio')
if is_macos:
    app = BUNDLE(
        coll,
        name='CleanText Studio.app',
        icon='assets/icon.icns',
        bundle_identifier='com.sirizhao.cleantextstudio',
        info_plist={
            'CFBundleDisplayName': 'CleanText Studio',
            'CFBundleName': 'CleanText Studio',
            'CFBundleShortVersionString': version,
            'NSHighResolutionCapable': True,
            'NSHumanReadableCopyright': 'Copyright (c) 2026 SiriZhao',
        },
    )
