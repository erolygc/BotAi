"""
Williams %R - Williams Yüzde R
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
%R = -100 * (Highest High - Close) / (Highest High - Lowest Low)

Stochastic'in tersi gibidir, -100 ile 0 arası değer alır.
"""

from typing import List, Optional


class WilliamsR:
    """
    Williams %R (Williams Percent R)

    Momentum osilatörü. -100 ile 0 arası değer alır.
    - %R > -20: Aşırı alım (overbought)
    - %R < -80: Aşırı satım (oversold)
    - %R > -50: Bullish
    - %R < -50: Bearish

    Attributes:
        period: Periyot sayısı (varsayılan: 14)
    """

    def __init__(self, period: int = 14):
        """
        Williams %R yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 14)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        Williams %R değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Williams %R değerleri (-100 ile 0 arası)
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return []

        wr_values = []

        for i in range(len(highs)):
            if i < self.period - 1:
                wr_values.append(None)
                continue

            # Son period mumda highest high ve lowest low
            period_highs = highs[i - self.period + 1:i + 1]
            period_lows = lows[i - self.period + 1:i + 1]

            highest_high = max(period_highs)
            lowest_low = min(period_lows)

            if highest_high == lowest_low:
                wr_values.append(-50.0)  # Aralık yoksa orta değer
            else:
                wr = -100.0 * (highest_high - closes[i]) / (highest_high - lowest_low)
                wr_values.append(wr)

        return wr_values

    def calculate_single(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Optional[float]:
        """
        Tek bir Williams %R değeri hesaplar (son değer)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Williams %R değeri veya None
        """
        wr_values = self.calculate(highs, lows, closes)
        return wr_values[-1] if wr_values else None

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        overbought: float = -20,
        oversold: float = -80
    ) -> str:
        """
        Williams %R'a göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            overbought: Aşırı alım eşiği (varsayılan: -20)
            oversold: Aşırı satım eşiği (varsayılan: -80)

        Returns:
            Sinyal
        """
        wr_value = self.calculate_single(highs, lows, closes)

        if wr_value is None:
            return 'neutral'

        if wr_value > overbought:
            return 'overbought'
        elif wr_value < oversold:
            return 'oversold'
        elif wr_value > -50:
            return 'buy'
        elif wr_value < -50:
            return 'sell'
        else:
            return 'neutral'

    def detect_extremes_crossover(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        overbought: float = -20,
        oversold: float = -80
    ) -> List[str]:
        """
        Williams %R'ın aşırı bölgelere giriş/çıkışlarını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            overbought: Aşırı alım eşiği
            oversold: Aşırı satım eşiği

        Returns:
            Sinyal listesi
        """
        wr_values = self.calculate(highs, lows, closes)

        signals = []

        for i in range(len(highs)):
            if wr_values[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if wr_values[i - 1] is None:
                signals.append('neutral')
                continue

            # Oversold bölgesinden yukarı çıkış
            if wr_values[i - 1] < oversold and wr_values[i] >= oversold:
                signals.append('exit_oversold')
            # Overbought bölgesinden aşağı çıkış
            elif wr_values[i - 1] > overbought and wr_values[i] <= overbought:
                signals.append('exit_overbought')
            else:
                signals.append('neutral')

        return signals

    def convert_to_stochastic_scale(self, wr_value: Optional[float]) -> Optional[float]:
        """
        Williams %R'ı Stochastic ölçeğine (0-100) çevirir

        Args:
            wr_value: Williams %R değeri

        Returns:
            Stochastic ölçeğinde değer (0-100)
        """
        if wr_value is None:
            return None

        return wr_value + 100.0

    def __repr__(self) -> str:
        """String representation"""
        return f"WilliamsR(period={self.period})"
