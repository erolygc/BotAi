"""
MFI (Money Flow Index) - Para Akışı Endeksi
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula:
1. Typical Price = (High + Low + Close) / 3
2. Money Flow = Typical Price * Volume
3. Positive Money Flow = Money Flow (eğer TP yükseliyorsa)
4. Negative Money Flow = Money Flow (eğer TP düşüyorsa)
5. Money Ratio = Sum(Positive MF, period) / Sum(Negative MF, period)
6. MFI = 100 - (100 / (1 + Money Ratio))

RSI'ın hacim eklenmiş versiyonudur.
"""

from typing import List, Optional


class MFI:
    """
    Money Flow Index (Para Akışı Endeksi)

    Hacim ağırlıklı momentum osilatörü. 0-100 arası değer alır.
    - MFI > 80: Aşırı alım (overbought)
    - MFI < 20: Aşırı satım (oversold)
    - MFI > 50: Bullish
    - MFI < 50: Bearish

    Attributes:
        period: Periyot sayısı (varsayılan: 14)
    """

    def __init__(self, period: int = 14):
        """
        MFI yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 14)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> List[Optional[float]]:
        """
        MFI değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            MFI değerleri (0-100 arası)
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes) or len(highs) != len(volumes):
            return []

        # 1. Typical Price hesapla
        typical_prices = []
        for i in range(len(highs)):
            tp = (highs[i] + lows[i] + closes[i]) / 3.0
            typical_prices.append(tp)

        # 2. Money Flow hesapla
        money_flows = []
        for i in range(len(typical_prices)):
            mf = typical_prices[i] * volumes[i]
            money_flows.append(mf)

        # 3. Positive ve Negative Money Flow'ları ayır
        positive_mf = [0.0]  # İlk mum için karşılaştırma yok
        negative_mf = [0.0]

        for i in range(1, len(typical_prices)):
            if typical_prices[i] > typical_prices[i - 1]:
                positive_mf.append(money_flows[i])
                negative_mf.append(0.0)
            elif typical_prices[i] < typical_prices[i - 1]:
                positive_mf.append(0.0)
                negative_mf.append(money_flows[i])
            else:
                positive_mf.append(0.0)
                negative_mf.append(0.0)

        # 4. MFI hesapla
        mfi_values = []

        for i in range(len(typical_prices)):
            if i < self.period:
                mfi_values.append(None)
                continue

            # Son period için toplamlar
            sum_positive = sum(positive_mf[i - self.period + 1:i + 1])
            sum_negative = sum(negative_mf[i - self.period + 1:i + 1])

            if sum_negative == 0:
                # Negative flow yok = MFI 100
                mfi_values.append(100.0)
            else:
                money_ratio = sum_positive / sum_negative
                mfi = 100.0 - (100.0 / (1.0 + money_ratio))
                mfi_values.append(mfi)

        return mfi_values

    def calculate_single(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> Optional[float]:
        """
        Tek bir MFI değeri hesaplar (son değer)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            MFI değeri veya None
        """
        mfi_values = self.calculate(highs, lows, closes, volumes)
        return mfi_values[-1] if mfi_values else None

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        overbought: float = 80,
        oversold: float = 20
    ) -> str:
        """
        MFI'a göre sinyal üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            overbought: Aşırı alım eşiği (varsayılan: 80)
            oversold: Aşırı satım eşiği (varsayılan: 20)

        Returns:
            Sinyal
        """
        mfi_value = self.calculate_single(highs, lows, closes, volumes)

        if mfi_value is None:
            return 'neutral'

        if mfi_value > overbought:
            return 'overbought'
        elif mfi_value < oversold:
            return 'oversold'
        elif mfi_value > 50:
            return 'buy'
        elif mfi_value < 50:
            return 'sell'
        else:
            return 'neutral'

    def detect_divergence(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        lookback: int = 14
    ) -> List[str]:
        """
        MFI divergence (uyumsuzluk) tespiti yapar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            lookback: Kaç mum geriye bakılacak

        Returns:
            Divergence sinyalleri
        """
        mfi_values = self.calculate(highs, lows, closes, volumes)

        signals = []

        for i in range(len(closes)):
            if i < lookback:
                signals.append('neutral')
                continue

            if mfi_values[i] is None or mfi_values[i - lookback] is None:
                signals.append('neutral')
                continue

            price_change = closes[i] - closes[i - lookback]
            mfi_change = mfi_values[i] - mfi_values[i - lookback]

            # Bullish Divergence
            if price_change < 0 and mfi_change > 0:
                signals.append('bullish_div')
            # Bearish Divergence
            elif price_change > 0 and mfi_change < 0:
                signals.append('bearish_div')
            else:
                signals.append('neutral')

        return signals

    def calculate_money_flow_ratio(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> List[Optional[float]]:
        """
        Money Flow Ratio değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            Money Flow Ratio değerleri
        """
        if not highs:
            return []

        # Typical Price
        typical_prices = [(highs[i] + lows[i] + closes[i]) / 3.0 for i in range(len(highs))]

        # Money Flow
        money_flows = [typical_prices[i] * volumes[i] for i in range(len(typical_prices))]

        # Positive ve Negative MF
        positive_mf = [0.0]
        negative_mf = [0.0]

        for i in range(1, len(typical_prices)):
            if typical_prices[i] > typical_prices[i - 1]:
                positive_mf.append(money_flows[i])
                negative_mf.append(0.0)
            elif typical_prices[i] < typical_prices[i - 1]:
                positive_mf.append(0.0)
                negative_mf.append(money_flows[i])
            else:
                positive_mf.append(0.0)
                negative_mf.append(0.0)

        # Money Flow Ratio
        mfr_values = []

        for i in range(len(typical_prices)):
            if i < self.period:
                mfr_values.append(None)
                continue

            sum_positive = sum(positive_mf[i - self.period + 1:i + 1])
            sum_negative = sum(negative_mf[i - self.period + 1:i + 1])

            if sum_negative == 0:
                mfr_values.append(None)  # Sonsuz
            else:
                mfr_values.append(sum_positive / sum_negative)

        return mfr_values

    def __repr__(self) -> str:
        """String representation"""
        return f"MFI(period={self.period})"
