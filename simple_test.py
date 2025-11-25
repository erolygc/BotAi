"""
Kripto Trading Bot - Basit Test
Tüm indikatörleri test eder
"""

from src.indicators.trend.sma import SMA
from src.indicators.trend.ema import EMA
from src.indicators.momentum.rsi import RSI
from src.indicators.volatility.bollinger_bands import BollingerBands
from src.indicators.volatility.atr import ATR
from src.data_structures.candlestick import Candlestick

# Gerçekçi Bitcoin fiyatları (48 mum)
closes = [
    50000, 50500, 50200, 51000, 51800, 51500, 52200, 51900,
    52500, 52100, 52800, 53500, 53200, 54000, 54500, 54200,
    55000, 54800, 55500, 55200, 56000, 55800, 56500, 56200,
    57000, 56800, 57500, 57200, 58000, 57800, 58500, 58200,
    59000, 58800, 59500, 59200, 60000, 59800, 60500, 60200,
    61000, 60800, 61500, 61200, 62000, 61800, 62500, 62200
]

highs = [c + 500 for c in closes]
lows = [c - 500 for c in closes]
volumes = [1000 + i * 10 for i in range(len(closes))]

print("=" * 70)
print(" " * 20 + "🚀 CRYPTO TRADING BOT")
print("=" * 70)

current_price = closes[-1]
price_change = ((closes[-1] - closes[0]) / closes[0]) * 100

print(f"\n📊 Piyasa Durumu")
print(f"   Mevcut Fiyat: ${current_price:,}")
print(f"   Değişim: {price_change:+.2f}%")
print(f"   Veri: {len(closes)} mum")

# SMA
print("\n" + "-" * 70)
print("📈 TREND ANALİZİ")
print("-" * 70)

sma = SMA(period=20)
sma_values = sma.calculate(closes)
last_sma = [v for v in sma_values if v is not None][-1]
print(f"\n1️⃣  SMA(20): ${last_sma:,.2f}")
print(f"   Fiyat > SMA: {'✅ Evet' if current_price > last_sma else '❌ Hayır'}")

# EMA
ema = EMA(period=20)
ema_values = ema.calculate(closes)
last_ema = [v for v in ema_values if v is not None][-1]
print(f"\n2️⃣  EMA(20): ${last_ema:,.2f}")
distance = ((current_price - last_ema) / last_ema) * 100
print(f"   Fiyattan Uzaklık: {distance:+.2f}%")

# RSI
print("\n" + "-" * 70)
print("⚡ MOMENTUM ANALİZİ")
print("-" * 70)

rsi = RSI(period=14)
rsi_values = rsi.calculate(closes)
last_rsi = [v for v in rsi_values if v is not None][-1]
print(f"\n1️⃣  RSI(14): {last_rsi:.2f}")

if last_rsi > 70:
    print(f"   🔴 Aşırı Alım - Dikkatli olun!")
elif last_rsi < 30:
    print(f"   🟢 Aşırı Satım - Alım fırsatı!")
elif last_rsi > 50:
    print(f"   🟡 Bullish momentum")
else:
    print(f"   🟠 Bearish momentum")

# Bollinger Bands
print("\n" + "-" * 70)
print("📊 VOLATİLİTE ANALİZİ")
print("-" * 70)

bb = BollingerBands(period=20, multiplier=2.0)
upper, middle, lower = bb.calculate(closes)
last_upper = [v for v in upper if v is not None][-1]
last_middle = [v for v in middle if v is not None][-1]
last_lower = [v for v in lower if v is not None][-1]

print(f"\n1️⃣  Bollinger Bands")
print(f"   Üst:  ${last_upper:,.2f}")
print(f"   Orta: ${last_middle:,.2f}")
print(f"   Alt:  ${last_lower:,.2f}")

if current_price > last_upper:
    print(f"   📍 Üst bandin üstünde - Aşırı alım!")
elif current_price < last_lower:
    print(f"   📍 Alt bandin altında - Aşırı satım!")
else:
    position = ((current_price - last_lower) / (last_upper - last_lower)) * 100
    print(f"   📍 Bantlar içinde ({position:.0f}%)")

# ATR
atr = ATR(period=14)
atr_values = atr.calculate(highs, lows, closes)
last_atr = [v for v in atr_values if v is not None][-1]
print(f"\n2️⃣  ATR(14): ${last_atr:,.2f}")
atr_pct = (last_atr / current_price) * 100
print(f"   Volatilite: {atr_pct:.2f}%")

# Stop Loss Önerisi
stop_long = current_price - (last_atr * 2)
stop_short = current_price + (last_atr * 2)
print(f"\n   💡 Stop Loss Önerileri:")
print(f"      Long:  ${stop_long:,.2f} (-%{((current_price - stop_long) / current_price * 100):.2f})")
print(f"      Short: ${stop_short:,.2f} (+%{((stop_short - current_price) / current_price * 100):.2f})")

# Candlestick Pattern
print("\n" + "-" * 70)
print("🕯️  MUM ANALİZİ")
print("-" * 70)

candles = Candlestick(symbol="BTCUSDT", timeframe="1h")
candles.add_candle(
    timestamp=1234567890000,
    open=closes[-1] - 200,
    high=highs[-1],
    low=lows[-1],
    close=closes[-1],
    volume=volumes[-1]
)

last_candle = candles.get_last_candle()
print(f"\n   Tip: {'🟢 BULLISH' if last_candle.is_bullish else '🔴 BEARISH'}")
print(f"   Gövde: {last_candle.body_percent:.1f}% | Üst Fitil: {last_candle.upper_wick_percent:.1f}% | Alt Fitil: {last_candle.lower_wick_percent:.1f}%")

if last_candle.is_doji:
    print(f"   Pattern: ⭐ DOJI")
elif last_candle.is_hammer:
    print(f"   Pattern: 🔨 HAMMER")
elif last_candle.is_shooting_star:
    print(f"   Pattern: 🌠 SHOOTING STAR")
elif last_candle.is_marubozu:
    print(f"   Pattern: 💪 MARUBOZU")

# Genel Değerlendirme
print("\n" + "=" * 70)
print("🎯 GENEL DEĞERLENDİRME")
print("=" * 70)

signals = {
    'bullish': 0,
    'bearish': 0
}

if current_price > last_sma:
    signals['bullish'] += 1
else:
    signals['bearish'] += 1

if current_price > last_ema:
    signals['bullish'] += 1
else:
    signals['bearish'] += 1

if last_rsi < 30:
    signals['bullish'] += 1
elif last_rsi > 70:
    signals['bearish'] += 1

if current_price < last_lower:
    signals['bullish'] += 1
elif current_price > last_upper:
    signals['bearish'] += 1

print(f"\n   Bullish Sinyaller: {signals['bullish']}")
print(f"   Bearish Sinyaller: {signals['bearish']}")

if signals['bullish'] > signals['bearish']:
    print(f"\n   🟢 Genel Görünüm: BULLISH")
    print(f"   💡 Öneri: Uzun pozisyon düşünülebilir")
elif signals['bearish'] > signals['bullish']:
    print(f"\n   🔴 Genel Görünüm: BEARISH")
    print(f"   💡 Öneri: Kısa pozisyon veya bekleme")
else:
    print(f"\n   ⚪ Genel Görünüm: NÖTR")
    print(f"   💡 Öneri: Daha net sinyal bekleyin")

print("\n" + "=" * 70)
print("✅ Analiz tamamlandı!")
print("\n💡 Hiçbir hazır kütüphane kullanılmadı!")
print("   Tüm hesaplamalar sıfırdan kodlanmış formüllerle yapıldı 🎯")
print("=" * 70)
