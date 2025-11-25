"""
RSI (Relative Strength Index) - Göreceli Güç Endeksi
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula (Wilder's method):
1. Fiyat değişimi = Close - Previous Close
2. Gain = değişim > 0 ise değişim, değilse 0
3. Loss = değişim < 0 ise |değişim|, değilse 0
4. Average Gain = Wilder's Smoothing(Gain, period)
5. Average Loss = Wilder's Smoothing(Loss, period)
6. RS = Average Gain / Average Loss
7. RSI = 100 - (100 / (1 + RS))
"""

from typing import List, Optional


class RSI:
    """
    Relative Strength Index (Göreceli Güç Endeksi)

    Momentum osilatörü. 0-100 arası değer alır.
    - RSI > 70: Aşırı alım bölgesi (overbought)
    - RSI < 30: Aşırı satım bölgesi (oversold)
    - RSI = 50: Nötr

    Attributes:
        period: Periyot sayısı (varsayılan: 14, Wilder standart)
    """

    def __init__(self, period: int = 14):
        """
        RSI yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 14)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period

    def _calculate_changes(self, data: List[float]) -> Tuple[List[float], List[float]]:
        """
        Gains ve Losses hesaplar

        Args:
            data: Fiyat listesi

        Returns:
            (gains, losses) tuple'ı
        """
        gains = [0.0]  # İlk mum için değişim yok
        losses = [0.0]

        for i in range(1, len(data)):
            change = data[i] - data[i - 1]

            if change > 0:
                gains.append(change)
                losses.append(0.0)
            elif change < 0:
                gains.append(0.0)
                losses.append(abs(change))
            else:
                gains.append(0.0)
                losses.append(0.0)

        return gains, losses

    def _wilder_smoothing(
        self,
        data: List[float],
        period: int
    ) -> List[Optional[float]]:
        """
        Wilder's Smoothing uygular
        First Value = SMA(period)
        Subsequent Values = (Previous Value * (period - 1) + Current Value) / period

        Args:
            data: Veri listesi
            period: Periyot

        Returns:
            Smoothed değerler
        """
        if len(data) < period:
            return [None] * len(data)

        smoothed = [None] * (period - 1)

        # İlk smoothed değer = SMA
        first_avg = sum(data[:period]) / period
        smoothed.append(first_avg)

        # Sonraki değerler
        prev_avg = first_avg
        for i in range(period, len(data)):
            new_avg = ((prev_avg * (period - 1)) + data[i]) / period
            smoothed.append(new_avg)
            prev_avg = new_avg

        return smoothed

    def calculate(self, data: List[float]) -> List[Optional[float]]:
        """
        RSI değerlerini hesaplar

        Args:
            data: Fiyat listesi

        Returns:
            RSI değerleri (0-100 arası)
        """
        if not data or len(data) < 2:
            return [None] * len(data) if data else []

        # Gains ve Losses hesapla
        gains, losses = self._calculate_changes(data)

        # Smoothed averages hesapla
        avg_gains = self._wilder_smoothing(gains, self.period)
        avg_losses = self._wilder_smoothing(losses, self.period)

        # RSI hesapla
        rsi_values = []

        for i in range(len(data)):
            if avg_gains[i] is None or avg_losses[i] is None:
                rsi_values.append(None)
                continue

            if avg_losses[i] == 0:
                # Loss yok = RSI 100
                rsi_values.append(100.0)
            else:
                rs = avg_gains[i] / avg_losses[i]
                rsi = 100.0 - (100.0 / (1.0 + rs))
                rsi_values.append(rsi)

        return rsi_values

    def calculate_single(self, data: List[float]) -> Optional[float]:
        """
        Tek bir RSI değeri hesaplar (son değer)

        Args:
            data: Fiyat listesi

        Returns:
            RSI değeri veya None
        """
        rsi_values = self.calculate(data)
        return rsi_values[-1] if rsi_values else None

    def get_signal(self, data: List[float], overbought: float = 70, oversold: float = 30) -> str:
        """
        RSI'a göre sinyal üretir

        Args:
            data: Fiyat listesi
            overbought: Aşırı alım eşiği (varsayılan: 70)
            oversold: Aşırı satım eşiği (varsayılan: 30)

        Returns:
            'buy', 'sell', 'overbought', 'oversold' veya 'neutral'
        """
        rsi_value = self.calculate_single(data)

        if rsi_value is None:
            return 'neutral'

        if rsi_value > overbought:
            return 'overbought'  # Aşırı alım - satış sinyali
        elif rsi_value < oversold:
            return 'oversold'  # Aşırı satım - alış sinyali
        elif rsi_value > 50:
            return 'buy'  # Bullish
        elif rsi_value < 50:
            return 'sell'  # Bearish
        else:
            return 'neutral'

    def detect_divergence(
        self,
        prices: List[float],
        lookback: int = 14
    ) -> List[str]:
        """
        RSI divergence (uyumsuzluk) tespiti yapar

        Bullish Divergence: Fiyat düşerken RSI yükseliyor
        Bearish Divergence: Fiyat yükselirken RSI düşüyor

        Args:
            prices: Fiyat listesi
            lookback: Kaç mum geriye bakılacak

        Returns:
            Divergence sinyalleri
        """
        rsi_values = self.calculate(prices)

        signals = []

        for i in range(len(prices)):
            if i < lookback:
                signals.append('neutral')
                continue

            if rsi_values[i] is None or rsi_values[i - lookback] is None:
                signals.append('neutral')
                continue

            price_change = prices[i] - prices[i - lookback]
            rsi_change = rsi_values[i] - rsi_values[i - lookback]

            # Bullish Divergence
            if price_change < 0 and rsi_change > 0:
                signals.append('bullish_div')
            # Bearish Divergence
            elif price_change > 0 and rsi_change < 0:
                signals.append('bearish_div')
            else:
                signals.append('neutral')

        return signals

    def detect_overbought_oversold_crossover(
        self,
        data: List[float],
        overbought: float = 70,
        oversold: float = 30
    ) -> List[str]:
        """
        RSI'ın aşırı alım/satım bölgelerine giriş/çıkışlarını tespit eder

        Args:
            data: Fiyat listesi
            overbought: Aşırı alım eşiği
            oversold: Aşırı satım eşiği

        Returns:
            Sinyal listesi
        """
        rsi_values = self.calculate(data)

        signals = []

        for i in range(len(data)):
            if rsi_values[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if rsi_values[i - 1] is None:
                signals.append('neutral')
                continue

            # Oversold bölgesinden yukarı çıkış (alış sinyali)
            if rsi_values[i - 1] < oversold and rsi_values[i] >= oversold:
                signals.append('exit_oversold')
            # Overbought bölgesinden aşağı çıkış (satış sinyali)
            elif rsi_values[i - 1] > overbought and rsi_values[i] <= overbought:
                signals.append('exit_overbought')
            # Overbought bölgesine giriş
            elif rsi_values[i - 1] <= overbought and rsi_values[i] > overbought:
                signals.append('enter_overbought')
            # Oversold bölgesine giriş
            elif rsi_values[i - 1] >= oversold and rsi_values[i] < oversold:
                signals.append('enter_oversold')
            else:
                signals.append('neutral')

        return signals

    def calculate_rsi_ema(
        self,
        data: List[float],
        ema_period: int = 9
    ) -> List[Optional[float]]:
        """
        RSI'ın EMA'sını hesaplar (RSI smoothing için)

        Args:
            data: Fiyat listesi
            ema_period: EMA periyodu

        Returns:
            RSI EMA değerleri
        """
        from ..trend.ema import EMA

        rsi_values = self.calculate(data)

        # None değerleri filtrele
        valid_rsi = [v for v in rsi_values if v is not None]

        if not valid_rsi:
            return [None] * len(data)

        ema = EMA(ema_period)
        rsi_ema = ema.calculate(valid_rsi, use_sma_seed=True)

        # None'ları başa ekle
        first_valid_idx = next(i for i, v in enumerate(rsi_values) if v is not None)
        result = [None] * first_valid_idx
        result.extend(rsi_ema)

        return result

    def get_strength(self, rsi_value: Optional[float]) -> str:
        """
        RSI değerine göre güç durumunu değerlendirir

        Args:
            rsi_value: RSI değeri

        Returns:
            Güç durumu
        """
        if rsi_value is None:
            return 'unknown'

        if rsi_value >= 80:
            return 'extremely_overbought'
        elif rsi_value >= 70:
            return 'overbought'
        elif rsi_value >= 60:
            return 'strong_bullish'
        elif rsi_value >= 50:
            return 'bullish'
        elif rsi_value >= 40:
            return 'bearish'
        elif rsi_value >= 30:
            return 'strong_bearish'
        elif rsi_value >= 20:
            return 'oversold'
        else:
            return 'extremely_oversold'

    def __repr__(self) -> str:
        """String representation"""
        return f"RSI(period={self.period})"


# Import for type hint
from typing import Tuple
