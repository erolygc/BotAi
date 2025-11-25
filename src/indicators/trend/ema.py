"""
EMA (Exponential Moving Average) - Üstel Hareketli Ortalama
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- Multiplier = 2 / (period + 1)
- EMA_today = (Price_today * Multiplier) + (EMA_yesterday * (1 - Multiplier))
- İlk EMA = SMA(period)
"""

from typing import List, Optional


class EMA:
    """
    Exponential Moving Average (Üstel Hareketli Ortalama)

    Yakın geçmişe daha fazla ağırlık veren hareketli ortalama.
    SMA'dan daha hızlı fiyat değişimlerine tepki verir.

    Attributes:
        period: Periyot sayısı
        multiplier: Smoothing faktörü = 2 / (period + 1)
    """

    def __init__(self, period: int = 20):
        """
        EMA yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 20)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period
        self.multiplier = 2.0 / (period + 1)

    def calculate(self, data: List[float], use_sma_seed: bool = True) -> List[Optional[float]]:
        """
        EMA değerlerini hesaplar

        Args:
            data: Fiyat listesi
            use_sma_seed: True ise ilk EMA için SMA kullan (standart), False ise ilk fiyatı kullan

        Returns:
            EMA değerleri listesi
        """
        if not data:
            return []

        if len(data) < self.period and use_sma_seed:
            return [None] * len(data)

        ema_values = []

        if use_sma_seed:
            # İlk period-1 değer None
            ema_values = [None] * (self.period - 1)

            # İlk EMA = SMA(period)
            first_ema = sum(data[:self.period]) / self.period
            ema_values.append(first_ema)

            # Sonraki değerler
            for i in range(self.period, len(data)):
                new_ema = (data[i] * self.multiplier) + (first_ema * (1 - self.multiplier))
                ema_values.append(new_ema)
                first_ema = new_ema
        else:
            # İlk EMA = İlk fiyat
            ema_values.append(data[0])

            # Sonraki değerler
            for i in range(1, len(data)):
                new_ema = (data[i] * self.multiplier) + (ema_values[-1] * (1 - self.multiplier))
                ema_values.append(new_ema)

        return ema_values

    def calculate_single(
        self,
        data: List[float],
        use_sma_seed: bool = True
    ) -> Optional[float]:
        """
        Tek bir EMA değeri hesaplar (son değer)

        Args:
            data: Fiyat listesi
            use_sma_seed: SMA kullanılsın mı?

        Returns:
            EMA değeri veya None
        """
        ema_values = self.calculate(data, use_sma_seed)
        return ema_values[-1] if ema_values else None

    def calculate_incremental(
        self,
        previous_ema: float,
        current_price: float
    ) -> float:
        """
        İnkremental (artımlı) EMA hesaplar
        Gerçek zamanlı hesaplama için optimize edilmiş

        Args:
            previous_ema: Önceki EMA değeri
            current_price: Mevcut fiyat

        Returns:
            Yeni EMA değeri
        """
        return (current_price * self.multiplier) + (previous_ema * (1 - self.multiplier))

    def get_signal(self, data: List[float], price: float) -> str:
        """
        EMA'ya göre sinyal üretir

        Args:
            data: Geçmiş fiyat listesi
            price: Mevcut fiyat

        Returns:
            'buy', 'sell' veya 'neutral'
        """
        ema_value = self.calculate_single(data)

        if ema_value is None:
            return 'neutral'

        if price > ema_value:
            return 'buy'  # Fiyat EMA üstünde
        elif price < ema_value:
            return 'sell'  # Fiyat EMA altında
        else:
            return 'neutral'

    def detect_crossover(
        self,
        data: List[float],
        fast_period: int,
        slow_period: int
    ) -> List[str]:
        """
        İki EMA arasında crossover tespiti yapar

        Args:
            data: Fiyat listesi
            fast_period: Hızlı EMA periyodu
            slow_period: Yavaş EMA periyodu

        Returns:
            Sinyal listesi ('golden_cross', 'death_cross', 'neutral')
        """
        fast_ema = EMA(fast_period).calculate(data)
        slow_ema = EMA(slow_period).calculate(data)

        signals = []

        for i in range(len(data)):
            if fast_ema[i] is None or slow_ema[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if fast_ema[i - 1] is None or slow_ema[i - 1] is None:
                signals.append('neutral')
                continue

            # Golden Cross: Fast EMA yukarı keser Slow EMA'yı
            if fast_ema[i - 1] <= slow_ema[i - 1] and fast_ema[i] > slow_ema[i]:
                signals.append('golden_cross')
            # Death Cross: Fast EMA aşağı keser Slow EMA'yı
            elif fast_ema[i - 1] >= slow_ema[i - 1] and fast_ema[i] < slow_ema[i]:
                signals.append('death_cross')
            else:
                signals.append('neutral')

        return signals

    def calculate_distance_from_ema(
        self,
        data: List[float]
    ) -> List[Optional[float]]:
        """
        Fiyatın EMA'dan yüzdelik uzaklığını hesaplar

        Args:
            data: Fiyat listesi

        Returns:
            Uzaklık % listesi
        """
        ema_values = self.calculate(data)
        distances = []

        for i, (price, ema) in enumerate(zip(data, ema_values)):
            if ema is None or ema == 0:
                distances.append(None)
            else:
                distance_percent = ((price - ema) / ema) * 100.0
                distances.append(distance_percent)

        return distances

    def calculate_ema_ribbon(
        self,
        data: List[float],
        periods: List[int]
    ) -> Dict[int, List[Optional[float]]]:
        """
        EMA Ribbon (Şerit) hesaplar - Birden fazla EMA

        Args:
            data: Fiyat listesi
            periods: Period listesi örn: [8, 13, 21, 34, 55]

        Returns:
            {period: ema_values} dictionary'si
        """
        ribbon = {}
        for period in periods:
            ema = EMA(period)
            ribbon[period] = ema.calculate(data)
        return ribbon

    def __repr__(self) -> str:
        """String representation"""
        return f"EMA(period={self.period}, multiplier={self.multiplier:.4f})"


# Import needed for type hint
from typing import Dict
