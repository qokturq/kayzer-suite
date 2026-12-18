import json
import os
import re
import sys
from datetime import datetime
from dataclasses import asdict
from pathlib import Path

from core.textutil import normalize_text

_WINDOWS_RESERVED = {
    "con", "prn", "aux", "nul",
    *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10)),
}
_MAX_NAME_LEN = 40


def _default_report_dir() -> str:
    """Varsayılan rapor klasörü: KAYZER_REPORT_DIR veya <proje>/reports.
    Çalışma dizininden ve işletim sisteminin Masaüstü yapılandırmasından bağımsızdır."""
    env = os.environ.get("KAYZER_REPORT_DIR")
    if env:
        return os.path.abspath(os.path.expanduser(env))
    if getattr(sys, "frozen", False):
        # PyInstaller onefile: __file__ geçici (kapanınca silinen) bir dizindir.
        # Raporlar çalıştırılabilir dosyanın yanındaki reports/ klasörüne yazılır.
        return str(Path(sys.executable).resolve().parent / "reports")
    return str(Path(__file__).resolve().parent.parent / "reports")


def safe_filename_part(target: str) -> str:
    """Her platformda geçerli, ASCII, kısa dosya adı parçası üretir."""
    name = re.sub(r"[^a-z0-9]+", "_", normalize_text(target or "")).strip("_")
    name = name[:_MAX_NAME_LEN].strip("_")
    if not name or name in _WINDOWS_RESERVED:
        name = f"hedef_{name}" if name else "hedef"
    return name


def export_report_json(report: dict, output_dir: str = None) -> str:
    """
    Rapor sözlüğünü JSON olarak diske yazar. Dönüş: yazılan dosyanın tam yolu.
    output_dir verilmezse KAYZER_REPORT_DIR, o da yoksa <proje>/reports kullanılır.
    Mevcut dosyanın üzerine asla yazmaz.
    """
    output_dir = output_dir or _default_report_dir()
    os.makedirs(output_dir, exist_ok=True)

    safe_target = safe_filename_part(report.get("target", ""))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    serializable_report = dict(report)
    serializable_report["results"] = [
        asdict(r) if hasattr(r, "__dataclass_fields__") else r
        for r in report.get("results", [])
    ]
    serializable_report["export_date"] = datetime.now().isoformat()

    for n in range(100):
        suffix = f"_{n}" if n else ""
        filepath = os.path.join(output_dir, f"kayzer_{safe_target}_{timestamp}{suffix}.json")
        try:
            with open(filepath, "x", encoding="utf-8") as f:
                json.dump(serializable_report, f, ensure_ascii=False, indent=2)
            return filepath
        except FileExistsError:
            continue
    raise OSError("Benzersiz rapor dosya adı üretilemedi.")
