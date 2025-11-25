"""
ADX (Average Directional Index) - Ortalama Yönlü Endeks
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Formula (Wilder's method):
1. True Range (TR) = max(high - low, |high - prev_close|, |low - prev_close|)
2. +DM = high - prev_high (eğer pozitif ve > -DM)
3. -DM = prev_low - low (eğer pozitif ve > +DM)
4. +DI = 100 * Smoothed(+DM) / Smoothed(TR)
5. -DI = 100 * Smoothed(-DM) / Smoothed(TR)
6. DX = 100 * |+DI - -DI| / (+DI + -DI)
7. ADX = Smoothed(DX)

Smoothing: Wilder's Smoothing (EMA benzeri)
"""

from typing import List, Optional, Tuple, Dict


class ADX:
    """
    Average Directional Index (Ortalama Yönlü Endeks)

    Trend gücünü ölçer (0-100 arası).
    - 0-25: Zayıf/yokolan trend
    - 25-50: Güçlü trend
    - 50-75: Çok güçlü trend
    - 75-100: Aşırı güçlü trend

    Attributes:
        period: Periyot sayısı (varsayılan: 14)
    """

    def __init__(self, period: int = 14):
        """
        ADX yapıcı metod

        Args:
            period: Periyot sayısı (varsayılan: 14, Wilder standart)

        Raises:
            ValueError: Eğer period < 1 ise
        """
        if period < 1:
            raise ValueError("Period en az 1 olmalı")

        self.period = period

    def _calculate_true_range(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[Optional[float]]:
        """
        True Range hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            True Range değerleri
        """
        tr_values = [None]  # İlk mum için önceki close yok

        for i in range(1, len(highs)):
            tr = max(
                highs[i] - lows[i],
                abs(highs[i] - closes[i - 1]),
                abs(lows[i] - closes[i - 1])
            )
            tr_values.append(tr)

        return tr_values

    def _calculate_directional_movement(
        self,
        highs: List[float],
        lows: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]]]:
        """
        +DM ve -DM hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları

        Returns:
            (+DM, -DM) tuple'ı
        """
        plus_dm = [None]  # İlk mum için hesaplama yok
        minus_dm = [None]

        for i in range(1, len(highs)):
            high_diff = highs[i] - highs[i - 1]
            low_diff = lows[i - 1] - lows[i]

            # +DM
            if high_diff > low_diff and high_diff > 0:
                plus_dm.append(high_diff)
            else:
                plus_dm.append(0.0)

            # -DM
            if low_diff > high_diff and low_diff > 0:
                minus_dm.append(low_diff)
            else:
                minus_dm.append(0.0)

        return plus_dm, minus_dm

    def _wilder_smoothing(
        self,
        data: List[float],
        period: int
    ) -> List[Optional[float]]:
        """
        Wilder's Smoothing uygular
        Smoothed = (Previous Smoothed * (period - 1) + Current) / period

        Args:
            data: Veri listesi
            period: Smoothing periyodu

        Returns:
            Smoothed değerler
        """
        # None değerleri atla
        valid_data = [v for v in data if v is not None]

        if len(valid_data) < period:
            return [None] * len(data)

        smoothed = [None] * (period - 1)

        # İlk smoothed değer = ilk period'un ortalaması
        first_smooth = sum(valid_data[:period]) / period
        smoothed.append(first_smooth)

        # Sonraki değerler
        current_smooth = first_smooth
        for i in range(period, len(valid_data)):
            current_smooth = ((current_smooth * (period - 1)) + valid_data[i]) / period
            smoothed.append(current_smooth)

        return smoothed

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Tuple[List[Optional[float]], List[Optional[float]], List[Optional[float]]]:
        """
        ADX, +DI ve -DI değerlerini hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            (adx, plus_di, minus_di) tuple'ı
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes):
            return [], [], []

        # 1. True Range hesapla
        tr = self._calculate_true_range(highs, lows, closes)

        # 2. Directional Movement hesapla
        plus_dm, minus_dm = self._calculate_directional_movement(highs, lows)

        # 3. Smooth TR, +DM, -DM
        smoothed_tr = self._wilder_smoothing([v if v is not None else 0 for v in tr], self.period)
        smoothed_plus_dm = self._wilder_smoothing([v if v is not None else 0 for v in plus_dm], self.period)
        smoothed_minus_dm = self._wilder_smoothing([v if v is not None else 0 for v in minus_dm], self.period)

        # 4. +DI ve -DI hesapla
        plus_di = []
        minus_di = []

        for i in range(len(highs)):
            if (smoothed_tr[i] is None or smoothed_plus_dm[i] is None or
                smoothed_minus_dm[i] is None or smoothed_tr[i] == 0):
                plus_di.append(None)
                minus_di.append(None)
            else:
                plus_di.append(100.0 * smoothed_plus_dm[i] / smoothed_tr[i])
                minus_di.append(100.0 * smoothed_minus_dm[i] / smoothed_tr[i])

        # 5. DX hesapla
        dx = []
        for i in range(len(highs)):
            if plus_di[i] is None or minus_di[i] is None:
                dx.append(None)
            else:
                di_sum = plus_di[i] + minus_di[i]
                if di_sum == 0:
                    dx.append(0.0)
                else:
                    dx.append(100.0 * abs(plus_di[i] - minus_di[i]) / di_sum)

        # 6. ADX = Smoothed DX
        adx = self._wilder_smoothing([v if v is not None else 0 for v in dx], self.period)

        return adx, plus_di, minus_di

    def calculate_values(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> Dict[str, List[Optional[float]]]:
        """
        ADX değerlerini dictionary olarak döndürür

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            {'adx': [...], 'plus_di': [...], 'minus_di': [...]}
        """
        adx, plus_di, minus_di = self.calculate(highs, lows, closes)
        return {
            'adx': adx,
            'plus_di': plus_di,
            'minus_di': minus_di
        }

    def get_trend_strength(self, adx_value: Optional[float]) -> str:
        """
        ADX değerine göre trend gücünü değerlendirir

        Args:
            adx_value: ADX değeri

        Returns:
            Trend gücü ('weak', 'strong', 'very_strong', 'extreme')
        """
        if adx_value is None:
            return 'unknown'

        if adx_value < 25:
            return 'weak'  # Zayıf veya yok
        elif adx_value < 50:
            return 'strong'  # Güçlü
        elif adx_value < 75:
            return 'very_strong'  # Çok güçlü
        else:
            return 'extreme'  # Aşırı güçlü

    def get_signal(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> str:
        """
        ADX'e göre trend yönü sinyali üretir

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            'buy', 'sell' veya 'neutral'
        """
        adx, plus_di, minus_di = self.calculate(highs, lows, closes)

        if not adx or adx[-1] is None:
            return 'neutral'

        if plus_di[-1] is None or minus_di[-1] is None:
            return 'neutral'

        # ADX > 25 ve +DI > -DI = Bullish
        if adx[-1] > 25 and plus_di[-1] > minus_di[-1]:
            return 'buy'
        # ADX > 25 ve -DI > +DI = Bearish
        elif adx[-1] > 25 and minus_di[-1] > plus_di[-1]:
            return 'sell'
        else:
            return 'neutral'  # Zayıf trend

    def detect_di_crossover(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float]
    ) -> List[str]:
        """
        +DI ve -DI crossover'larını tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları

        Returns:
            Sinyal listesi ('bullish_cross', 'bearish_cross', 'neutral')
        """
        _, plus_di, minus_di = self.calculate(highs, lows, closes)

        signals = []

        for i in range(len(highs)):
            if plus_di[i] is None or minus_di[i] is None:
                signals.append('neutral')
                continue

            if i == 0:
                signals.append('neutral')
                continue

            if plus_di[i - 1] is None or minus_di[i - 1] is None:
                signals.append('neutral')
                continue

            # Bullish Crossover: +DI yukarı keser -DI'yi
            if plus_di[i - 1] <= minus_di[i - 1] and plus_di[i] > minus_di[i]:
                signals.append('bullish_cross')
            # Bearish Crossover: -DI yukarı keser +DI'yi
            elif minus_di[i - 1] <= plus_di[i - 1] and minus_di[i] > plus_di[i]:
                signals.append('bearish_cross')
            else:
                signals.append('neutral')

        return signals

    def calculate_adxr(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        adxr_period: int = 14
    ) -> List[Optional[float]]:
        """
        ADXR (ADX Rating) hesaplar
        ADXR = (ADX + ADX[adxr_period ago]) / 2

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            adxr_period: ADXR periyodu

        Returns:
            ADXR değerleri
        """
        adx, _, _ = self.calculate(highs, lows, closes)

        adxr = []

        for i in range(len(adx)):
            if i < adxr_period:
                adxr.append(None)
            elif adx[i] is None or adx[i - adxr_period] is None:
                adxr.append(None)
            else:
                adxr.append((adx[i] + adx[i - adxr_period]) / 2.0)

        return adxr

    def __repr__(self) -> str:
        """String representation"""
        return f"ADX(period={self.period})"
