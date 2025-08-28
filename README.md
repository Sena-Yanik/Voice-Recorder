# 🎙️ Ses Kaydedici Uygulaması

Bu proje, **Python** tabanlı bir ses kaydedici ve oynatıcı
uygulamasıdır. Kullanıcılar mikrofon aracılığıyla ses kaydı alabilir,
kaydedilen sesleri kategorilere ayırabilir, dinleyebilir,
duraklatabilir, silebilir ve paylaşabilir. Ayrıca ses dalgası **gerçek
zamanlı** olarak görselleştirilir.

------------------------------------------------------------------------

## 🚀 Özellikler

-   ✅ Mikrofon ile ses kaydı
-   ✅ Gerçek zamanlı dalga formu görselleştirme
-   ✅ Kategorilere göre kayıt düzenleme
-   ✅ Kayıtları oynatma, duraklatma, devam ettirme, durdurma
-   ✅ Ses dosyalarını silme veya paylaşma
-   ✅ Dosya yolunu panoya kopyalama
-   ✅ Basit ve kullanıcı dostu arayüz

------------------------------------------------------------------------

## 📂 Proje Yapısı

    ├── fonksiyon.py   # Ses işleme ve kayıt/oynatma fonksiyonları
    ├── ui.py          # Tkinter kullanıcı arayüzü
    ├── main.py        # Uygulamanın giriş noktası
    ├── recordings/    # Kaydedilen ses dosyalarının saklandığı klasör

------------------------------------------------------------------------

## ⚙️ Gereksinimler

Projeyi çalıştırmadan önce aşağıdaki kütüphanelerin kurulu olduğundan
emin olun:

``` bash
pip install sounddevice scipy matplotlib numpy pillow pyperclip
```

Python sürümü: **3.8+**

------------------------------------------------------------------------

## ▶️ Çalıştırma

1.  Depoyu bilgisayarınıza indirin veya kopyalayın.
2.  Terminal veya komut satırında proje klasörüne gidin.
3.  Aşağıdaki komutu çalıştırın:

``` bash
python main.py
```

------------------------------------------------------------------------

## 🖼️ Arayüz

-   **Kayıt Başlat / Durdur:** Mikrofon kaydını başlatır ve bitirir.
-   **Dalga Formu:** Kaydın gerçek zamanlı ses dalgasını gösterir.
-   **Kayıt Listesi:** Kaydedilen tüm ses dosyalarını listeler.
-   **Oynat / Duraklat / Durdur:** Ses dosyalarını kontrol eder.
-   **Kategori Değiştir:** Kaydı farklı bir kategoriye taşır.
-   **Sil / Paylaş / Yolu Kopyala:** Kayıt yönetimi için yardımcı
    işlemler.

------------------------------------------------------------------------

## 📌 Notlar

-   Arka plan görseli için `background.jpg` dosyası aynı klasörde
    bulunmalıdır.
-   Uygulama simgesi için `ikon.png` dosyası da proje klasöründe yer
    almalıdır.
-   Kayıtlar otomatik olarak **recordings/** klasörüne `.wav` formatında
    kaydedilir.

------------------------------------------------------------------------
