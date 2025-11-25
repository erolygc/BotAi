"""
Hızlı Test - Temel İndikatörler
"""

from src.indicators.trend.ema import EMA
from src.indicators.momentum.rsi import RSI

print("🚀 Kripto Trading Bot - Hızlı Test\n")

# Basit fiyat verisi
prices = [50000, 51000, 52000, 53000, 54000, 55000, 56000, 57000, 58000, 59000, 60000]

print(f"📊 Fiyatlar: ${prices[0]:,} → ${prices[-1]:,}")

# EMA Test
ema = EMA(period=5)
ema_values = ema.calculate(prices)
print(f"\nEMA(5): {ema_values}")
print(f"Son EMA: ${[v for v in ema_values if v is not None][-1]:,.2f}")

# RSI Test
rsi = RSI(period=10)
rsi_values = rsi.calculate(prices)
print(f"\nRSI(10): {rsi_values}")
print(f"Son RSI: {[v for v in rsi_values if v is not None][-1]:.2f}")

print("\n✅ Test başarılı! Hiçbir kütüphane kullanılmadı!")
