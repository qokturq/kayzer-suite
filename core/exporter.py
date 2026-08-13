import json
import os
from datetime import datetime
from dataclasses import asdict


def _default_desktop_path() -> str:
    """Kullanıcının Masaüstü klasörünü döndürür. Yoksa oluşturur."""
    home = os.path.expanduser("~")
    desktop = os.path.join(home, "Desktop")
    os.makedirs(desktop, exist_ok=True)
    return desktop


def export_report_json(report: dict, output_dir: str = None) -> str:
    """
    Rapor sözlüğünü JSON olarak diske yazar.
    output_dir verilmezse varsayılan olarak Masaüstü kullanılır.
    Dönüş değeri: yazılan dosyanın tam yolu.
    """
    output_dir = output_dir or _default_desktop_path()
    os.makedirs(output_dir, exist_ok=True)

    safe_target = "".join(c if c.isalnum() else "_" for c in report["target"]).strip("_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"kayzer_{safe_target}_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)

    serializable_report = dict(report)
    serializable_report["results"] = [asdict(r) for r in report["results"]]
    serializable_report["export_date"] = datetime.now().isoformat()

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(serializable_report, f, ensure_ascii=False, indent=2)

    return filepath
