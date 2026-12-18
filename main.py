import sys
import time
import os
from core.engine import OSINTEngine
from core.exporter import export_report_json
from core.textutil import validate_target

# Terminal Renk Kodları (ANSI)
COLOR_RESET = "\033[0m"
COLOR_BOLD = "\033[1m"
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_RED = "\033[91m"
COLOR_GRAY = "\033[90m"
COLOR_PURPLE = "\033[35m"
COLOR_CYAN = "\033[96m"

def clear_screen():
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
                                                          
                                                           
             S U I T E  v1.2 {COLOR_GRAY}(OSINT Framework){COLOR_RESET}
{COLOR_GRAY}------------------------------------------------------------{COLOR_RESET}"""
    print(banner)

def show_loading_status(target_name: str, mode: str):
    """Profesyonel tarama ve yükleme adımları simülasyonu"""
    steps = [
        "Açık kaynak ağ istihbarat modülleri yükleniyor...",
        "Arama motorları (DuckDuckGo / Bing / Yandex) hazırlanıyor...",
        "Dork matrisleri oluşturuluyor...",
        f"'{target_name}' için dijital ayak izi taranıyor...",
        "Çapraz doğrulama ve skorlama motoru çalıştırılıyor...",
        "Sonuçlar analiz ediliyor ve rapor derleniyor..."
    ]

    print(f"\n{COLOR_YELLOW}[*] Başlatılıyor: {mode.upper()} OSINT Modülü{COLOR_RESET}\n")

    for i, step in enumerate(steps, 1):
        sys.stdout.write(f"\r{COLOR_RED}[+] ({i}/{len(steps)}) {step}{COLOR_RESET}")
        sys.stdout.flush()

        for spinner in ["|", "/", "-", "\\"]:
            sys.stdout.write(f" {COLOR_BOLD}{spinner}{COLOR_RESET}")
            sys.stdout.flush()
            time.sleep(0.12)
            sys.stdout.write("\b")

        print(f" {COLOR_GREEN}[200 OK]{COLOR_RESET}")
    print()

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
    print(f"{COLOR_BOLD} KAYZER SUITE ANALİZ RAPORU [{rapor['mode'].upper()}]{COLOR_RESET}")
    print(f" Hedef: {COLOR_RED}{rapor['target'].upper()}{COLOR_RESET}")
    print(f"{COLOR_GREEN}{'=' * 60}{COLOR_RESET}")
    print(f" Dijital Ayak İzi Skoru : {COLOR_YELLOW}{rapor['visibility_score']}{COLOR_RESET}")
    print(f" Bulunan Toplam Kayıt   : {COLOR_YELLOW}{rapor['total_records_found']}{COLOR_RESET}")
    print(f"{COLOR_GRAY}{'-' * 60}{COLOR_RESET}")

    if rapor["results"]:
        print(f"\n{COLOR_GREEN}[+] Tespit Edilen İzler ve Kaynaklar:{COLOR_RESET}\n")
        for idx, res in enumerate(rapor["results"], 1):
            print(f"  {COLOR_RED}{idx}. [{res.source_type}]{COLOR_RESET} {COLOR_BOLD}{res.title}{COLOR_RESET}")
            print(f"     {COLOR_GRAY}URL:{COLOR_RESET} {res.url}")
            print(f"     {COLOR_GRAY}Özet:{COLOR_RESET} {res.snippet}")
            print(f"     {COLOR_GRAY}Katkı Skoru:{COLOR_RESET} {COLOR_YELLOW}{res.score}{COLOR_RESET}\n")
    else:
        print(f"\n{COLOR_RED}[-] Aranan kriterlere uygun herhangi bir kayıt bulunamadı.{COLOR_RESET}")

def handle_post_report_actions(rapor: dict):
    """Rapor gösterildikten sonra kullanıcıya menü / export seçeneği sunar."""
    while True:
        print(f"\n{COLOR_GRAY}------------------------------------------------------------{COLOR_RESET}")
        print(f" {COLOR_CYAN}1.{COLOR_RESET} Ana menüye dön")
        print(f" {COLOR_CYAN}9.{COLOR_RESET} Sonuçları JSON olarak dışa aktar {COLOR_GRAY}(Masaüstü){COLOR_RESET}")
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

def main():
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

            engine = OSINTEngine(hedef)
            rapor = engine.run_investigation(mode=mode, sub_mode=sub_mode)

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
