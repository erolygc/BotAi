"""
CVD (Cumulative Volume Delta) - Kümülatif Hacim Deltası
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
- Volume Delta = Buy Volume - Sell Volume
- CVD = Kümülatif toplam (Volume Delta)

Buy Volume: Taker buy işlemlerinin hacmi (fiyatı yukarı iten)
Sell Volume: Taker sell işlemlerinin hacmi (fiyatı aşağı iten)
"""

from typing import List, Optional


class CVD:
    """
    Cumulative Volume Delta (Kümülatif Hacim Deltası)

    Alım ve satım baskısını ölçen kümülatif hacim indikatörü.
    - CVD yükseliyor: Alım baskısı dominant
    - CVD düşüyor: Satım baskısı dominant
    - Divergence: CVD ve fiyat ters yönde hareket ediyorsa dikkatli olunmalı
    """

    def __init__(self):
        """CVD yapıcı metod"""
        pass

    def calculate(
        self,
        buy_volumes: List[float],
        sell_volumes: List[float],
        initial_cvd: float = 0.0
    ) -> List[float]:
        """
        CVD değerlerini hesaplar

        Args:
            buy_volumes: Alım hacimleri (taker buy)
            sell_volumes: Satım hacimleri (taker sell)
            initial_cvd: Başlangıç CVD değeri (varsayılan: 0)

        Returns:
            CVD değerleri
        """
        if not buy_volumes or len(buy_volumes) != len(sell_volumes):
            return []

        cvd_values = []
        cumulative = initial_cvd

        for i in range(len(buy_volumes)):
            # Delta = Buy - Sell
            delta = buy_volumes[i] - sell_volumes[i]
            cumulative += delta
            cvd_values.append(cumulative)

        return cvd_values

    def calculate_from_closes(
        self,
        closes: List[float],
        volumes: List[float],
        initial_cvd: float = 0.0
    ) -> List[float]:
        """
        Close fiyatları kullanarak CVD hesaplar (buy/sell ayrımı olmadan)

        Close yükseliyorsa: Buy volume
        Close düşüyorsa: Sell volume

        Args:
            closes: Close fiyatları
            volumes: Hacimler
            initial_cvd: Başlangıç CVD

        Returns:
            CVD değerleri
        """
        if not closes or len(closes) != len(volumes):
            return []

        cvd_values = [initial_cvd]  # İlk mum için delta yok
        cumulative = initial_cvd

        for i in range(1, len(closes)):
            if closes[i] > closes[i - 1]:
                # Fiyat yükseliyor: Buy volume
                delta = volumes[i]
            elif closes[i] < closes[i - 1]:
                # Fiyat düşüyor: Sell volume
                delta = -volumes[i]
            else:
                # Fiyat aynı: Delta sıfır
                delta = 0.0

            cumulative += delta
            cvd_values.append(cumulative)

        return cvd_values

    def calculate_from_candles(
        self,
        opens: List[float],
        closes: List[float],
        highs: List[float],
        lows: List[float],
        volumes: List[float],
        initial_cvd: float = 0.0
    ) -> List[float]:
        """
        Mum verileri kullanarak CVD hesaplar (daha gelişmiş)

        Bullish mum: Buy pressure dominant
        Bearish mum: Sell pressure dominant

        Args:
            opens: Open fiyatları
            closes: Close fiyatları
            highs: High fiyatları
            lows: Low fiyatları
            volumes: Hacimler
            initial_cvd: Başlangıç CVD

        Returns:
            CVD değerleri
        """
        if not opens or len(opens) != len(closes):
            return []

        cvd_values = []
        cumulative = initial_cvd

        for i in range(len(opens)):
            # Mum gövdesi
            body = closes[i] - opens[i]
            range_val = highs[i] - lows[i]

            if range_val == 0:
                # Doji: nötr kabul et
                delta = 0.0
            else:
                # Buy/Sell oranını hesapla
                # Bullish mum: pozitif delta
                # Bearish mum: negatif delta
                buy_ratio = (closes[i] - lows[i]) / range_val
                sell_ratio = (highs[i] - closes[i]) / range_val

                # Delta hesapla
                delta = volumes[i] * (buy_ratio - sell_ratio)

            cumulative += delta
            cvd_values.append(cumulative)

        return cvd_values

    def calculate_cvd_ema(
        self,
        buy_volumes: List[float],
        sell_volumes: List[float],
        ema_period: int = 20
    ) -> List[Optional[float]]:
        """
        CVD'nin EMA'sını hesaplar (sinyal çizgisi için)

        Args:
            buy_volumes: Alım hacimleri
            sell_volumes: Satım hacimleri
            ema_period: EMA periyodu

        Returns:
            CVD EMA değerleri
        """
        from ..trend.ema import EMA

        cvd_values = self.calculate(buy_volumes, sell_volumes)

        ema = EMA(ema_period)
        cvd_ema = ema.calculate(cvd_values, use_sma_seed=True)

        return cvd_ema

    def detect_divergence(
        self,
        closes: List[float],
        buy_volumes: List[float],
        sell_volumes: List[float],
        lookback: int = 14
    ) -> List[str]:
        """
        CVD-Fiyat divergence (uyumsuzluk) tespiti yapar

        Bullish Divergence: Fiyat düşerken CVD yükseliyor
        Bearish Divergence: Fiyat yükselirken CVD düşüyor

        Args:
            closes: Close fiyatları
            buy_volumes: Alım hacimleri
            sell_volumes: Satım hacimleri
            lookback: Kaç mum geriye bakılacak

        Returns:
            Divergence sinyalleri
        """
        cvd_values = self.calculate(buy_volumes, sell_volumes)

        signals = []

        for i in range(len(closes)):
            if i < lookback:
                signals.append('neutral')
                continue

            price_change = closes[i] - closes[i - lookback]
            cvd_change = cvd_values[i] - cvd_values[i - lookback]

            # Bullish Divergence
            if price_change < 0 and cvd_change > 0:
                signals.append('bullish_div')
            # Bearish Divergence
            elif price_change > 0 and cvd_change < 0:
                signals.append('bearish_div')
            else:
                signals.append('neutral')

        return signals

    def get_trend(
        self,
        buy_volumes: List[float],
        sell_volumes: List[float],
        lookback: int = 10
    ) -> str:
        """
        CVD trendini değerlendirir

        Args:
            buy_volumes: Alım hacimleri
            sell_volumes: Satım hacimleri
            lookback: Kaç mum geriye bakılacak

        Returns:
            Trend ('uptrend', 'downtrend', 'neutral')
        """
        cvd_values = self.calculate(buy_volumes, sell_volumes)

        if len(cvd_values) < lookback + 1:
            return 'neutral'

        # CVD değişimi
        cvd_change = cvd_values[-1] - cvd_values[-lookback - 1]

        # Toplam hacim
        total_volume = sum(buy_volumes[-lookback:]) + sum(sell_volumes[-lookback:])

        if total_volume == 0:
            return 'neutral'

        # Değişim yüzdesi
        change_percent = (cvd_change / total_volume) * 100.0

        if change_percent > 10:
            return 'uptrend'  # Güçlü alım baskısı
        elif change_percent < -10:
            return 'downtrend'  # Güçlü satım baskısı
        else:
            return 'neutral'

    def calculate_delta_percentage(
        self,
        buy_volumes: List[float],
        sell_volumes: List[float]
    ) -> List[Optional[float]]:
        """
        Her mumun delta yüzdesini hesaplar
        Delta% = (Buy - Sell) / (Buy + Sell) * 100

        Args:
            buy_volumes: Alım hacimleri
            sell_volumes: Satım hacimleri

        Returns:
            Delta yüzdesi listesi (-100 ile +100 arası)
        """
        delta_percentages = []

        for i in range(len(buy_volumes)):
            total = buy_volumes[i] + sell_volumes[i]

            if total == 0:
                delta_percentages.append(0.0)
            else:
                delta = buy_volumes[i] - sell_volumes[i]
                delta_pct = (delta / total) * 100.0
                delta_percentages.append(delta_pct)

        return delta_percentages

    def get_buy_sell_pressure(
        self,
        buy_volumes: List[float],
        sell_volumes: List[float],
        count: int = 10
    ) -> Dict[str, float]:
        """
        Son N mumun alım/satım baskısını hesaplar

        Args:
            buy_volumes: Alım hacimleri
            sell_volumes: Satım hacimleri
            count: Kaç mum?

        Returns:
            {'buy_pressure': ..., 'sell_pressure': ..., 'buy_percent': ...}
        """
        recent_buy = sum(buy_volumes[-count:])
        recent_sell = sum(sell_volumes[-count:])

        total = recent_buy + recent_sell

        if total == 0:
            return {
                'buy_pressure': 0.0,
                'sell_pressure': 0.0,
                'buy_percent': 50.0,
                'sell_percent': 50.0
            }

        return {
            'buy_pressure': recent_buy,
            'sell_pressure': recent_sell,
            'buy_percent': (recent_buy / total) * 100.0,
            'sell_percent': (recent_sell / total) * 100.0
        }

    def __repr__(self) -> str:
        """String representation"""
        return "CVD()"


# Import for type hint
from typing import Dict
