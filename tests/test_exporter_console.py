import json
import os
import re
from dataclasses import dataclass

from core.exporter import export_report_json, safe_filename_part
from core.textutil import tr_upper
from scrapers.web_search import WebResult


def report(target="İsmail Işık"):
    return {"target": target, "mode": "Tam Eşleşme", "visibility_score": 0.4,
            "total_records_found": 1,
            "results": [WebResult("Başlık ğüşiöç", "https://a.com", "özet", "Web Sitesi", 0.15)]}


def test_export_utf8_roundtrip(tmp_path):
    p = export_report_json(report(), str(tmp_path))
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    assert data["results"][0]["title"] == "Başlık ğüşiöç"
    assert "ğüşiöç" in open(p, encoding="utf-8").read()  # ensure_ascii=False


def test_filename_safe_and_ascii():
    assert safe_filename_part("İsmail Işık") == "ismail_isik"
    assert safe_filename_part("???") == "hedef"
    assert safe_filename_part("CON") == "hedef_con"
    assert len(safe_filename_part("a" * 500)) <= 40
    assert re.fullmatch(r"[a-z0-9_]+", safe_filename_part("Ünlü/Kişi:*?"))


def test_no_overwrite_same_instant(tmp_path):
    paths = {export_report_json(report(), str(tmp_path)) for _ in range(5)}
    assert len(paths) == 5


def test_default_dir_env_and_no_desktop(tmp_path, monkeypatch):
    monkeypatch.setenv("KAYZER_REPORT_DIR", str(tmp_path / "out"))
    p = export_report_json(report())
    assert os.path.dirname(p) == str(tmp_path / "out")


def test_default_dir_is_project_reports(monkeypatch):
    from core import exporter
    monkeypatch.delenv("KAYZER_REPORT_DIR", raising=False)
    assert exporter._default_report_dir().endswith("reports")


def test_tr_upper_in_report():
    assert tr_upper("ismail") == "İSMAİL"


def test_frozen_report_dir_is_next_to_executable(tmp_path, monkeypatch):
    import sys
    from core import exporter
    monkeypatch.delenv("KAYZER_REPORT_DIR", raising=False)
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "KayzerSuite-linux-x64"))
    assert exporter._default_report_dir() == str(tmp_path / "reports")


def test_build_artifact_names(monkeypatch):
    import importlib, sys, types
    sys.modules.setdefault("PyInstaller", types.ModuleType("PyInstaller"))
    sys.modules.setdefault("PyInstaller.__main__", types.ModuleType("PyInstaller.__main__"))
    build = importlib.import_module("build")
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr("platform.machine", lambda: "AMD64")
    assert build.artifact_name() == "KayzerSuite-windows-x64"
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr("platform.machine", lambda: "x86_64")
    assert build.artifact_name() == "KayzerSuite-linux-x64"
