# PyInstaller build of the desktop program, from the repository root:
#   pyinstaller --noconfirm installer/desktop/ArhivaNotariala.spec
# Result: dist/ArhivaNotariala/ArhivaNotariala.exe with its files in dist/ArhivaNotariala/_internal.
# Tesseract is not part of this build: the installer puts it in a "tesseract" folder next to the .exe.

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = SPECPATH + "/../.."

hidden = (
    collect_submodules("uvicorn")
    + collect_submodules("app")
    + ["webview.platforms.edgechromium", "webview.platforms.winforms", "pystray._win32"]
)

a = Analysis(
    [SPECPATH + "/porneste.py"],
    pathex=[ROOT],
    datas=[(ROOT + "/app/static", "app/static")] + collect_data_files("webview"),
    hiddenimports=hidden,
    excludes=["torch", "sentence_transformers", "transformers", "tkinter", "matplotlib", "pytest", "IPython"],
    # pystray is LGPL: kept as plain .py files that anyone can replace.
    module_collection_mode={"pystray": "py"},
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ArhivaNotariala",
    icon=ROOT + "/installer/arhiva.ico",
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name="ArhivaNotariala")
