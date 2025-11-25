# Crypto Trading Bot - Professional Implementation

## 🎯 Proje Özellikleri

Profesyonel kripto trading botu - **Hiçbir hazır kütüphane kullanmadan** tüm indikatörler matematiksel formüllerden sıfırdan kodlanmıştır.

### ✨ Temel Özellikler

- ✅ **Sıfırdan Kodlanmış İndikatörler** - Tüm teknik indikatörler matematiksel formüllerinden kodlandı
- ✅ **Kapsamlı Veri Yapıları** - Coin, Candlestick, OrderBook, TradeBook, Volume, Whale Data
- ✅ **Finansal Standartlara Uygun** - Endüstri kabul görmüş hesaplama yöntemleri
- ✅ **Modüler Mimari** - Kolay genişletilebilir ve bakım yapılabilir kod
- ✅ **Performans Odaklı** - Optimize edilmiş algoritmalar

## 📁 Proje Yapısı

```
BotAi/
├── src/
│   ├── data_structures/      # Veri yapıları
│   │   ├── coin_symbol.py    # Coin bilgileri ve metadata
│   │   ├── candlestick.py    # OHLCV mum verileri
│   │   ├── order_book.py     # Emir defteri (Bid/Ask)
│   │   ├── trade_book.py     # İşlem geçmişi
│   │   ├── volume.py         # Hacim analizi
│   │   └── whale_data.py     # Balina hareketleri
│   │
│   ├── indicators/           # Teknik İndikatörler (Sıfırdan)
│   │   ├── trend/           # Trend İndikatörleri
│   │   │   ├── sma.py       # Simple Moving Average
│   │   │   ├── ema.py       # Exponential Moving Average
│   │   │   ├── macd.py      # MACD (Moving Average Convergence Divergence)
│   │   │   ├── adx.py       # Average Directional Index
│   │   │   └── parabolic_sar.py  # Parabolic SAR
│   │   │
│   │   ├── momentum/        # Momentum Osilatörleri
│   │   │   ├── rsi.py       # Relative Strength Index
│   │   │   ├── stochastic.py # Stochastic Oscillator
│   │   │   ├── cci.py       # Commodity Channel Index
│   │   │   ├── williams_r.py # Williams %R
│   │   │   └── mfi.py       # Money Flow Index
│   │   │
│   │   ├── volatility/      # Volatilite İndikatörleri
│   │   │   ├── bollinger_bands.py  # Bollinger Bands
│   │   │   ├── atr.py       # Average True Range
│   │   │   └── keltner_channels.py # Keltner Channels
│   │   │
│   │   └── volume/          # Hacim İndikatörleri
│   │       ├── obv.py       # On-Balance Volume
│   │       ├── vwap.py      # Volume Weighted Average Price
│   │       ├── volume_profile.py  # Volume Profile
│   │       └── cvd.py       # Cumulative Volume Delta
│   │
│   ├── math_utils/          # Matematiksel Yardımcılar
│   │   ├── statistics.py    # İstatistiksel hesaplamalar
│   │   └── arrays.py        # Dizi işlemleri
│   │
│   └── market_data/         # Piyasa Verisi
│       ├── data_collector.py # Veri toplama
│       └── whale_tracker.py  # Balina takibi
│
├── tests/                   # Birim testler
├── examples/                # Kullanım örnekleri
└── README.md
```

## 🔧 Teknik İndikatörler

### Trend İndikatörleri
- **SMA (Simple Moving Average)** - Basit hareketli ortalama
- **EMA (Exponential Moving Average)** - Üstel hareketli ortalama
- **MACD** - Trend gücü ve yön değişimi
- **ADX** - Trend gücü ölçümü
- **Parabolic SAR** - Stop ve reverse noktaları

### Momentum Osilatörleri
- **RSI** - Aşırı alım/satım bölgeleri (0-100)
- **Stochastic** - Momentum ve fiyat momentumu
- **CCI** - Fiyat sapmaları
- **Williams %R** - Aşırı alım/satım
- **MFI** - Para akışı yoğunluğu

### Volatilite İndikatörleri
- **Bollinger Bands** - Volatilite bantları
- **ATR** - Gerçek volatilite ölçümü
- **Keltner Channels** - Trend ve volatilite

### Hacim İndikatörleri
- **OBV** - Kümülatif hacim takibi
- **VWAP** - Hacim ağırlıklı ortalama fiyat
- **Volume Profile** - Fiyat seviyelerinde hacim dağılımı
- **CVD** - Kümülatif hacim deltası

## 🚀 Kullanım

```python
from src.data_structures.candlestick import Candlestick
from src.indicators.trend.ema import EMA
from src.indicators.momentum.rsi import RSI

# Mum verilerini oluştur
candles = Candlestick(symbol="BTCUSDT", timeframe="1h")
candles.add_candle(open=50000, high=51000, low=49500, close=50500, volume=1000)

# İndikatörleri hesapla
ema_20 = EMA(period=20)
rsi_14 = RSI(period=14)

ema_values = ema_20.calculate(candles.get_close_prices())
rsi_values = rsi_14.calculate(candles.get_close_prices())
```

## 📊 Veri Yapıları

### CoinSymbol
- Sembol bilgisi (BTCUSDT, ETHUSDT, vb.)
- Tick size, lot size, min/max değerler
- İşlem komisyonları

### Candlestick (Mum Verileri)
- OHLCV: Open, High, Low, Close, Volume
- Zaman damgası
- Türev hesaplamalar (wick, body, vb.)

### OrderBook
- Bid/Ask seviyeleri
- Derinlik analizi
- Spread hesaplamaları

### TradeBook
- Gerçekleşen işlemler
- Alıcı/satıcı baskısı
- CVD hesaplamaları

## 🎓 Matematiksel Doğruluk

Tüm indikatörler finansal literatürdeki orijinal formüllerden kodlanmıştır:
- Wilder's Smoothing (RSI, ATR)
- Exponential Weighting (EMA, MACD)
- Standard Deviation (Bollinger Bands)
- True Range hesaplamaları

## 📈 Geliştirilecek Özellikler

- [ ] WebSocket real-time veri akışı
- [ ] Backtest motoru
- [ ] Risk yönetim modülü
- [ ] Portfolio optimizasyonu
- [ ] ML/AI entegrasyonu
- [ ] Multi-exchange desteği

## ⚠️ Önemli Notlar

- Bu proje **hiçbir hazır kütüphane kullanmadan** geliştirilmiştir
- Tüm hesaplamalar matematiksel formüllerden kodlanmıştır
- Finansal piyasalarda kullanmadan önce kapsamlı test edilmelidir
- Risk yönetimi her zaman en önemli faktördür

## 📝 Lisans

MIT License

---

**Not**: Bu bot eğitim ve araştırma amaçlıdır. Gerçek parayla kullanmadan önce kapsamlı testler yapılmalıdır.
