"""
ATR (Average True Range) - Ortalama Gerçek Aralık
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
1. True Range = max(high - low, |high - prev_close|, |low - prev_close|)
2. ATR = Wilder's Smoothing of True Range

Volatilite ölçümü için kullanılır. Yüksek ATR = Yüksek volatilite
"""

from typing import List, Optional


class ATR:
    """
    Average True Range (Ortalama Gerçek Aralık)

    Volatilite ölçüm indikatörü.
    - Yüksek ATR: Yüksek volatilite
    - Düşük ATR: Düşük volatilite
    - Stop loss ve position sizing için kullanılır

    Attributes:
        period: Periyot sayısı (varsayılan: 14, Wilder standart)
    """

    def __init__(self, period: int = 14):
        """
        ATR yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 14)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period

    def calculate_true_range(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        True Range değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            True Range değerleri
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return []

        tr_values = [highs[0] - lows[0]]  # İlk mum için sadece high-low

        for i in range(1, len(highs)):
            tr = max(
                highs[i] - lows[i],
                abs(highs[i] - closes[i - 1]),
                abs(lows[i] - closes[i - 1])
            )
            tr_values.append(tr)

        return tr_values

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        ATR değerlerini hesaplar (Wilder's Smoothing)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            ATR değerleri
        """
        tr_values = self.calculate_true_range(highs, lows, closes)

        if not tr_values or len(tr_values) < self.period:
            return [None] * len(tr_values) if tr_values else []

        atr_values = [None] * (self.period - 1)

        # İlk ATR = SMA(TR, period)
        first_atr = sum(tr_values[:self.period]) / self.period
        atr_values.append(first_atr)

        # Sonraki ATR'ler = Wilder's Smoothing
        # ATR = (Previous ATR * (period - 1) + Current TR) / period
        current_atr = first_atr
        for i in range(self.period, len(tr_values)):
            current_atr = ((current_atr * (self.period - 1)) + tr_values[i]) / self.period
            atr_values.append(current_atr)

        return atr_values

    def calculate_single(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Optional[float]:
        """
        Tek bir ATR değeri hesaplar (son değer)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            ATR değeri veya None
        """
        atr_values = self.calculate(highs, lows, closes)
        return atr_values[-1] if atr_values else None

    def calculate_atr_percent(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        ATR'yi fiyata göre yüzde olarak hesaplar
        ATR% = (ATR / Close) * 100

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            ATR% değerleri
        """
        atr_values = self.calculate(highs, lows, closes)

        atr_percent = []

        for i, atr in enumerate(atr_values):
            if atr is None or closes[i] == 0:
                atr_percent.append(None)
            else:
                atr_pct = (atr / closes[i]) * 100.0
                atr_percent.append(atr_pct)

        return atr_percent

    def calculate_atr_bands(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        multiplier: float = 2.0
    ) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """
        ATR bantları hesaplar (stop loss seviyesi için)

        Upper Band = Close + (ATR * multiplier)
        Lower Band = Close - (ATR * multiplier)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            multiplier: ATR çarpanı (varsayılan: 2.0)

        Returns:
            (upper_band, lower_band) tuple'ı
        """
        atr_values = self.calculate(highs, lows, closes)

        upper_band = []
        lower_band = []

        for i in range(len(closes)):
            if atr_values[i] is None:
                upper_band.append(None)
                lower_band.append(None)
            else:
                offset = atr_values[i] * multiplier
                upper_band.append(closes[i] + offset)
                lower_band.append(closes[i] - offset)

        return upper_band, lower_band

    def calculate_stop_loss(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        position_side: str,
        multiplier: float = 2.0
    ) -> Optional[float]:
        """
        ATR bazlı stop loss seviyesi önerir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            position_side: 'long' veya 'short'
            multiplier: ATR çarpanı

        Returns:
            Stop loss fiyatı veya None
        """
        atr_value = self.calculate_single(highs, lows, closes)

        if atr_value is None or not closes:
            return None

        current_price = closes[-1]

        if position_side.lower() == 'long':
            # Long pozisyon için alt stop
            return current_price - (atr_value * multiplier)
        elif position_side.lower() == 'short':
            # Short pozisyon için üst stop
            return current_price + (atr_value * multiplier)
        else:
            return None

    def get_volatility_state(self, atr_value: Optional[float], avg_atr: float) -> str:
        """
        ATR değerine göre volatilite durumunu değerlendirir

        Args:
            atr_value: Mevcut ATR
            avg_atr: Ortalama ATR (referans)

        Returns:
            Volatilite durumu
        """
        if atr_value is None:
            return 'unknown'

        ratio = atr_value / avg_atr if avg_atr != 0 else 1.0

        if ratio > 1.5:
            return 'very_high'
        elif ratio > 1.2:
            return 'high'
        elif ratio > 0.8:
            return 'normal'
        elif ratio > 0.5:
            return 'low'
        else:
            return 'very_low'

    def calculate_position_size(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        risk_amount: float,
        stop_loss_multiplier: float = 2.0
    ) -> Optional[float]:
        """
        ATR bazlı pozisyon büyüklüğü hesaplar

        Position Size = Risk Amount / (ATR * multiplier)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            risk_amount: Risk edilecek miktar (USD)
            stop_loss_multiplier: Stop loss için ATR çarpanı

        Returns:
            Pozisyon büyüklüğü veya None
        """
        atr_value = self.calculate_single(highs, lows, closes)

        if atr_value is None or atr_value == 0:
            return None

        risk_per_unit = atr_value * stop_loss_multiplier
        position_size = risk_amount / risk_per_unit

        return position_size

    def __repr__(self) -> str:
        """String representation"""
        return f"ATR(period={self.period})"


# Import for type hint
from typing import Tuple
