"""Kayzer Suite'i tek dosya çalıştırılabilir pakete dönüştürür (PyInstaller).

Kullanım:
    pip install -r requirements-dev.txt
    python build.py                # dist/KayzerSuite-<platform>-x64[.exe]

Çıktı adı: Windows -> KayzerSuite-windows-x64.exe, Linux -> KayzerSuite-linux-x64,
macOS -> KayzerSuite-macos-<arch>.
"""
import platform
import shutil
import sys
from pathlib import Path

import PyInstaller.__main__

# Windows'ta varsayılan konsol kodlaması (cp1252) Türkçe karakterlerde çöker.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError, OSError):
        pass

ROOT = Path(__file__).resolve().parent


def artifact_name() -> str:
    machine = platform.machine().lower()
    arch = "x64" if machine in ("amd64", "x86_64") else machine
    if sys.platform.startswith("win"):
        return f"KayzerSuite-windows-{arch}"
    if sys.platform == "darwin":
        return f"KayzerSuite-macos-{arch}"
    return f"KayzerSuite-linux-{arch}"


def main() -> None:
    name = artifact_name()
    for d in ("build", "dist"):
        shutil.rmtree(ROOT / d, ignore_errors=True)

    PyInstaller.__main__.run([
        str(ROOT / "main.py"),
        "--name", name,
        "--onefile",
        "--console",          # CLI uygulaması: konsol penceresi şart
        "--noconfirm",
        "--clean",
        "--paths", str(ROOT),
        # ddgs dinamik motor modüllerini import ile keşfediyor (pkgutil),
        # bu yüzden veri/alt modüller topluca dahil edilir.
        "--collect-all", "ddgs",
        "--collect-all", "primp",      # ddgs'in HTTP istemcisi (yerel uzantı)
        "--collect-all", "lxml",
        "--collect-all", "certifi",    # CA sertifika paketi (HTTPS için)
        "--hidden-import", "ddgs.engines",
        "--hidden-import", "ddgs.exceptions",
        "--hidden-import", "lxml.etree",
        "--hidden-import", "lxml._elementpath",
        "--exclude-module", "pytest",
        "--distpath", str(ROOT / "dist"),
        "--workpath", str(ROOT / "build"),
        "--specpath", str(ROOT / "build"),
    ])
    out = ROOT / "dist" / (name + (".exe" if sys.platform.startswith("win") else ""))
    print(f"\n[+] Derleme tamamlandi: {out}")


if __name__ == "__main__":
    main()
