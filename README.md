<div align="center">

#  Kayzer Suite



![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

Bir hedefin adı üzerinden açık kaynaklardaki dijital ayak izini tarar,
sonuçları kaynak türüne göre sınıflandırır ve raporlar.

</div>

---

##  İçindekiler

- [Özellikler](#-özellikler)
- [Kurulum](#-kurulum)
- [Kullanım](#-kullanım)
- [Proje Yapısı](#-proje-yapısı)
- [Skorlama Mantığı](#-skorlama-mantığı)
- [Etik Kullanım ve Sorumluluk Reddi](#️-etik-kullanım-ve-sorumluluk-reddi)
- [Katkıda Bulunma](#-katkıda-bulunma)
- [Lisans](#-lisans)

---

##  Özellikler

-  **Hedef OSINT (Tam Eşleşme)** — Girilen isim için doğrudan ve kesin arama
-  **Detaylı OSINT (Akıllı Keşif)** — İki alt modla odaklanmış tarama:
-  **Sosyal Medya**: LinkedIn, Instagram, GitHub, X/Twitter
-  **Haber Siteleri**: Ulusal haber kaynakları (Hürriyet, Milliyet, NTV, vb.)
-  **Dijital Ayak İzi Skoru** — Kaynak türüne göre ağırlıklandırılmış otomatik skorlama
-  **Akıllı filtreleme** — Türkçe karakter normalizasyonu ile alakasız sonuçların elenmesi
-  **JSON Export** — Tek tuşla (rapor ekranında `9`) sonuçları dışa aktarma (varsayılan: Masaüstü)
-  **Renkli terminal arayüzü** — Okunabilir, adım adım ilerleyen CLI deneyimi

---

##  Kurulum

```bash
# Repoyu klonlayın
git clone https://github.com/<kullanici-adiniz>/kayzer-suite.git
cd kayzer-suite

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# Çalıştırın
python main.py
```

**Gereksinimler:** Python 3.9 veya üzeri.

---

##  Kullanım

Programı başlattıktan sonra ana menüden bir tarama modu seçin:

```
[ ANA MENÜ ]
1. Hedef OSINT (Nokta Atışı Sorgu)
2. Detaylı OSINT (Sosyal Ağ & Çapraz Tarama)
3. Hakkında / Sistem Bilgisi
4. Çıkış
```

`2` seçilirse, tarama türü için ek bir alt menü açılır:

```
[ DETAYLI OSINT - TARAMA TÜRÜ ]
1. Sosyal Medya
2. Haber Siteleri
```

Tarama tamamlandığında rapor ekranında:
- `1` → Ana menüye dön
- `9` → Sonuçları JSON olarak dışa aktar (varsayılan konum: Masaüstü)

---

## 📁 Proje Yapısı

```
kayzer-suite/
├── main.py                  # CLI giriş noktası ve menü akışı
├── core/
│   ├── engine.py             # Tarama modlarını yöneten ana motor
│   ├── scorer.py              # Görünürlük skoru hesaplama mantığı
│   └── exporter.py            # JSON export işlemleri
├── scrapers/
│   └── web_search.py          # DuckDuckGo tabanlı arama ve sonuç işleme
├── requirements.txt
└── README.md
```

---

##  Skorlama Mantığı

Her sonuç, bulunduğu kaynak türüne göre bir ağırlık puanı alır:

| Kaynak Türü        | Ağırlık |
|---------------------|:-------:|
| PDF Belgesi          | 0.45    |
| LinkedIn Profili      | 0.40    |
| GitHub Hesabı         | 0.35    |
| Haber Sitesi          | 0.35    |
| Sosyal Medya           | 0.25    |
| Genel Web Sitesi        | 0.15    |

Toplam **Dijital Ayak İzi Skoru**, bulunan tüm sonuçların ağırlıklarının toplamıdır.

---

## ⚠️ Etik Kullanım ve Sorumluluk Reddi

Kayzer Suite, yalnızca **halka açık, herkesin erişimine izin verilen** kaynaklardan
(arama motorları, herkese açık sosyal medya profilleri, haber siteleri) veri toplar.
Herhangi bir hesaba yetkisiz erişim, kimlik doğrulama atlatma veya özel/gizli veri
elde etme amacı taşımaz ve böyle bir kullanım desteklenmez.

Bu aracı kullanırken:

- Yalnızca **kendi dijital ayak izinizi** incelemek, **açık rıza ile** yapılan
  arka plan kontrolleri veya **meşru araştırma/gazetecilik** amaçları için kullanın.
- Bulunan bilgileri taciz, ısrarlı takip (stalking), ayrımcılık veya herhangi bir
  kötüye kullanım amacıyla kullanmayın.
- Türkiye'de **KVKK**, AB'de **GDPR** gibi kişisel verilerin korunmasına ilişkin
  yürürlükteki mevzuata uymak kullanıcının sorumluluğundadır.

Bu proje "olduğu gibi" sunulmaktadır; geliştirici, aracın kötüye kullanımından
doğabilecek herhangi bir sorumluluk kabul etmez.

---

## 🤝 Katkıda Bulunma

Katkılar memnuniyetle karşılanır:

1. Bu repoyu fork'layın
2. Yeni bir dal oluşturun (`git checkout -b ozellik/yeni-ozellik`)
3. Değişikliklerinizi commit'leyin (`git commit -m "Yeni özellik eklendi"`)
4. Dalınızı push'layın (`git push origin ozellik/yeni-ozellik`)
5. Bir Pull Request açın

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.

---

<div align="center">

Geliştirici: **Göktürk Vural**

</div>
