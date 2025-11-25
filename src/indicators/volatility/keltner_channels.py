"""
Keltner Channels - Keltner Kanalları
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- Middle Line = EMA(Close, period)
- Upper Channel = Middle Line + (ATR * multiplier)
- Lower Channel = Middle Line - (ATR * multiplier)

Bollinger Bands'e benzer ama ATR kullanır.
"""

from typing import List, Optional, Tuple, Dict


class KeltnerChannels:
    """
    Keltner Channels (Keltner Kanalları)

    Volatilite ve trend indikatörü.
    - Fiyat > Upper Channel: Güçlü uptrend
    - Fiyat < Lower Channel: Güçlü downtrend
    - Dar kanallar: Düşük volatilite
    - Geniş kanallar: Yüksek volatilite

    Attributes:
        ema_period: EMA periyodu (varsayılan: 20)
        atr_period: ATR periyodu (varsayılan: 10)
        multiplier: ATR çarpanı (varsayılan: 2.0)
    """

    def __init__(
        self,
        ema_period: int = 20,
        atr_period: int = 10,
        multiplier: float = 2.0
    ):
        """
        Keltner Channels yapıcı metod

        Args:
            ema_period: EMA periyodu (varsayılan: 20)
            atr_period: ATR periyodu (varsayılan: 10)
            multiplier: ATR çarpanı (varsayılan: 2.0)

        Raises:
            ValueError: Eğer parametreler geçersizse
        """
        if ema_period < 1 or atr_period < 1:
            raise ValueError("Periyotlar en az 1 olmalı")

        if multiplier <= 0:
            raise ValueError("Multiplier pozitif olmalı")

        self.ema_period = ema_period
        self.atr_period = atr_period
        self.multiplier = multiplier

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]], List[Optional[float]]]:
        """
        Keltner Channels değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            (upper_channel, middle_line, lower_channel) tuple'ı
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return [], [], []

        from ..trend.ema import EMA
        from .atr import ATR

        # Middle Line = EMA(close)
        ema = EMA(self.ema_period)
        middle_line = ema.calculate(closes)

        # ATR hesapla
        atr_calc = ATR(self.atr_period)
        atr_values = atr_calc.calculate(highs, lows, closes)

        # Upper ve Lower Channels
        upper_channel = []
        lower_channel = []

        for i in range(len(closes)):
            if middle_line[i] is None or atr_values[i] is None:
                upper_channel.append(None)
                lower_channel.append(None)
            else:
                offset = atr_values[i] * self.multiplier
                upper_channel.append(middle_line[i] + offset)
                lower_channel.append(middle_line[i] - offset)

        return upper_channel, middle_line, lower_channel

    def calculate_values(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Dict[str, List[Optional[float]]]:
        """
        Keltner Channels değerlerini dictionary olarak döndürür

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            {'upper': [...], 'middle': [...], 'lower': [...]}
        """
        upper, middle, lower = self.calculate(highs, lows, closes)
        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> str:
        """
        Keltner Channels'e göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Sinyal
        """
        upper, middle, lower = self.calculate(highs, lows, closes)

        if not closes or upper[-1] is None or middle[-1] is None or lower[-1] is None:
            return 'neutral'

        current_price = closes[-1]

        if current_price > upper[-1]:
            return 'strong_buy'  # Üst kanalın üstünde
        elif current_price < lower[-1]:
            return 'strong_sell'  # Alt kanalın altında
        elif current_price > middle[-1]:
            return 'buy'  # Orta çizginin üstünde
        elif current_price < middle[-1]:
            return 'sell'  # Orta çizginin altında
        else:
            return 'neutral'

    def detect_breakout(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[str]:
        """
        Keltner Channel breakout'larını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Sinyal listesi
        """
        upper, _, lower = self.calculate(highs, lows, closes)

        signals = []

        for i in range(len(closes)):
            if upper[i] is None or lower[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if upper[i - 1] is None or lower[i - 1] is None:
                signals.append('neutral')
                continue

            # Üst kanalı aşma
            if closes[i - 1] <= upper[i - 1] and closes[i] > upper[i]:
                signals.append('breakout_upper')
            # Alt kanalı kırma
            elif closes[i - 1] >= lower[i - 1] and closes[i] < lower[i]:
                signals.append('breakout_lower')
            else:
                signals.append('neutral')

        return signals

    def calculate_channel_width(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        Kanal genişliğini hesaplar (volatilite ölçümü)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Kanal genişliği değerleri
        """
        upper, middle, lower = self.calculate(highs, lows, closes)

        width = []

        for i in range(len(closes)):
            if upper[i] is None or middle[i] is None or lower[i] is None:
                width.append(None)
            elif middle[i] == 0:
                width.append(0.0)
            else:
                # Width = (Upper - Lower) / Middle
                w = (upper[i] - lower[i]) / middle[i]
                width.append(w)

        return width

    def __repr__(self) -> str:
        """String representation"""
        return (f"KeltnerChannels(ema_period={self.ema_period}, "
                f"atr_period={self.atr_period}, multiplier={self.multiplier})")
