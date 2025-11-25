"""
VWAP (Volume Weighted Average Price) - Hacim Ağırlıklı Ortalama Fiyat
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
VWAP = Σ(Typical Price * Volume) / Σ(Volume)
Typical Price = (High + Low + Close) / 3
"""

from typing import List, Optional


class VWAP:
    """
    Volume Weighted Average Price (Hacim Ağırlıklı Ortalama Fiyat)

    Institutional traders tarafından sıkça kullanılan indikatör.
    - Fiyat > VWAP: Bullish
    - Fiyat < VWAP: Bearish
    - Destek/direnç seviyesi olarak kullanılır
    """

    def __init__(self):
        """VWAP yapıcı metod"""
        pass

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> List[Optional[float]]:
        """
        VWAP değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            VWAP değerleri
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes) or len(highs) != len(volumes):
            return []

        vwap_values = []
        cumulative_tp_volume = 0.0
        cumulative_volume = 0.0

        for i in range(len(highs)):
            # Typical Price
            typical_price = (highs[i] + lows[i] + closes[i]) / 3.0

            # Kümülatif toplamlar
            cumulative_tp_volume += typical_price * volumes[i]
            cumulative_volume += volumes[i]

            if cumulative_volume == 0:
                vwap_values.append(typical_price)
            else:
                vwap = cumulative_tp_volume / cumulative_volume
                vwap_values.append(vwap)

        return vwap_values

    def calculate_session_vwap(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        session_starts: List[int]
    ) -> List[Optional[float]]:
        """
        Session bazlı VWAP hesaplar (günlük sıfırlanan VWAP)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            session_starts: Session başlangıç indeksleri

        Returns:
            Session VWAP değerleri
        """
        vwap_values = []
        cumulative_tp_volume = 0.0
        cumulative_volume = 0.0

        session_idx = 0

        for i in range(len(highs)):
            # Yeni session başlıyor mu?
            if session_idx < len(session_starts) and i == session_starts[session_idx]:
                cumulative_tp_volume = 0.0
                cumulative_volume = 0.0
                session_idx += 1

            # Typical Price
            typical_price = (highs[i] + lows[i] + closes[i]) / 3.0

            # Kümülatif toplamlar
            cumulative_tp_volume += typical_price * volumes[i]
            cumulative_volume += volumes[i]

            if cumulative_volume == 0:
                vwap_values.append(typical_price)
            else:
                vwap = cumulative_tp_volume / cumulative_volume
                vwap_values.append(vwap)

        return vwap_values

    def calculate_vwap_bands(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        num_std: float = 1.0
    ) -> Tuple[List[Optional[float]], List[Optional[float]], List[Optional[float]]]:
        """
        VWAP bantlarını hesaplar (VWAP ± std_dev)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            num_std: Standart sapma çarpanı

        Returns:
            (upper_band, vwap, lower_band) tuple'ı
        """
        vwap_values = self.calculate(highs, lows, closes, volumes)

        upper_band = []
        lower_band = []

        cumulative_variance_volume = 0.0
        cumulative_volume = 0.0

        for i in range(len(highs)):
            typical_price = (highs[i] + lows[i] + closes[i]) / 3.0

            # Variance hesaplama için
            if i > 0 and vwap_values[i] is not None:
                diff = typical_price - vwap_values[i]
                cumulative_variance_volume += (diff ** 2) * volumes[i]

            cumulative_volume += volumes[i]

            if cumulative_volume == 0 or vwap_values[i] is None:
                upper_band.append(None)
                lower_band.append(None)
            else:
                variance = cumulative_variance_volume / cumulative_volume
                std_dev = variance ** 0.5

                upper_band.append(vwap_values[i] + (std_dev * num_std))
                lower_band.append(vwap_values[i] - (std_dev * num_std))

        return upper_band, vwap_values, lower_band

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> str:
        """
        VWAP'a göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            Sinyal
        """
        vwap_values = self.calculate(highs, lows, closes, volumes)

        if not vwap_values or vwap_values[-1] is None or not closes:
            return 'neutral'

        current_price = closes[-1]
        vwap = vwap_values[-1]

        if current_price > vwap:
            return 'buy'
        elif current_price < vwap:
            return 'sell'
        else:
            return 'neutral'

    def detect_crossover(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> List[str]:
        """
        Fiyat-VWAP crossover'larını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            Sinyal listesi
        """
        vwap_values = self.calculate(highs, lows, closes, volumes)

        signals = []

        for i in range(len(closes)):
            if vwap_values[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if vwap_values[i - 1] is None:
                signals.append('neutral')
                continue

            # Bullish Crossover: Fiyat yukarı keser VWAP'ı
            if closes[i - 1] <= vwap_values[i - 1] and closes[i] > vwap_values[i]:
                signals.append('bullish_cross')
            # Bearish Crossover: Fiyat aşağı keser VWAP'ı
            elif closes[i - 1] >= vwap_values[i - 1] and closes[i] < vwap_values[i]:
                signals.append('bearish_cross')
            else:
                signals.append('neutral')

        return signals

    def calculate_distance_from_vwap(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> List[Optional[float]]:
        """
        Fiyatın VWAP'tan yüzdelik uzaklığını hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            Uzaklık % listesi
        """
        vwap_values = self.calculate(highs, lows, closes, volumes)

        distances = []

        for i in range(len(closes)):
            if vwap_values[i] is None or vwap_values[i] == 0:
                distances.append(None)
            else:
                distance_percent = ((closes[i] - vwap_values[i]) / vwap_values[i]) * 100.0
                distances.append(distance_percent)

        return distances

    def __repr__(self) -> str:
        """String representation"""
        return "VWAP()"


# Import for type hint
from typing import Tuple
