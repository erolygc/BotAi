"""
OBV (On-Balance Volume) - Denge Hacmi
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- Eğer Close > Previous Close: OBV = Previous OBV + Volume
- Eğer Close < Previous Close: OBV = Previous OBV - Volume
- Eğer Close = Previous Close: OBV = Previous OBV
"""

from typing import List, Optional


class OBV:
    """
    On-Balance Volume (Denge Hacmi)

    Kümülatif hacim indikatörü. Fiyat yönüne göre hacmi toplar/çıkarır.
    - OBV yükseliyor + Fiyat yükseliyor: Güçlü uptrend
    - OBV düşüyor + Fiyat düşüyor: Güçlü downtrend
    - Divergence: Fiyat ve OBV ters yönde hareket ediyorsa trend zayıflıyor
    """

    def __init__(self):
        """OBV yapıcı metod"""
        pass

    def calculate(
        self,
        closes: List[float],
        volumes: List[float],
        initial_obv: float = 0.0
    ) -> List[float]:
        """
        OBV değerlerini hesaplar

        Args:
            closes: Close fiyatları
            volumes: Hacimler
            initial_obv: Başlangıç OBV değeri (varsayılan: 0)

        Returns:
            OBV değerleri
        """
        if not closes or len(closes) != len(volumes):
            return []

        obv_values = [initial_obv]

        for i in range(1, len(closes)):
            if closes[i] > closes[i - 1]:
                # Fiyat yükseliyor: hacmi ekle
                obv_values.append(obv_values[-1] + volumes[i])
            elif closes[i] < closes[i - 1]:
                # Fiyat düşüyor: hacmi çıkar
                obv_values.append(obv_values[-1] - volumes[i])
            else:
                # Fiyat aynı: OBV değişmez
                obv_values.append(obv_values[-1])

        return obv_values

    def calculate_obv_ema(
        self,
        closes: List[float],
        volumes: List[float],
        ema_period: int = 20
    ) -> List[Optional[float]]:
        """
        OBV'nin EMA'sını hesaplar (sinyal çizgisi için)

        Args:
            closes: Close fiyatları
            volumes: Hacimler
            ema_period: EMA periyodu

        Returns:
            OBV EMA değerleri
        """
        from ..trend.ema import EMA

        obv_values = self.calculate(closes, volumes)

        ema = EMA(ema_period)
        obv_ema = ema.calculate(obv_values, use_sma_seed=True)

        return obv_ema

    def detect_divergence(
        self,
        closes: List[float],
        volumes: List[float],
        lookback: int = 14
    ) -> List[str]:
        """
        OBV-Fiyat divergence (uyumsuzluk) tespiti yapar

        Bullish Divergence: Fiyat düşerken OBV yükseliyor
        Bearish Divergence: Fiyat yükselirken OBV düşüyor

        Args:
            closes: Close fiyatları
            volumes: Hacimler
            lookback: Kaç mum geriye bakılacak

        Returns:
            Divergence sinyalleri
        """
        obv_values = self.calculate(closes, volumes)

        signals = []

        for i in range(len(closes)):
            if i < lookback:
                signals.append('neutral')
                continue

            price_change = closes[i] - closes[i - lookback]
            obv_change = obv_values[i] - obv_values[i - lookback]

            # Bullish Divergence
            if price_change < 0 and obv_change > 0:
                signals.append('bullish_div')
            # Bearish Divergence
            elif price_change > 0 and obv_change < 0:
                signals.append('bearish_div')
            else:
                signals.append('neutral')

        return signals

    def get_trend(
        self,
        closes: List[float],
        volumes: List[float],
        lookback: int = 10
    ) -> str:
        """
        OBV trendini değerlendirir

        Args:
            closes: Close fiyatları
            volumes: Hacimler
            lookback: Kaç mum geriye bakılacak

        Returns:
            Trend ('uptrend', 'downtrend', 'neutral')
        """
        obv_values = self.calculate(closes, volumes)

        if len(obv_values) < lookback + 1:
            return 'neutral'

        # Son lookback OBV'nin ortalaması
        recent_avg = sum(obv_values[-lookback:]) / lookback

        # Bir önceki lookback OBV'nin ortalaması
        prev_avg = sum(obv_values[-lookback * 2:-lookback]) / lookback

        if recent_avg > prev_avg * 1.05:  # %5 artış
            return 'uptrend'
        elif recent_avg < prev_avg * 0.95:  # %5 azalış
            return 'downtrend'
        else:
            return 'neutral'

    def calculate_obv_oscillator(
        self,
        closes: List[float],
        volumes: List[float],
        short_period: int = 10,
        long_period: int = 30
    ) -> List[Optional[float]]:
        """
        OBV Oscillator hesaplar (OBV_short - OBV_long)

        Args:
            closes: Close fiyatları
            volumes: Hacimler
            short_period: Kısa EMA periyodu
            long_period: Uzun EMA periyodu

        Returns:
            OBV Oscillator değerleri
        """
        from ..trend.ema import EMA

        obv_values = self.calculate(closes, volumes)

        short_ema = EMA(short_period)
        long_ema = EMA(long_period)

        obv_short = short_ema.calculate(obv_values, use_sma_seed=True)
        obv_long = long_ema.calculate(obv_values, use_sma_seed=True)

        oscillator = []

        for i in range(len(obv_values)):
            if obv_short[i] is None or obv_long[i] is None:
                oscillator.append(None)
            else:
                oscillator.append(obv_short[i] - obv_long[i])

        return oscillator

    def __repr__(self) -> str:
        """String representation"""
        return "OBV()"
