# AI-Proctor

AI-Proctor, Django ve Channels tabanlı, Türkçe arayüze sahip yapay zekâ destekli çevrim içi sınav gözetim uygulamasıdır.

## Kurulum
1. Sanal ortam oluşturun ve etkinleştirin.
2. Bağımlılıkları kurun:
   ```bash
   pip install -r requirements.txt
   ```
3. Veritabanını hazırlayın:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
4. Geliştirme sunucusunu ve WebSocket katmanını çalıştırın:
   ```bash
   python manage.py runserver
   ```

## Özellikler
- Kullanıcı kayıt/giriş akışı
- Sınav başlatma, bitirme ve HTML raporları
- WebSocket ile canlı görüntü akışı ve ihlal uyarıları
- Mediapipe, OpenCV, face_recognition ve YOLOv8 entegrasyonları (bağımlılıklar kuruluysa otomatik etkinleşir)
- Yönetici panelinden kullanıcı, sınav ve ihlal yönetimi

## Dosya Yapısı
- `templates/core/`: HTML şablonları (giriş, kayıt, sınav, canlı izleme, rapor)
- `static/core/css/` & `static/core/js/`: Stil ve istemci tarafı gözetim mantığı
- `ai/`: Yapay zekâ tespiti için yardımcı modüller
- `core/`: Django uygulaması, modeller, tüketiciler, görünümler

## Notlar
- YOLO modeli indirilemezse veya ilgili kütüphaneler eksikse sistem zarif şekilde uyarısız çalışır; ihlal üretmez.
- Arayüz tamamen Türkçedir ve mobil uyumlu tasarlanmıştır.
