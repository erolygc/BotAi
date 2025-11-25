"""
CCI (Commodity Channel Index) - Emtia Kanal Endeksi
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
1. Typical Price = (High + Low + Close) / 3
2. SMA of Typical Price
3. Mean Deviation = Average of |Typical Price - SMA|
4. CCI = (Typical Price - SMA) / (0.015 * Mean Deviation)

Constant 0.015: Lambert tarafından belirlenen sabit
"""

from typing import List, Optional


class CCI:
    """
    Commodity Channel Index (Emtia Kanal Endeksi)

    Momentum osilatörü. Genellikle -100 ile +100 arası değerler alır,
    ancak limiti yoktur.

    - CCI > 100: Aşırı alım
    - CCI < -100: Aşırı satım
    - CCI > 0: Bullish
    - CCI < 0: Bearish

    Attributes:
        period: Periyot sayısı (varsayılan: 20)
        constant: Lambert sabiti (varsayılan: 0.015)
    """

    def __init__(self, period: int = 20, constant: float = 0.015):
        """
        CCI yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 20)
            constant: Lambert sabiti (varsayılan: 0.015)

        Raises:
            ValueError: Eğer parametreler geçersizse
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        if constant <= 0:
            raise ValueError("Constant pozitif olmalı")

        self.period = period
        self.constant = constant

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        CCI değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            CCI değerleri
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return []

        # 1. Typical Price hesapla
        typical_prices = []
        for i in range(len(highs)):
            tp = (highs[i] + lows[i] + closes[i]) / 3.0
            typical_prices.append(tp)

        cci_values = []

        for i in range(len(typical_prices)):
            if i < self.period - 1:
                cci_values.append(None)
                continue

            # 2. SMA of Typical Price
            window = typical_prices[i - self.period + 1:i + 1]
            sma_tp = sum(window) / self.period

            # 3. Mean Deviation
            deviations = [abs(tp - sma_tp) for tp in window]
            mean_deviation = sum(deviations) / self.period

            if mean_deviation == 0:
                cci_values.append(0.0)
                continue

            # 4. CCI
            cci = (typical_prices[i] - sma_tp) / (self.constant * mean_deviation)
            cci_values.append(cci)

        return cci_values

    def calculate_single(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Optional[float]:
        """
        Tek bir CCI değeri hesaplar (son değer)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            CCI değeri veya None
        """
        cci_values = self.calculate(highs, lows, closes)
        return cci_values[-1] if cci_values else None

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        overbought: float = 100,
        oversold: float = -100
    ) -> str:
        """
        CCI'a göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            overbought: Aşırı alım eşiği
            oversold: Aşırı satım eşiği

        Returns:
            Sinyal
        """
        cci_value = self.calculate_single(highs, lows, closes)

        if cci_value is None:
            return 'neutral'

        if cci_value > overbought:
            return 'overbought'
        elif cci_value < oversold:
            return 'oversold'
        elif cci_value > 0:
            return 'buy'
        elif cci_value < 0:
            return 'sell'
        else:
            return 'neutral'

    def detect_zero_cross(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[str]:
        """
        CCI'ın sıfır çizgisini kesme noktalarını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Sinyal listesi
        """
        cci_values = self.calculate(highs, lows, closes)

        signals = []

        for i in range(len(highs)):
            if cci_values[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if cci_values[i - 1] is None:
                signals.append('neutral')
                continue

            # Yukarı kesme
            if cci_values[i - 1] < 0 and cci_values[i] >= 0:
                signals.append('zero_cross_up')
            # Aşağı kesme
            elif cci_values[i - 1] > 0 and cci_values[i] <= 0:
                signals.append('zero_cross_down')
            else:
                signals.append('neutral')

        return signals

    def __repr__(self) -> str:
        """String representation"""
        return f"CCI(period={self.period}, constant={self.constant})"
