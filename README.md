# Kripto Takip Uygulaması

Bu proje, CoinGecko API'sini kullanarak popüler kripto paraların fiyatlarını takip etmenizi sağlayan basit bir web uygulamasıdır. Flask ile geliştirilmiştir ve modern bir arayüze sahiptir.

## Özellikler
- CoinGecko API'den ilk 10 kripto parayı (market cap'e göre) listeler
- Kullanıcıdan coin adı alıp, o coinin güncel fiyatını gösterir
- Modern ve responsive arayüz (Bootstrap ile)
- Hatalı coin adı girildiğinde uyarı verir

## Kurulum
1. Bu repoyu klonlayın veya dosyaları indirin.
2. Gerekli Python paketlerini yükleyin:
   ```bash
   pip install -r requirements.txt
   ```

## Çalıştırma
Aşağıdaki komutla uygulamayı başlatabilirsiniz:
```bash
python main.py
```

Tarayıcınızda [http://127.0.0.1:5000](http://127.0.0.1:5000) adresine gidin.

## Kullanım
- **Ana Sayfa:** Coin arama formu ve menü
- **İlk 10 Coin:** En büyük 10 kripto paranın güncel fiyatları
- **Coin Ara:** Coin adı, sembolü veya ID'siyle arama yapabilirsiniz (örn. `bitcoin`, `btc`, `ethereum`)

## Notlar
- CoinGecko API ücretsizdir ve API anahtarı gerektirmez, ancak çok sık istek atarsanız geçici olarak yanıt alamayabilirsiniz.
- Konsol arayüzü de kodda mevcuttur, ancak varsayılan olarak web arayüzü çalışır.

## Lisans
MIT
