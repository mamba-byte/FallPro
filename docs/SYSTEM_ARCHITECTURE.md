# System Architecture & Communication Model

## Genel Mimari

Bu projede **Board #1** ve **Board #2** birbirleriyle **doğrudan iletişim kurmazlar**. Her iki board da **PC (Python uygulaması)** üzerinden koordine edilir. Bu, **"Star Topology" (Yıldız Topolojisi)** olarak bilinen bir ağ mimarisidir.

```
                    ┌─────────────────────┐
                    │                     │
                    │   Python PC App     │
                    │  (Central Control)  │
                    │                     │
                    └──────────┬──────────┘
                               │
                ┌──────────────┴──────────────┐
                │                             │
        ┌───────▼────────┐          ┌────────▼────────┐
        │                │          │                 │
        │   Board #1     │          │   Board #2      │
        │  (AC System)   │          │ (Curtain Ctrl)  │
        │                │          │                 │
        │  UART: COM3    │          │  UART: COM5     │
        │  (via VSPE)    │          │  (via VSPE)     │
        └────────────────┘          └─────────────────┘
```

## İletişim Yapısı

### 1. Board #1 → PC İletişimi

**Board #1 (Air Conditioner System):**
- **Giriş:** Keypad ile kullanıcıdan istenen sıcaklık değeri alır
- **Çıkış:** PC'ye ambient temperature, desired temperature, fan speed gönderir
- **UART:** PC ile 9600 baud'da UART üzerinden haberleşir
- **Port:** VSPE ile COM3↔COM4 çifti üzerinden bağlanır

**Veri Akışı:**
```
Board #1 Keypad → Board #1 İşleme → UART → PC Python App
                                                ↓
PC Python App → UART → Board #1 → Fan/Heater Kontrolü
```

### 2. Board #2 → PC İletişimi

**Board #2 (Curtain Control System):**
- **Giriş:** Sensor'lar (LDR, BMP180, Potentiometer) ile veri toplar
- **Çıkış:** PC'ye outdoor temperature, outdoor pressure, light intensity, curtain status gönderir
- **UART:** PC ile 9600 baud'da UART üzerinden haberleşir
- **Port:** VSPE ile COM5↔COM6 çifti üzerinden bağlanır

**Veri Akışı:**
```
Board #2 Sensor'lar → Board #2 İşleme → UART → PC Python App
                                                    ↓
PC Python App → UART → Board #2 → Motor Kontrolü (Curtain)
```

### 3. Board'lar Arası İletişim

**❌ Board #1 ve Board #2 birbirleriyle doğrudan iletişim KURMAZLAR**

**Neden?**
1. Her board sadece kendi UART portunu dinler
2. Board'lar arasında fiziksel bağlantı yoktur
3. Her board bağımsız olarak çalışır
4. PC merkezi kontrol sağlar

**Ancak PC üzerinden koordinasyon mümkündür:**
```
PC Python App
    ├── Board #1'den ambient temperature alır
    ├── Board #2'den outdoor temperature alır
    ├── Kullanıcıya gösterir
    └── Gerekirse mantıksal kararlar verebilir
```

## Detaylı İletişim Protokolü

### Board #1 (Air Conditioner) - UART Komutları

**GET Komutları (PC → Board #1):**
- `0x01`: Get Desired Temp Low (Fractional)
- `0x02`: Get Desired Temp High (Integral)
- `0x03`: Get Ambient Temp Low (Fractional)
- `0x04`: Get Ambient Temp High (Integral)
- `0x05`: Get Fan Speed

**SET Komutları (PC → Board #1):**
- `0x80-0xBF`: Set Desired Temp Low (Fractional) - `10xxxxxx` formatında
- `0xC0-0xFF`: Set Desired Temp High (Integral) - `11xxxxxx` formatında

**Board #1 → PC:**
- Komutlara karşılık tek byte veri gönderir

### Board #2 (Curtain Control) - UART Komutları

**GET Komutları (PC → Board #2):**
- `0x01`: Get Curtain Status Low (Fractional)
- `0x02`: Get Curtain Status High (Integral)
- `0x03`: Get Outdoor Temp Low (always 0)
- `0x04`: Get Outdoor Temp High (DISP_TEMP)
- `0x05`: Get Outdoor Press Low (always 0)
- `0x06`: Get Outdoor Press High (DISP_PRESS_L)
- `0x07`: Get Light Intensity Low (always 0)
- `0x08`: Get Light Intensity High (LDR_VALUE)

**SET Komutları (PC → Board #2):**
- `0x80-0xBF`: Set Curtain Status Low (Fractional) - `10xxxxxx` formatında
- `0xC0-0xFF`: Set Curtain Status High (Integral) - `11xxxxxx` formatında

**Board #2 → PC:**
- Komutlara karşılık tek byte veri gönderir

## Özellikler ve Sınırlamalar

### Her Board'un Bağımsız Fonksiyonları

**Board #1:**
- ✅ Kendi keypad input'unu işler
- ✅ Kendi sensor'larını okur (LM35)
- ✅ Kendi actuator'larını kontrol eder (Heater, Fan)
- ✅ Bağımsız olarak çalışır
- ❌ Board #2'den veri alamaz
- ❌ Board #2'ye komut gönderemez

**Board #2:**
- ✅ Kendi sensor'larını okur (LDR, BMP180, Potentiometer)
- ✅ Kendi actuator'larını kontrol eder (Step Motor)
- ✅ Bağımsız olarak çalışır
- ❌ Board #1'den veri alamaz
- ❌ Board #1'e komut gönderemez

### PC'nin Rolü (Merkezi Kontrol)

**Python PC Uygulaması:**
- ✅ Her iki board'a bağlanır
- ✅ Board #1'den veri alır ve gönderir
- ✅ Board #2'den veri alır ve gönderir
- ✅ Kullanıcıya birleşik bir arayüz sunar
- ✅ Mantıksal koordinasyon sağlayabilir (gelecekte genişletilebilir)

**Mantıksal Koordinasyon Örneği (Potansiyel):**
```python
# PC üzerinde yapılabilecek mantıksal işlemler:
if outdoor_temp < 20:  # Board #2'den
    if ambient_temp < 18:  # Board #1'den
        # Kurdele kapat, ısıtıcıyı aç
        cc.set_curtain_status(100)  # Board #2'ye
        # (Board #1 kendi mantığıyla ısıtıcıyı açabilir)
```

## VSPE (Virtual Serial Port) Kullanımı

**Neden VSPE?**
- PICSimLab bir COM port'a özel erişim ister
- Python uygulaması aynı porta erişemez
- VSPE sanal port çiftleri oluşturur

**Port Yapısı:**
```
Board #1:  COM3 (Python) ↔ COM4 (PICSimLab)
Board #2:  COM5 (Python) ↔ COM6 (PICSimLab)
```

**Veri Akışı:**
```
Python App (COM3) → VSPE Bridge → PICSimLab (COM4) → Board #1
PICSimLab (COM4) → VSPE Bridge → Python App (COM3) → Board #1

Python App (COM5) → VSPE Bridge → PICSimLab (COM6) → Board #2
PICSimLab (COM6) → VSPE Bridge → Python App (COM5) → Board #2
```

## Özet

| Özellik | Board #1 | Board #2 | PC |
|---------|----------|----------|-----|
| **Giriş** | Keypad | Sensors (LDR, BMP180, Pot) | GUI, Keyboard |
| **Çıkış** | Heater, Fan, 7-seg Display | Motor, LCD | GUI Display |
| **İletişim** | UART (COM3/4) | UART (COM5/6) | UART (her iki board) |
| **Bağımsız Çalışma** | ✅ Evet | ✅ Evet | ✅ Evet |
| **Board-Board İletişim** | ❌ Yok | ❌ Yok | ✅ Koordinasyon |

**Sonuç:** Board #1 ve Board #2 birbirleriyle doğrudan iletişim kurmazlar. Her ikisi de PC üzerinden merkezi olarak kontrol edilir. Bu mimari, sistemin modülerliğini artırır ve her board'un bağımsız olarak çalışmasına olanak tanır.

