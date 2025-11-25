"""
Bollinger Bands - Bollinger Bantları
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- Middle Band = SMA(Close, period)
- Upper Band = Middle Band + (StdDev * multiplier)
- Lower Band = Middle Band - (StdDev * multiplier)
- %B = (Close - Lower Band) / (Upper Band - Lower Band)
- Bandwidth = (Upper Band - Lower Band) / Middle Band
"""

from typing import List, Optional, Tuple, Dict


class BollingerBands:
    """
    Bollinger Bands (Bollinger Bantları)

    Volatilite indikatörü. Fiyatın standart sapmaya göre bantları.
    - Fiyat > Upper Band: Aşırı alım
    - Fiyat < Lower Band: Aşırı satım
    - Bantlar daralıyor: Düşük volatilite (squeeze)
    - Bantlar genişliyor: Yüksek volatilite

    Attributes:
        period: SMA periyodu (varsayılan: 20)
        multiplier: Standart sapma çarpanı (varsayılan: 2.0)
    """

    def __init__(self, period: int = 20, multiplier: float = 2.0):
        """
        Bollinger Bands yapıcı metod

        Args:
            period: SMA periyodu (varsayılan: 20)
            multiplier: Std dev çarpanı (varsayılan: 2.0)

        Raises:
            ValueError: Eğer parametreler geçersizse
        """
        if period < 2:
            raise ValueError("Period en az 2 olmalı")

        if multiplier <= 0:
            raise ValueError("Multiplier pozitif olmalı")

        self.period = period
        self.multiplier = multiplier

    def calculate(
        self,
        data: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]], List[Optional[float]]]:
        """
        Bollinger Bands değerlerini hesaplar

        Args:
            data: Fiyat listesi (genellikle close fiyatları)

        Returns:
            (upper_band, middle_band, lower_band) tuple'ı
        """
        if not data or len(data) < self.period:
            empty = [None] * len(data) if data else []
            return empty, empty, empty

        from ...math_utils.statistics import std_dev

        upper_band = []
        middle_band = []
        lower_band = []

        for i in range(len(data)):
            if i < self.period - 1:
                upper_band.append(None)
                middle_band.append(None)
                lower_band.append(None)
                continue

            # SMA (Middle Band)
            window = data[i - self.period + 1:i + 1]
            sma = sum(window) / self.period

            # Standard Deviation
            std = std_dev(window, sample=False)  # Population std dev

            # Bands
            upper = sma + (self.multiplier * std)
            lower = sma - (self.multiplier * std)

            upper_band.append(upper)
            middle_band.append(sma)
            lower_band.append(lower)

        return upper_band, middle_band, lower_band

    def calculate_values(
        self,
        data: List[float]
    ) -> Dict[str, List[Optional[float]]]:
        """
        Bollinger Bands değerlerini dictionary olarak döndürür

        Args:
            data: Fiyat listesi

        Returns:
            {'upper': [...], 'middle': [...], 'lower': [...]}
        """
        upper, middle, lower = self.calculate(data)
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }

    def calculate_percent_b(self, data: List[float]) -> List[Optional[float]]:
        """
        %B hesaplar (fiyatın bantlar içindeki konumu)
        %B = (Close - Lower Band) / (Upper Band - Lower Band)

        %B > 1: Üst bandin üstünde
        %B < 0: Alt bandin altında
        %B = 0.5: Orta bantta

        Args:
            data: Fiyat listesi

        Returns:
            %B değerleri
        """
        upper, _, lower = self.calculate(data)

        percent_b = []

        for i in range(len(data)):
            if upper[i] is None or lower[i] is None:
                percent_b.append(None)
                continue

            bandwidth = upper[i] - lower[i]
            if bandwidth == 0:
                percent_b.append(0.5)  # Bantlar aynı
            else:
                pb = (data[i] - lower[i]) / bandwidth
                percent_b.append(pb)

        return percent_b

    def calculate_bandwidth(self, data: List[float]) -> List[Optional[float]]:
        """
        Bandwidth hesaplar (bantların genişliği)
        Bandwidth = (Upper - Lower) / Middle

        Yüksek bandwidth: Yüksek volatilite
        Düşük bandwidth: Düşük volatilite (squeeze)

        Args:
            data: Fiyat listesi

        Returns:
            Bandwidth değerleri
        """
        upper, middle, lower = self.calculate(data)

        bandwidth = []

        for i in range(len(data)):
            if upper[i] is None or middle[i] is None or lower[i] is None:
                bandwidth.append(None)
                continue

            if middle[i] == 0:
                bandwidth.append(0.0)
            else:
                bw = (upper[i] - lower[i]) / middle[i]
                bandwidth.append(bw)

        return bandwidth

    def detect_squeeze(
        self,
        data: List[float],
        lookback: int = 20,
        threshold_percentile: float = 20.0
    ) -> List[bool]:
        """
        Bollinger Squeeze (daralma) tespiti yapar

        Squeeze: Bandwidth'in düşük olduğu durumlar

        Args:
            data: Fiyat listesi
            lookback: Kaç mum geriye bakılacak
            threshold_percentile: Eşik yüzdesi (düşük ise squeeze)

        Returns:
            Squeeze durumu (True/False)
        """
        from ...math_utils.statistics import percentile

        bandwidth = self.calculate_bandwidth(data)

        squeeze_signals = []

        for i in range(len(data)):
            if bandwidth[i] is None:
                squeeze_signals.append(False)
                continue

            if i < lookback:
                squeeze_signals.append(False)
                continue

            # Son lookback bandwidth değerlerini al
            recent_bw = [bw for bw in bandwidth[i - lookback + 1:i + 1] if bw is not None]

            if not recent_bw:
                squeeze_signals.append(False)
                continue

            # Eşik hesapla
            threshold = percentile(recent_bw, threshold_percentile)

            # Eğer mevcut bandwidth eşiğin altındaysa squeeze
            is_squeeze = bandwidth[i] <= threshold
            squeeze_signals.append(is_squeeze)

        return squeeze_signals

    def get_signal(self, data: List[float]) -> str:
        """
        Bollinger Bands'e göre sinyal üretir

        Args:
            data: Fiyat listesi

        Returns:
            Sinyal
        """
        if not data:
            return 'neutral'

        upper, middle, lower = self.calculate(data)

        if upper[-1] is None or middle[-1] is None or lower[-1] is None:
            return 'neutral'

        current_price = data[-1]

        # Fiyatın banttaki konumuna göre sinyal
        if current_price > upper[-1]:
            return 'overbought'  # Üst bandin üstünde
        elif current_price < lower[-1]:
            return 'oversold'  # Alt bandin altında
        elif current_price > middle[-1]:
            return 'buy'  # Orta bandın üstünde
        elif current_price < middle[-1]:
            return 'sell'  # Orta bandın altında
        else:
            return 'neutral'

    def detect_band_touch(self, data: List[float], tolerance: float = 0.001) -> List[str]:
        """
        Fiyatın bantlara dokunmasını tespit eder

        Args:
            data: Fiyat listesi
            tolerance: Dokunma toleransı (yüzdelik)

        Returns:
            Sinyal listesi ('touch_upper', 'touch_lower', 'neutral')
        """
        upper, _, lower = self.calculate(data)

        signals = []

        for i in range(len(data)):
            if upper[i] is None or lower[i] is None:
                signals.append('neutral')
                continue

            # Tolerans hesapla
            upper_threshold = upper[i] * (1 - tolerance)
            lower_threshold = lower[i] * (1 + tolerance)

            if data[i] >= upper_threshold:
                signals.append('touch_upper')
            elif data[i] <= lower_threshold:
                signals.append('touch_lower')
            else:
                signals.append('neutral')

        return signals

    def detect_breakout(self, data: List[float]) -> List[str]:
        """
        Bollinger Band breakout'larını tespit eder

        Args:
            data: Fiyat listesi

        Returns:
            Sinyal listesi ('breakout_upper', 'breakout_lower', 'neutral')
        """
        upper, _, lower = self.calculate(data)

        signals = []

        for i in range(len(data)):
            if upper[i] is None or lower[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if upper[i - 1] is None or lower[i - 1] is None:
                signals.append('neutral')
                continue

            # Üst bandı aşma
            if data[i - 1] <= upper[i - 1] and data[i] > upper[i]:
                signals.append('breakout_upper')
            # Alt bandı kırma
            elif data[i - 1] >= lower[i - 1] and data[i] < lower[i]:
                signals.append('breakout_lower')
            else:
                signals.append('neutral')

        return signals

    def __repr__(self) -> str:
        """String representation"""
        return f"BollingerBands(period={self.period}, multiplier={self.multiplier})"
