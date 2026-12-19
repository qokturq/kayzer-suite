import sys
import time
import os
from core import __version__
from core.engine import OSINTEngine
from core.exporter import export_report_json
from core.textutil import validate_target, tr_upper, strip_control

def _setup_console():
    """Konsolu UTF-8'e zorlar (Windows cp1252/cp857 çökmelerini önler) ve
    ANSI desteğini denetler. Renk desteği varsa True döner."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    # Pipe/yönlendirilmiş girdi (echo ... | exe) Windows'ta cp1252 çözülür ve
    # Türkçe hedef adı bozulur (GÃ¶ktÃ¼rk). Gerçek konsola dokunmadan UTF-8 yap.
    try:
        if not sys.stdin.isatty():
            sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError, OSError):
        pass
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty():
        return False
    if os.name == "nt":
        os.system("")  # Windows 10+ konsolunda ANSI/VT modunu açar
        return bool(os.environ.get("WT_SESSION") or os.environ.get("ANSICON")
                    or sys.getwindowsversion().major >= 10)  # type: ignore[attr-defined]
    return os.environ.get("TERM", "") != "dumb"


_COLOR = _setup_console()


def _c(code: str) -> str:
    return code if _COLOR else ""


# Terminal Renk Kodları (ANSI) - destek yoksa boş
COLOR_RESET = _c("\033[0m")
COLOR_BOLD = _c("\033[1m")
COLOR_GREEN = _c("\033[92m")
COLOR_YELLOW = _c("\033[93m")
COLOR_RED = _c("\033[91m")
COLOR_GRAY = _c("\033[90m")
COLOR_PURPLE = _c("\033[35m")
COLOR_CYAN = _c("\033[96m")

def clear_screen():
    if sys.stdout.isatty():
        os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    clear_screen()
    banner = f"""{COLOR_RED}{COLOR_BOLD}
                                                          
▀██   ██▀ ▀█▄     ▀██   ██▀ ▄██▀▀██▀ ▀██████▄  ▀████▄ 
 ▒▌   ░█   ▒██▄    ▒▌  ▐░█  ░█   ▐▒    ▒█▌ ▀▒▌  ▒█▀░█▌
 ▒▌   ░    ▒▌ ▀█   ▒▌  ▐░        ▐▒    ▒█▌  ░▌  ▒▌ ▐░█
 ▒█▄▄█▀    ▒▌  █▌  ▀█▄▄▄▒█   ▄▄▄▄█▀    ▒█▀▀     ▒▌ ▐▒█
 ░▌  ▀▒▄   ░▌ ▄██      ▐▒█  ▒█         ▒█       ░▌▄█▀ 
 ░▌   ░█   ░▌▀▀██  ░▌  ▐░█  ░█         ░█   ▒   ░▌ ▀░▌
 ░▌   ░█   ░▌  ▒█  ░▌  ▐░█  ░█         ░█  ▐░   ░▌ ▐▒█
 ░▌   ░█   ░▌  ░█  ░▌  ▐░█  ░█   ▐░    ░█ ▄░▌   ░▌ ▐░█
 ░▄   ░█   ░▌  ░█  ░█  ▐░█  ░█▄  █░   ▄███▀    ▄░▌  ██
▀▀▀   ▀▀▀ ▀▀▀  ▀▀ ▀▀▀▀▀▀▀    ▀▀▀▀▀▀    ▀        ▀▌  █▀
                                                          
                                                           
             S U I T E  v{__version__} {COLOR_GRAY}(OSINT Framework){COLOR_RESET}
{COLOR_GRAY}------------------------------------------------------------{COLOR_RESET}"""
    print(banner)

def show_loading_status(target_name: str, mode: str):
    """Gerçek durum bilgisi: yalnızca yapılacak işlemi bildirir (sahte ilerleme yok)."""
    print(f"\n{COLOR_YELLOW}[*] Başlatılıyor: {tr_upper(mode)} OSINT Modülü{COLOR_RESET}")
    print(f"{COLOR_RED}[+] DuckDuckGo sorgulanıyor: '{target_name}' "
          f"(hata olursa otomatik yeniden denenir)...{COLOR_RESET}\n")

def show_menu():
    print(f"\n{COLOR_BOLD}[ ANA MENÜ ]{COLOR_RESET}")
    print(f" {COLOR_RED}1.{COLOR_RESET} Hedef OSINT {COLOR_GRAY}(Nokta Atışı Sorgu){COLOR_RESET}")
    print(f" {COLOR_RED}2.{COLOR_RESET} Detaylı OSINT {COLOR_GRAY}(Sosyal Ağ & Çapraz Tarama){COLOR_RESET}")
    print(f" {COLOR_RED}3.{COLOR_RESET} Hakkında / Sistem Bilgisi")
    print(f" {COLOR_RED}4.{COLOR_RESET} Çıkış")
    print(f"{COLOR_GRAY}------------------------------------------------------------{COLOR_RESET}")

def show_smart_submenu():
    print(f"\n{COLOR_BOLD}[ DETAYLI OSINT - TARAMA TÜRÜ ]{COLOR_RESET}")
    print(f" {COLOR_CYAN}1.{COLOR_RESET} Sosyal Medya {COLOR_GRAY}(LinkedIn, Instagram, GitHub, X, vb.){COLOR_RESET}")
    print(f" {COLOR_CYAN}2.{COLOR_RESET} Haber Siteleri {COLOR_GRAY}(Ulusal haber kaynakları){COLOR_RESET}")
    print(f"{COLOR_GRAY}------------------------------------------------------------{COLOR_RESET}")

def get_smart_sub_mode() -> str:
    show_smart_submenu()
    while True:
        secim = input(f"{COLOR_BOLD}Tarama türü (1-2): {COLOR_RESET}").strip()
        if secim == "1":
            return "social"
        elif secim == "2":
            return "news"
        else:
            print(f"{COLOR_RED}[-] Geçersiz seçim! Lütfen 1 veya 2 girin.{COLOR_RESET}")

def print_report(rapor: dict):
    print(f"\n{COLOR_GREEN}{'=' * 60}{COLOR_RESET}")
    print(f"{COLOR_BOLD} KAYZER SUITE ANALİZ RAPORU [{tr_upper(rapor['mode'])}]{COLOR_RESET}")
    print(f" Hedef: {COLOR_RED}{tr_upper(rapor['target'])}{COLOR_RESET}")
    print(f"{COLOR_GREEN}{'=' * 60}{COLOR_RESET}")
    print(f" Dijital Ayak İzi Skoru : {COLOR_YELLOW}{rapor['visibility_score']}{COLOR_RESET}")
    print(f" Bulunan Toplam Kayıt   : {COLOR_YELLOW}{rapor['total_records_found']}{COLOR_RESET}")
    print(f"{COLOR_GRAY}{'-' * 60}{COLOR_RESET}")

    if rapor.get("status") == "error":
        print(f"\n{COLOR_RED}[!] ARAMA BAŞARISIZ: Sonuç alınamadı. Bu, 'kayıt yok' anlamına GELMEZ.{COLOR_RESET}")
        for err in rapor.get("errors", []):
            print(f"    {COLOR_GRAY}- {err}{COLOR_RESET}")
        print(f"    {COLOR_GRAY}Ağ/proxy bağlantınızı kontrol edip tekrar deneyin "
              f"(rate-limit için birkaç dakika bekleyin).{COLOR_RESET}")
    elif rapor.get("errors"):
        print(f"\n{COLOR_YELLOW}[!] Geçici hatalar yaşandı ama yeniden denemeyle sonuç alındı:{COLOR_RESET}")
        for err in rapor["errors"]:
            print(f"    {COLOR_GRAY}- {err}{COLOR_RESET}")

    if rapor["results"]:
        print(f"\n{COLOR_GREEN}[+] Tespit Edilen İzler ve Kaynaklar:{COLOR_RESET}\n")
        for idx, res in enumerate(rapor["results"], 1):
            print(f"  {COLOR_RED}{idx}. [{res.source_type}]{COLOR_RESET} {COLOR_BOLD}{strip_control(res.title)}{COLOR_RESET}")
            print(f"     {COLOR_GRAY}URL:{COLOR_RESET} {strip_control(res.url)}")
            print(f"     {COLOR_GRAY}Özet:{COLOR_RESET} {strip_control(res.snippet)}")
            print(f"     {COLOR_GRAY}Katkı Skoru:{COLOR_RESET} {COLOR_YELLOW}{res.score}{COLOR_RESET}\n")
    elif rapor.get("status") != "error":
        print(f"\n{COLOR_RED}[-] Aranan kriterlere uygun herhangi bir kayıt bulunamadı.{COLOR_RESET}")

def handle_post_report_actions(rapor: dict):
    """Rapor gösterildikten sonra kullanıcıya menü / export seçeneği sunar."""
    while True:
        print(f"\n{COLOR_GRAY}------------------------------------------------------------{COLOR_RESET}")
        print(f" {COLOR_CYAN}1.{COLOR_RESET} Ana menüye dön")
        print(f" {COLOR_CYAN}9.{COLOR_RESET} Sonuçları JSON olarak dışa aktar {COLOR_GRAY}(reports/ klasörü){COLOR_RESET}")
        secim = input(f"\n{COLOR_BOLD}Seçiminiz (1 / 9): {COLOR_RESET}").strip()

        if secim == "1":
            return
        elif secim == "9":
            try:
                filepath = export_report_json(rapor)
                print(f"\n{COLOR_GREEN}[+] Rapor başarıyla dışa aktarıldı:{COLOR_RESET}")
                print(f"    {COLOR_YELLOW}{filepath}{COLOR_RESET}")
            except Exception as e:
                print(f"\n{COLOR_RED}[-] Export sırasında hata oluştu: {e}{COLOR_RESET}")
            # Export sonrası tekrar seçim sunulur (menüye dönmek isteyebilir)
        else:
            print(f"\n{COLOR_RED}[-] Geçersiz seçim! Lütfen 1 veya 9 girin.{COLOR_RESET}")

def selftest() -> int:
    """Paketlenmiş sürümde bağımlılıkların (ddgs/primp/lxml/certifi) yüklenebildiğini
    ve CA sertifika yolunun var olduğunu doğrular. Ağ erişimi gerektirmez."""
    import importlib
    failed = []
    for mod in ("ddgs", "ddgs.exceptions", "primp", "lxml.etree", "certifi"):
        try:
            importlib.import_module(mod)
        except Exception as e:  # noqa: BLE001
            failed.append(f"{mod}: {e.__class__.__name__}: {e}")
    try:
        import certifi
        if not os.path.exists(certifi.where()):
            failed.append(f"certifi CA dosyası yok: {certifi.where()}")
        from ddgs import DDGS
        DDGS(timeout=5).__enter__().__exit__(None, None, None)
    except Exception as e:  # noqa: BLE001
        failed.append(f"DDGS başlatılamadı: {e.__class__.__name__}: {e}")
    frozen = bool(getattr(sys, "frozen", False))
    if failed:
        print(f"SELFTEST FAIL (frozen={frozen})")
        for f in failed:
            print(f" - {f}")
        return 1
    print(f"SELFTEST OK (frozen={frozen}, v{__version__})")
    return 0


def main():
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    try:
        _main_loop()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{COLOR_RED}[*] Çıkış yapılıyor...{COLOR_RESET}\n")
        sys.exit(0)


def _main_loop():
    while True:
        print_banner()
        show_menu()
        secim = input(f"{COLOR_BOLD}Seçiminiz (1-4): {COLOR_RESET}").strip()

        if secim in ["1", "2"]:
            mode = "strict" if secim == "1" else "smart"
            sub_mode = "social"

            if mode == "smart":
                sub_mode = get_smart_sub_mode()

            print(f"\n{COLOR_GRAY}----------------------------------------{COLOR_RESET}")
            hedef = input(f"{COLOR_YELLOW}[?] Aratılacak Hedef Kişi (Ad Soyad): {COLOR_RESET}").strip()
            print(f"{COLOR_GRAY}----------------------------------------{COLOR_RESET}")

            try:
                hedef = validate_target(hedef)
            except ValueError as e:
                print(f"\n{COLOR_RED}[-] Hata: {e}{COLOR_RESET}")
                time.sleep(1.5)
                continue

            mode_label = "Hedef OSINT" if mode == "strict" else "Detaylı OSINT"

            show_loading_status(hedef, mode_label)

            try:
                engine = OSINTEngine(hedef)
                rapor = engine.run_investigation(mode=mode, sub_mode=sub_mode)
            except Exception as e:  # noqa: BLE001 - ana döngü çökmesin
                print(f"\n{COLOR_RED}[-] Tarama sırasında beklenmeyen hata: {e}{COLOR_RESET}")
                time.sleep(1.5)
                continue

            print_report(rapor)
            handle_post_report_actions(rapor)

        elif secim == "3":
            print(f"\n{COLOR_GRAY}~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~{COLOR_RESET}")
            print(f"{COLOR_BOLD} KAYZER SUITE OSINT FRAMEWORK{COLOR_RESET}")
            print(" Hedef odaklı veri toplama ve dijital iz analiz motoru.")
            print(f" {COLOR_GRAY}Arama Motoru:{COLOR_RESET} DuckDuckGo")
            print(f" {COLOR_GRAY}Developer:{COLOR_RESET} Göktürk Vural")
            print(f"{COLOR_GRAY}~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~{COLOR_RESET}")
            input(f"\n{COLOR_GRAY}[Ana menüye dönmek için Enter tuşuna basın...]{COLOR_RESET}")

        elif secim == "4":
            print(f"\n{COLOR_RED}[*] Kayzer Suite kapatılıyor... Güvenli günler dileriz!{COLOR_RESET}\n")
            sys.exit(0)
        else:
            print(f"\n{COLOR_RED}[-] Geçersiz seçim! Lütfen 1 ile 4 arasında bir sayı girin.{COLOR_RESET}")
            time.sleep(1.2)

if __name__ == "__main__":
    main()
