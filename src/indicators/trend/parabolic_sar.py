"""
Parabolic SAR (Stop and Reverse)
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- Uptrend SAR: SAR(n+1) = SAR(n) + AF * (EP - SAR(n))
- Downtrend SAR: SAR(n+1) = SAR(n) - AF * (SAR(n) - EP)

EP (Extreme Point): Trend boyunca ulaşılan en yüksek/en düşük
AF (Acceleration Factor): 0.02'den başlar, her yeni EP'de 0.02 artar, max 0.20
"""

from typing import List, Optional, Tuple, Dict


class ParabolicSAR:
    """
    Parabolic SAR (Stop and Reverse)

    Trend takip indikatörü. Stop loss seviyelerini dinamik olarak belirler.
    - Fiyat > SAR: Uptrend
    - Fiyat < SAR: Downtrend

    Attributes:
        initial_af: Başlangıç acceleration factor (varsayılan: 0.02)
        max_af: Maksimum acceleration factor (varsayılan: 0.20)
        af_increment: AF artış miktarı (varsayılan: 0.02)
    """

    def __init__(
        self,
        initial_af: float = 0.02,
        max_af: float = 0.20,
        af_increment: float = 0.02
    ):
        """
        Parabolic SAR yapıcı metod

        Args:
            initial_af: Başlangıç AF (varsayılan: 0.02)
            max_af: Maksimum AF (varsayılan: 0.20)
            af_increment: AF artış miktarı (varsayılan: 0.02)

        Raises:
            ValueError: Eğer parametreler geçersizse
        """
        if initial_af <= 0 or max_af <= 0 or af_increment <= 0:
            raise ValueError("Tüm parametreler pozitif olmalı")

        if initial_af > max_af:
            raise ValueError("Initial AF, max AF'den küçük veya eşit olmalı")

        self.initial_af = initial_af
        self.max_af = max_af
        self.af_increment = af_increment

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[bool]]]:
        """
        Parabolic SAR değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            (sar_values, is_uptrend) tuple'ı
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return [], []

        if len(highs) < 2:
            return [None] * len(highs), [None] * len(highs)

        sar_values = [None]
        is_uptrend_list = [None]

        # Başlangıç durumunu belirle (ilk 2 mumu kullan)
        # Eğer close[1] > close[0] ise uptrend, değilse downtrend
        is_uptrend = closes[1] > closes[0]

        # İlk SAR değeri
        if is_uptrend:
            sar = lows[0]  # Uptrend'de low
            ep = highs[1]  # Extreme point = high
        else:
            sar = highs[0]  # Downtrend'de high
            ep = lows[1]  # Extreme point = low

        sar_values.append(sar)
        is_uptrend_list.append(is_uptrend)

        af = self.initial_af

        # Sonraki değerleri hesapla
        for i in range(2, len(highs)):
            prev_sar = sar
            prev_ep = ep
            prev_af = af

            # SAR hesapla
            if is_uptrend:
                sar = prev_sar + prev_af * (prev_ep - prev_sar)

                # SAR, son 2 mumun low'undan yüksek olmamalı
                sar = min(sar, lows[i - 1], lows[i - 2] if i > 1 else lows[i - 1])

                # Trend reversal kontrolü
                if lows[i] < sar:
                    # Downtrend'e geç
                    is_uptrend = False
                    sar = prev_ep  # SAR = önceki EP
                    ep = lows[i]  # Yeni EP = current low
                    af = self.initial_af  # AF'yi resetle
                else:
                    # Uptrend devam
                    if highs[i] > prev_ep:
                        ep = highs[i]  # Yeni EP
                        af = min(prev_af + self.af_increment, self.max_af)  # AF artır
                    else:
                        ep = prev_ep  # EP aynı kalsın
                        af = prev_af

            else:  # Downtrend
                sar = prev_sar - prev_af * (prev_sar - prev_ep)

                # SAR, son 2 mumun high'ından düşük olmamalı
                sar = max(sar, highs[i - 1], highs[i - 2] if i > 1 else highs[i - 1])

                # Trend reversal kontrolü
                if highs[i] > sar:
                    # Uptrend'e geç
                    is_uptrend = True
                    sar = prev_ep  # SAR = önceki EP
                    ep = highs[i]  # Yeni EP = current high
                    af = self.initial_af  # AF'yi resetle
                else:
                    # Downtrend devam
                    if lows[i] < prev_ep:
                        ep = lows[i]  # Yeni EP
                        af = min(prev_af + self.af_increment, self.max_af)  # AF artır
                    else:
                        ep = prev_ep  # EP aynı kalsın
                        af = prev_af

            sar_values.append(sar)
            is_uptrend_list.append(is_uptrend)

        return sar_values, is_uptrend_list

    def calculate_values(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Dict[str, List[Optional[any]]]:
        """
        SAR değerlerini dictionary olarak döndürür

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            {'sar': [...], 'is_uptrend': [...]}
        """
        sar, is_uptrend = self.calculate(highs, lows, closes)
        return {
            'sar': sar,
            'is_uptrend': is_uptrend
        }

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> str:
        """
        SAR'a göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            'buy', 'sell' veya 'neutral'
        """
        _, is_uptrend = self.calculate(highs, lows, closes)

        if not is_uptrend or is_uptrend[-1] is None:
            return 'neutral'

        if is_uptrend[-1]:
            return 'buy'  # Uptrend
        else:
            return 'sell'  # Downtrend

    def detect_reversal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[str]:
        """
        Trend reversal noktalarını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Sinyal listesi ('bullish_reversal', 'bearish_reversal', 'neutral')
        """
        _, is_uptrend = self.calculate(highs, lows, closes)

        signals = []

        for i in range(len(highs)):
            if is_uptrend[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if is_uptrend[i - 1] is None:
                signals.append('neutral')
                continue

            # Downtrend'den uptrend'e geçiş
            if not is_uptrend[i - 1] and is_uptrend[i]:
                signals.append('bullish_reversal')
            # Uptrend'den downtrend'e geçiş
            elif is_uptrend[i - 1] and not is_uptrend[i]:
                signals.append('bearish_reversal')
            else:
                signals.append('neutral')

        return signals

    def calculate_stop_loss(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        position_side: str
    ) -> Optional[float]:
        """
        Mevcut pozisyon için stop loss seviyesi önerir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            position_side: 'long' veya 'short'

        Returns:
            Stop loss fiyatı veya None
        """
        sar_values, is_uptrend = self.calculate(highs, lows, closes)

        if not sar_values or sar_values[-1] is None:
            return None

        if position_side.lower() == 'long':
            # Long pozisyon için SAR stop loss olarak kullanılabilir
            return sar_values[-1]
        elif position_side.lower() == 'short':
            # Short pozisyon için SAR stop loss olarak kullanılabilir
            return sar_values[-1]
        else:
            return None

    def calculate_trailing_stop(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        count: int = 10
    ) -> List[Optional[float]]:
        """
        Trailing stop değerlerini hesaplar (son count mum için)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            count: Kaç mum?

        Returns:
            Trailing stop seviyeleri
        """
        sar_values, _ = self.calculate(highs, lows, closes)

        if len(sar_values) < count:
            return sar_values

        return sar_values[-count:]

    def get_trend_duration(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Optional[int]:
        """
        Mevcut trendin kaç mumdur sürdüğünü hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Trend süresi (mum sayısı) veya None
        """
        _, is_uptrend = self.calculate(highs, lows, closes)

        if not is_uptrend or is_uptrend[-1] is None:
            return None

        current_trend = is_uptrend[-1]
        duration = 0

        # Geriye doğru say
        for i in range(len(is_uptrend) - 1, -1, -1):
            if is_uptrend[i] is None or is_uptrend[i] != current_trend:
                break
            duration += 1

        return duration

    def __repr__(self) -> str:
        """String representation"""
        return (f"ParabolicSAR(initial_af={self.initial_af}, "
                f"max_af={self.max_af}, af_increment={self.af_increment})")


# Type hint için
from typing import Any as any
