"""
SMA (Simple Moving Average) - Basit Hareketli Ortalama
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula: SMA = (P1 + P2 + ... + Pn) / n
P = Fiyat, n = Period
"""

from typing import List, Optional


class SMA:
    """
    Simple Moving Average (Basit Hareketli Ortalama)

    En basit trend indikatörü. Son N periyodun aritmetik ortalamasını alır.

    Attributes:
        period: Periyot sayısı
    """

    def __init__(self, period: int = 20):
        """
        SMA yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 20)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period

    def calculate(self, data: List[float]) -> List[Optional[float]]:
        """
        SMA değerlerini hesaplar

        Args:
            data: Fiyat listesi

        Returns:
            SMA değerleri listesi (ilk period-1 eleman None olur)
        """
        if not data:
            return []

        if len(data) < self.period:
            return [None] * len(data)

        sma_values = [None] * (self.period - 1)

        # İlk SMA değerini hesapla
        first_sum = sum(data[:self.period])
        sma_values.append(first_sum / self.period)

        # Kayan pencere ile devam et (optimize edilmiş)
        for i in range(self.period, len(data)):
            # Eski değeri çıkar, yeni değeri ekle
            current_sum = first_sum - data[i - self.period] + data[i]
            sma_values.append(current_sum / self.period)
            first_sum = current_sum

        return sma_values

    def calculate_single(self, data: List[float]) -> Optional[float]:
        """
        Tek bir SMA değeri hesaplar (son period için)

        Args:
            data: Fiyat listesi (en az period uzunluğunda olmalı)

        Returns:
            SMA değeri veya None
        """
        if len(data) < self.period:
            return None

        return sum(data[-self.period:]) / self.period

    def calculate_from_index(
        self,
        data: List[float],
        index: int
    ) -> Optional[float]:
        """
        Belirli bir index için SMA hesaplar

        Args:
            data: Fiyat listesi
            index: Hedef index

        Returns:
            SMA değeri veya None
        """
        if index < self.period - 1 or index >= len(data):
            return None

        start_idx = index - self.period + 1
        window = data[start_idx:index + 1]
        return sum(window) / self.period

    def calculate_custom_period(
        self,
        data: List[float],
        period: int
    ) -> List[Optional[float]]:
        """
        Özel periyot ile SMA hesaplar (nesne period'unu değiştirmeden)

        Args:
            data: Fiyat listesi
            period: Özel periyot

        Returns:
            SMA değerleri listesi
        """
        temp_sma = SMA(period)
        return temp_sma.calculate(data)

    def get_signal(self, data: List[float], price: float) -> str:
        """
        SMA'ya göre sinyal üretir

        Args:
            data: Geçmiş fiyat listesi
            price: Mevcut fiyat

        Returns:
            'buy', 'sell' veya 'neutral'
        """
        sma_value = self.calculate_single(data)

        if sma_value is None:
            return 'neutral'

        if price > sma_value:
            return 'buy'  # Fiyat SMA üstünde = Yükseliş trendi
        elif price < sma_value:
            return 'sell'  # Fiyat SMA altında = Düşüş trendi
        else:
            return 'neutral'

    def detect_crossover(
        self,
        data: List[float],
        fast_period: int,
        slow_period: int
    ) -> List[str]:
        """
        İki SMA arasında crossover tespiti yapar

        Args:
            data: Fiyat listesi
            fast_period: Hızlı SMA periyodu
            slow_period: Yavaş SMA periyodu

        Returns:
            Sinyal listesi ('golden_cross', 'death_cross', 'neutral')
        """
        fast_sma = SMA(fast_period).calculate(data)
        slow_sma = SMA(slow_period).calculate(data)

        signals = []

        for i in range(len(data)):
            if fast_sma[i] is None or slow_sma[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            # Önceki değerleri kontrol et
            if fast_sma[i - 1] is None or slow_sma[i - 1] is None:
                signals.append('neutral')
                continue

            # Golden Cross: Fast SMA yukarı keser Slow SMA'yı
            if fast_sma[i - 1] <= slow_sma[i - 1] and fast_sma[i] > slow_sma[i]:
                signals.append('golden_cross')
            # Death Cross: Fast SMA aşağı keser Slow SMA'yı
            elif fast_sma[i - 1] >= slow_sma[i - 1] and fast_sma[i] < slow_sma[i]:
                signals.append('death_cross')
            else:
                signals.append('neutral')

        return signals

    def calculate_distance_from_sma(
        self,
        data: List[float]
    ) -> List[Optional[float]]:
        """
        Fiyatın SMA'dan yüzdelik uzaklığını hesaplar

        Args:
            data: Fiyat listesi

        Returns:
            Uzaklık % listesi
        """
        sma_values = self.calculate(data)
        distances = []

        for i, (price, sma) in enumerate(zip(data, sma_values)):
            if sma is None or sma == 0:
                distances.append(None)
            else:
                distance_percent = ((price - sma) / sma) * 100.0
                distances.append(distance_percent)

        return distances

    def __repr__(self) -> str:
        """String representation"""
        return f"SMA(period={self.period})"
