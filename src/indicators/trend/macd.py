"""
MACD (Moving Average Convergence Divergence)
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- MACD Line = EMA(12) - EMA(26)
- Signal Line = EMA(9) of MACD Line
- Histogram = MACD Line - Signal Line
"""

from typing import List, Optional, Tuple, Dict
from .ema import EMA


class MACD:
    """
    Moving Average Convergence Divergence

    Trend momentum indikatörü. İki EMA arasındaki farkı ölçer.
    - MACD Line: Hızlı ve yavaş EMA farkı
    - Signal Line: MACD'nin EMA'sı
    - Histogram: MACD ve Signal farkı

    Attributes:
        fast_period: Hızlı EMA periyodu (varsayılan: 12)
        slow_period: Yavaş EMA periyodu (varsayılan: 26)
        signal_period: Signal EMA periyodu (varsayılan: 9)
    """

    def __init__(
        self,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ):
        """
        MACD yapıcı metod

        Args:
            fast_period: Hızlı EMA periyodu (varsayılan: 12)
            slow_period: Yavaş EMA periyodu (varsayılan: 26)
            signal_period: Signal line periyodu (varsayılan: 9)

        Raises:
            ValueError: Eğer parametreler geçersizse
        """
        if fast_period < 1 or slow_period < 1 or signal_period < 1:
            raise ValueError("Tüm periyotlar en az 1 olmalı")

        if fast_period >= slow_period:
            raise ValueError("Fast period, slow period'tan küçük olmalı")

        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period

        self.fast_ema = EMA(fast_period)
        self.slow_ema = EMA(slow_period)

    def calculate(
        self,
        data: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]], List[Optional[float]]]:
        """
        MACD, Signal ve Histogram değerlerini hesaplar

        Args:
            data: Fiyat listesi

        Returns:
            (macd_line, signal_line, histogram) tuple'ı
        """
        if not data:
            return [], [], []

        # EMA'ları hesapla
        fast_ema_values = self.fast_ema.calculate(data)
        slow_ema_values = self.slow_ema.calculate(data)

        # MACD Line = Fast EMA - Slow EMA
        macd_line = []
        for fast, slow in zip(fast_ema_values, slow_ema_values):
            if fast is None or slow is None:
                macd_line.append(None)
            else:
                macd_line.append(fast - slow)

        # Signal Line = EMA(macd_line, signal_period)
        # None değerleri filtrele
        signal_ema = EMA(self.signal_period)

        # MACD line'daki None olmayan değerleri bul
        first_valid_idx = None
        for i, val in enumerate(macd_line):
            if val is not None:
                first_valid_idx = i
                break

        if first_valid_idx is None:
            return macd_line, [None] * len(data), [None] * len(data)

        # None'ları atla ve signal hesapla
        valid_macd = [v for v in macd_line if v is not None]
        signal_values = signal_ema.calculate(valid_macd)

        # Signal line'ı tam listeye yerleştir
        signal_line = [None] * first_valid_idx
        signal_line.extend(signal_values)

        # Histogram = MACD - Signal
        histogram = []
        for macd, signal in zip(macd_line, signal_line):
            if macd is None or signal is None:
                histogram.append(None)
            else:
                histogram.append(macd - signal)

        return macd_line, signal_line, histogram

    def calculate_values(self, data: List[float]) -> Dict[str, List[Optional[float]]]:
        """
        MACD değerlerini dictionary olarak döndürür

        Args:
            data: Fiyat listesi

        Returns:
            {'macd': [...], 'signal': [...], 'histogram': [...]}
        """
        macd, signal, histogram = self.calculate(data)
        return {
            'macd': macd,
            'signal': signal,
            'histogram': histogram
        }

    def get_signal(self, data: List[float]) -> str:
        """
        MACD'ye göre sinyal üretir

        Args:
            data: Fiyat listesi

        Returns:
            'buy', 'sell' veya 'neutral'
        """
        macd_line, signal_line, _ = self.calculate(data)

        if not macd_line or not signal_line:
            return 'neutral'

        last_macd = macd_line[-1]
        last_signal = signal_line[-1]

        if last_macd is None or last_signal is None:
            return 'neutral'

        # MACD > Signal = Bullish
        if last_macd > last_signal:
            return 'buy'
        # MACD < Signal = Bearish
        elif last_macd < last_signal:
            return 'sell'
        else:
            return 'neutral'

    def detect_crossover(self, data: List[float]) -> List[str]:
        """
        MACD ve Signal line crossover'larını tespit eder

        Args:
            data: Fiyat listesi

        Returns:
            Sinyal listesi ('bullish_cross', 'bearish_cross', 'neutral')
        """
        macd_line, signal_line, _ = self.calculate(data)

        signals = []

        for i in range(len(data)):
            if macd_line[i] is None or signal_line[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if macd_line[i - 1] is None or signal_line[i - 1] is None:
                signals.append('neutral')
                continue

            # Bullish Crossover: MACD yukarı keser Signal'i
            if macd_line[i - 1] <= signal_line[i - 1] and macd_line[i] > signal_line[i]:
                signals.append('bullish_cross')
            # Bearish Crossover: MACD aşağı keser Signal'i
            elif macd_line[i - 1] >= signal_line[i - 1] and macd_line[i] < signal_line[i]:
                signals.append('bearish_cross')
            else:
                signals.append('neutral')

        return signals

    def detect_divergence(
        self,
        prices: List[float],
        lookback: int = 14
    ) -> List[str]:
        """
        MACD divergence (uyumsuzluk) tespiti yapar

        Bullish Divergence: Fiyat düşerken MACD yükseliyor
        Bearish Divergence: Fiyat yükselirken MACD düşüyor

        Args:
            prices: Fiyat listesi
            lookback: Kaç mum geriye bakılacak

        Returns:
            Divergence sinyalleri ('bullish_div', 'bearish_div', 'neutral')
        """
        macd_line, _, _ = self.calculate(prices)

        signals = []

        for i in range(len(prices)):
            if i < lookback:
                signals.append('neutral')
                continue

            if macd_line[i] is None or macd_line[i - lookback] is None:
                signals.append('neutral')
                continue

            # Son lookback mumda fiyat ve MACD değişimini kontrol et
            price_change = prices[i] - prices[i - lookback]
            macd_change = macd_line[i] - macd_line[i - lookback]

            # Bullish Divergence
            if price_change < 0 and macd_change > 0:
                signals.append('bullish_div')
            # Bearish Divergence
            elif price_change > 0 and macd_change < 0:
                signals.append('bearish_div')
            else:
                signals.append('neutral')

        return signals

    def detect_zero_cross(self, data: List[float]) -> List[str]:
        """
        MACD'nin sıfır çizgisini kesme noktalarını tespit eder

        Args:
            data: Fiyat listesi

        Returns:
            Sinyal listesi ('zero_cross_up', 'zero_cross_down', 'neutral')
        """
        macd_line, _, _ = self.calculate(data)

        signals = []

        for i in range(len(data)):
            if macd_line[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if macd_line[i - 1] is None:
                signals.append('neutral')
                continue

            # Yukarı kesme (negatiften pozitife)
            if macd_line[i - 1] < 0 and macd_line[i] >= 0:
                signals.append('zero_cross_up')
            # Aşağı kesme (pozitiften negatife)
            elif macd_line[i - 1] > 0 and macd_line[i] <= 0:
                signals.append('zero_cross_down')
            else:
                signals.append('neutral')

        return signals

    def get_histogram_momentum(self, data: List[float]) -> List[Optional[str]]:
        """
        Histogram momentum'unu değerlendirir

        Args:
            data: Fiyat listesi

        Returns:
            Momentum durumu ('increasing', 'decreasing', 'neutral')
        """
        _, _, histogram = self.calculate(data)

        momentum = []

        for i in range(len(data)):
            if histogram[i] is None:
                momentum.append(None)
                continue

            if i == 0:
                momentum.append('neutral')
                continue

            if histogram[i - 1] is None:
                momentum.append(None)
                continue

            # Histogram artıyor (güçlenen momentum)
            if histogram[i] > histogram[i - 1]:
                momentum.append('increasing')
            # Histogram azalıyor (zayıflayan momentum)
            elif histogram[i] < histogram[i - 1]:
                momentum.append('decreasing')
            else:
                momentum.append('neutral')

        return momentum

    def calculate_macd_strength(self, data: List[float]) -> List[Optional[float]]:
        """
        MACD gücünü hesaplar (0-100 arası normalize edilmiş)

        Args:
            data: Fiyat listesi

        Returns:
            MACD güç değerleri
        """
        macd_line, signal_line, histogram = self.calculate(data)

        strength = []

        for i, hist in enumerate(histogram):
            if hist is None or macd_line[i] is None:
                strength.append(None)
                continue

            # Histogram'ın mutlak değerini normalize et
            # Güç = |histogram| / |macd_line| * 100
            macd_val = macd_line[i]
            if macd_val == 0:
                strength.append(0.0)
            else:
                power = (abs(hist) / abs(macd_val)) * 100.0
                strength.append(min(power, 100.0))  # 100'le sınırla

        return strength

    def __repr__(self) -> str:
        """String representation"""
        return (f"MACD(fast={self.fast_period}, slow={self.slow_period}, "
                f"signal={self.signal_period})")
