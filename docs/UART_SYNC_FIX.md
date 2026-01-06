# UART Senkronizasyon Sorunu Düzeltmeleri

## Sorun Analizi

Board #2 (Curtain Control) ile iletişimde **"Senkronizasyon Kayması" (Synchronization Loss)** veya **"Buffer Kirliliği"** sorunu yaşanıyordu. Değerler yer değiştiriyordu (Sıcaklık Basınç, Basınç Işık gibi görünüyordu).

## Sorunun Kök Nedeni

Board #2 **polling tabanlı** UART kullanıyor:
- Komutlar main loop'ta `uart_check_rx` ile kontrol ediliyor
- Komut gelince hemen cevap gönderiliyor
- **Echo yok** (komut geri gönderilmiyor)
- **Senkronizasyon kritik** - her komut-cevap çifti sıralı olmalı

Sorun: API, gönderdiği sorgunun cevabını değil, buffer'da kalan bir önceki cevabı okuyordu.

## Uygulanan Düzeltmeler

### 1. Buffer Temizleme (Flush) İşlemi

**Yapılan Değişiklikler:**
- Her komut göndermeden **ÖNCE** input buffer temizleniyor
- Her komut göndermeden **ÖNCE** output buffer temizleniyor (`_send_byte` içinde)
- Her cevap okunduktan **SONRA** buffer kontrol ediliyor (beklenmeyen veri varsa temizleniyor)

**Kod:**
```python
# Her getter fonksiyonunda:
self._clear_input_buffer()  # ÖNCE temizle
time.sleep(0.02)
# Komut gönder
# Cevap bekle ve oku
# Buffer'ı kontrol et ve gerekirse temizle
```

### 2. Timeout (Zaman Aşımı) Mekanizması

**Mevcut Durum:**
- ✅ Blocking read zaten kullanılıyor (`_receive_byte_timeout`)
- ✅ Timeout değeri 0.5 saniye (500ms) - yeterli
- ✅ PIC'in cevap göndermesi için 0.1 saniye bekleme eklendi

**Kod:**
```python
time.sleep(0.1)  # PIC'in main loop'ta komutu işlemesi için bekleme
response = self._receive_byte_timeout(timeout=0.5)  # Blocking read
```

### 3. Sorgu Sıralaması (Sequential Request-Response)

**Kritik Düzeltme:**
- Komutlar **sıralı** olarak gönderiliyor (paralel değil)
- Her komut-cevap çifti **tamamlanmadan** bir sonrakine geçilmiyor
- Her komut arasında **0.05 saniye** delay

**Önceki Sorunlu Yaklaşım (YANLIŞ):**
```python
# YANLIŞ: Paralel komutlar
serial.write(0x03)  # Low iste
serial.write(0x04)  # High iste (çok hızlı!)
byte low = serial.read()   # Hangi cevap hangisi?
byte high = serial.read()  # Sıralama kayması!
```

**Yeni Doğru Yaklaşım:**
```python
# DOĞRU: Sıralı komutlar
# 1. Adım: Low Byte
_clear_input_buffer()
_send_byte(0x03)
time.sleep(0.1)  # PIC'in işlemesi için bekle
low = _receive_byte_timeout(timeout=0.5)  # Blocking read
# Buffer kontrolü

# 2. Adım: High Byte (birinci tamamlandıktan SONRA)
_clear_input_buffer()
_send_byte(0x04)
time.sleep(0.1)
high = _receive_byte_timeout(timeout=0.5)
# Buffer kontrolü
```

### 4. Buffer Doğrulama (Post-Read Verification)

**Yeni Özellik:**
- Her cevap okunduktan sonra buffer kontrol ediliyor
- Eğer beklenmeyen veri varsa (sync kayması işareti), buffer temizleniyor

**Kod:**
```python
response = self._receive_byte_timeout(timeout=0.5)
if response is not None:
    time.sleep(0.01)
    # CRITICAL: Check if there's unexpected data (sync issue indicator)
    if self._serial_connection and self._serial_connection.in_waiting > 0:
        # Extra data found - clear it to prevent future sync issues
        self._clear_input_buffer()
```

## Düzeltilen Fonksiyonlar

Aşağıdaki getter fonksiyonları düzeltildi:
- ✅ `_get_desired_curtain_low()`
- ✅ `_get_desired_curtain_high()`
- ✅ `_get_outdoor_temp_high()`
- ✅ `_get_outdoor_press_low()`
- ✅ `_get_light_intensity_high()`
- ✅ `_get_outdoor_temp_low()` (her zaman 0 döner, ama sync için önemli)
- ✅ `_get_outdoor_press_high()` (her zaman 0 döner, ama sync için önemli)
- ✅ `_get_light_intensity_low()` (her zaman 0 döner, ama sync için önemli)

## Timing Değerleri

**Optimize Edilmiş Delay'ler:**
- Buffer temizleme sonrası: **0.02 saniye** (20ms)
- Komut gönderme sonrası (PIC işleme): **0.1 saniye** (100ms)
- Komutlar arası delay: **0.05 saniye** (50ms)
- Timeout (cevap bekleme): **0.5 saniye** (500ms)
- Buffer kontrolü sonrası: **0.01 saniye** (10ms)

## Board #2 Assembly Kodu

**❌ Assembly koduna dokunmaya GEREK YOK**

**Neden?**
- Board #2 assembly kodu doğru çalışıyor
- Polling mekanizması doğru implemente edilmiş
- Echo yok (doğru)
- Komut-cevap protokolü doğru

**Tek Sorun:** Python API tarafında timing ve buffer yönetimi yetersizdi - şimdi düzeltildi.

## Test Önerileri

1. **Senkronizasyon Testi:**
   - Board #2'ye bağlan
   - `update()` fonksiyonunu çağır
   - Verilerin doğru yerlere gittiğini kontrol et
   - Değerlerin yer değiştirmediğini doğrula

2. **Stress Testi:**
   - Hızlı ardışık `update()` çağrıları
   - Farklı komut sıraları
   - Buffer'ın temiz kaldığını kontrol et

3. **Manuel Test:**
   - Her getter fonksiyonunu tek tek test et
   - Buffer durumunu kontrol et
   - Timing'i ayarla (gerekirse)

## Özet

✅ **Buffer temizleme:** Her komuttan önce ve sonra  
✅ **Timeout mekanizması:** Blocking read ile 0.5 saniye timeout  
✅ **Sıralı sorgu:** Her komut-cevap çifti sıralı olarak  
✅ **Buffer doğrulama:** Her cevaptan sonra buffer kontrolü  
✅ **Assembly kodu:** Değişiklik yok (gerek yok)

**Sonuç:** Board #2 assembly koduna dokunmadan, sadece Python API tarafında düzeltmeler yapıldı. Sorun çözülmüş olmalı.

