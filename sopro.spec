# -*- mode: python ; coding: utf-8 -*-
"""Build do Sopro em modo *onedir* (docs/09 §3.1–§3.2).

Embutimos o código, os dados (catálogo de modelos + pacotes de domínio) e as
dependências nativas. Os **modelos** ficam de fora: são baixados no primeiro uso
com verificação de sha256 (docs/08 §3–§4).
"""

import re
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_dynamic_libs
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo,
    StringFileInfo,
    StringStruct,
    StringTable,
    VarFileInfo,
    VarStruct,
    VSVersionInfo,
)


def _version_info():
    text = Path("src/sopro/__init__.py").read_text(encoding="utf-8")
    match = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    version = match.group(1) if match else "0.0.0"
    parts = [int(part) for part in re.findall(r"\d+", version)[:4]]
    while len(parts) < 4:
        parts.append(0)
    return version, tuple(parts)


_VERSION, _VERSION_PARTS = _version_info()
_VERSION_TEXT = ".".join(str(part) for part in _VERSION_PARTS)
VERSION_INFO = VSVersionInfo(
    ffi=FixedFileInfo(filevers=_VERSION_PARTS, prodvers=_VERSION_PARTS),
    kids=[
        StringFileInfo(
            [
                StringTable(
                    "040904B0",
                    [
                        StringStruct("CompanyName", "Mantenedores do Sopro"),
                        StringStruct("FileDescription", f"Sopro {_VERSION}"),
                        StringStruct("FileVersion", _VERSION_TEXT),
                        StringStruct("InternalName", "Sopro"),
                        StringStruct(
                            "LegalCopyright",
                            "Copyright (c) Mantenedores do Sopro",
                        ),
                        StringStruct("OriginalFilename", "Sopro.exe"),
                        StringStruct("ProductName", "Sopro"),
                        StringStruct("ProductVersion", _VERSION_TEXT),
                    ],
                )
            ]
        ),
        VarFileInfo([VarStruct("Translation", [1033, 1200])]),
    ],
)

DATAS = [
    ("data/models.json", "data"),
    ("data/domains", "data/domains"),
    ("src/sopro/platform/popup/assets", "sopro/platform/popup/assets"),
]
BINARIES = []
HIDDENIMPORTS = []

# Dependências com importação dinâmica (DLLs/criptografias que o analisador não vê).
NATIVE_PACKAGES = (
    "faster_whisper",
    "ctranslate2",
    "tokenizers",
    "onnxruntime",
    "av",
    "pyaudiowpatch",
    "numpy",
)
for _package in NATIVE_PACKAGES:
    try:
        _datas, _binaries, _hidden = collect_all(_package)
    except Exception:
        continue
    DATAS += _datas
    BINARIES += _binaries
    HIDDENIMPORTS += _hidden

for _package in ("ctranslate2", "onnxruntime"):
    BINARIES += collect_dynamic_libs(_package)

DATAS += collect_data_files("PySide6", includes=["**/translations/*.qm"])

a = Analysis(
    ["src/sopro/app/__main__.py"],
    pathex=["src"],
    datas=DATAS,
    binaries=BINARIES,
    hiddenimports=HIDDENIMPORTS,
    excludes=["tkinter", "matplotlib", "pandas"],
)
pyz = PYZ(a.pure, a.zipped_data)
exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name="Sopro",
    console=False,
    icon="src/sopro/platform/popup/assets/sopro.ico",
    version=VERSION_INFO,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    name="Sopro",
)
