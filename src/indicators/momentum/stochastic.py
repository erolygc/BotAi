"""
Stochastic Oscillator - Stokastik Osilatör
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
%K = 100 * (Close - Lowest Low) / (Highest High - Lowest Low)
%D = SMA(%K, period_d)

Fast Stochastic: %K ve %D
Slow Stochastic: SMA(%K) ve %D
"""

from typing import List, Optional, Tuple, Dict


class Stochastic:
    """
    Stochastic Oscillator (Stokastik Osilatör)

    Momentum osilatörü. 0-100 arası değer alır.
    - %K > 80: Aşırı alım
    - %K < 20: Aşırı satım
    - %K > %D: Bullish
    - %K < %D: Bearish

    Attributes:
        period_k: %K periyodu (varsayılan: 14)
        period_d: %D periyodu (varsayılan: 3)
        smooth_k: %K smoothing periyodu (varsayılan: 3, slow stochastic için)
    """

    def __init__(
        self,
        period_k: int = 14,
        period_d: int = 3,
        smooth_k: int = 3
    ):
        """
        Stochastic yapıcı metod

        Args:
            period_k: %K periyodu (varsayılan: 14)
            period_d: %D periyodu (varsayılan: 3)
            smooth_k: %K smoothing (varsayılan: 3)

        Raises:
            ValueError: Eğer parametreler geçersizse
        """
        if period_k < 1 or period_d < 1 or smooth_k < 1:
            raise ValueError("Tüm periyotlar en az 1 olmalı")

        self.period_k = period_k
        self.period_d = period_d
        self.smooth_k = smooth_k

    def calculate_fast(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """
        Fast Stochastic hesaplar (%K ve %D)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            (%K, %D) tuple'ı
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return [], []

        # %K hesapla
        k_values = []

        for i in range(len(highs)):
            if i < self.period_k - 1:
                k_values.append(None)
                continue

            # Son period_k mumda highest high ve lowest low
            period_highs = highs[i - self.period_k + 1:i + 1]
            period_lows = lows[i - self.period_k + 1:i + 1]

            highest_high = max(period_highs)
            lowest_low = min(period_lows)

            if highest_high == lowest_low:
                k_values.append(50.0)  # Aralık yoksa 50
            else:
                k = 100.0 * (closes[i] - lowest_low) / (highest_high - lowest_low)
                k_values.append(k)

        # %D = SMA(%K, period_d)
        d_values = self._calculate_sma(k_values, self.period_d)

        return k_values, d_values

    def calculate_slow(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """
        Slow Stochastic hesaplar (smoothed %K ve %D)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            (slow_%K, slow_%D) tuple'ı
        """
        # Fast %K hesapla
        fast_k, _ = self.calculate_fast(highs, lows, closes)

        # Slow %K = SMA(Fast %K, smooth_k)
        slow_k = self._calculate_sma(fast_k, self.smooth_k)

        # Slow %D = SMA(Slow %K, period_d)
        slow_d = self._calculate_sma(slow_k, self.period_d)

        return slow_k, slow_d

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        use_slow: bool = True
    ) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """
        Stochastic hesaplar (varsayılan: slow)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            use_slow: True ise slow, False ise fast

        Returns:
            (%K, %D) tuple'ı
        """
        if use_slow:
            return self.calculate_slow(highs, lows, closes)
        else:
            return self.calculate_fast(highs, lows, closes)

    def calculate_values(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        use_slow: bool = True
    ) -> Dict[str, List[Optional[float]]]:
        """
        Stochastic değerlerini dictionary olarak döndürür

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            use_slow: Slow kullanılsın mı?

        Returns:
            {'k': [...], 'd': [...]}
        """
        k, d = self.calculate(highs, lows, closes, use_slow)
        return {'k': k, 'd': d}

    def _calculate_sma(
        self,
        data: List[Optional[float]],
        period: int
    ) -> List[Optional[float]]:
        """
        SMA hesaplar (None değerleri atlar)

        Args:
            data: Veri listesi
            period: Periyot

        Returns:
            SMA değerleri
        """
        sma_values = []

        for i in range(len(data)):
            if i < period - 1:
                sma_values.append(None)
                continue

            # Son period değeri al (None olmayanlar)
            window = data[i - period + 1:i + 1]

            # Eğer None varsa, SMA None
            if None in window:
                sma_values.append(None)
                continue

            sma = sum(window) / period
            sma_values.append(sma)

        return sma_values

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        overbought: float = 80,
        oversold: float = 20
    ) -> str:
        """
        Stochastic'e göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            overbought: Aşırı alım eşiği
            oversold: Aşırı satım eşiği

        Returns:
            Sinyal
        """
        k, d = self.calculate(highs, lows, closes)

        if not k or not d or k[-1] is None or d[-1] is None:
            return 'neutral'

        k_value = k[-1]
        d_value = d[-1]

        if k_value > overbought:
            return 'overbought'
        elif k_value < oversold:
            return 'oversold'
        elif k_value > d_value:
            return 'buy'  # %K > %D
        elif k_value < d_value:
            return 'sell'  # %K < %D
        else:
            return 'neutral'

    def detect_crossover(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[str]:
        """
        %K ve %D crossover'larını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Sinyal listesi
        """
        k, d = self.calculate(highs, lows, closes)

        signals = []

        for i in range(len(highs)):
            if k[i] is None or d[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if k[i - 1] is None or d[i - 1] is None:
                signals.append('neutral')
                continue

            # Bullish Crossover: %K yukarı keser %D'yi
            if k[i - 1] <= d[i - 1] and k[i] > d[i]:
                signals.append('bullish_cross')
            # Bearish Crossover: %K aşağı keser %D'yi
            elif k[i - 1] >= d[i - 1] and k[i] < d[i]:
                signals.append('bearish_cross')
            else:
                signals.append('neutral')

        return signals

    def __repr__(self) -> str:
        """String representation"""
        return f"Stochastic(k={self.period_k}, d={self.period_d}, smooth={self.smooth_k})"
