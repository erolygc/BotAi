"""
Candlestick - Mum (OHLCV) verileri yapısı
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır
"""

from typing import List, Optional, Dict, Any
from datetime import datetime


class Candle:
    """
    Tek bir mum (candlestick) verisi

    Attributes:
        timestamp: Mum açılış zamanı (Unix timestamp - ms)
        open: Açılış fiyatı
        high: En yüksek fiyat
        low: En düşük fiyat
        close: Kapanış fiyatı
        volume: İşlem hacmi
        close_time: Mum kapanış zamanı (Unix timestamp - ms)
        quote_volume: Quote asset hacmi (örn: USDT hacmi)
        trades: İşlem sayısı
        taker_buy_base: Taker alım base asset hacmi
        taker_buy_quote: Taker alım quote asset hacmi
    """

    def __init__(
        self,
        timestamp: int,
        open: float,
        high: float,
        low: float,
        close: float,
        volume: float,
        close_time: Optional[int] = None,
        quote_volume: Optional[float] = None,
        trades: Optional[int] = None,
        taker_buy_base: Optional[float] = None,
        taker_buy_quote: Optional[float] = None
    ):
        """
        Candle yapıcı metod

        Args:
            timestamp: Açılış zamanı (Unix timestamp - ms)
            open: Açılış fiyatı
            high: En yüksek fiyat
            low: En düşük fiyat
            close: Kapanış fiyatı
            volume: İşlem hacmi
            close_time: Kapanış zamanı (opsiyonel)
            quote_volume: Quote asset hacmi (opsiyonel)
            trades: İşlem sayısı (opsiyonel)
            taker_buy_base: Taker alım base hacmi (opsiyonel)
            taker_buy_quote: Taker alım quote hacmi (opsiyonel)
        """
        self.timestamp = timestamp
        self.open = float(open)
        self.high = float(high)
        self.low = float(low)
        self.close = float(close)
        self.volume = float(volume)

        self.close_time = close_time
        self.quote_volume = float(quote_volume) if quote_volume else None
        self.trades = trades
        self.taker_buy_base = float(taker_buy_base) if taker_buy_base else None
        self.taker_buy_quote = float(taker_buy_quote) if taker_buy_quote else None

        # Doğrulama
        self._validate()

    def _validate(self) -> None:
        """Mum verilerinin tutarlılığını kontrol eder"""
        if self.high < self.low:
            raise ValueError(f"High ({self.high}) low'dan ({self.low}) küçük olamaz")

        if self.high < self.open or self.high < self.close:
            raise ValueError(f"High ({self.high}) open/close'dan küçük olamaz")

        if self.low > self.open or self.low > self.close:
            raise ValueError(f"Low ({self.low}) open/close'dan büyük olamaz")

        if self.volume < 0:
            raise ValueError(f"Volume negatif olamaz: {self.volume}")

    @property
    def body(self) -> float:
        """
        Mum gövdesi uzunluğu

        Returns:
            |close - open|
        """
        return abs(self.close - self.open)

    @property
    def body_percent(self) -> float:
        """
        Mum gövdesi yüzdesi (tüm muma göre)

        Returns:
            Body / Range * 100
        """
        range_val = self.range
        if range_val == 0:
            return 0.0
        return (self.body / range_val) * 100.0

    @property
    def range(self) -> float:
        """
        Mum aralığı (high - low)

        Returns:
            High - Low
        """
        return self.high - self.low

    @property
    def upper_wick(self) -> float:
        """
        Üst fitil uzunluğu

        Returns:
            High - max(open, close)
        """
        return self.high - max(self.open, self.close)

    @property
    def lower_wick(self) -> float:
        """
        Alt fitil uzunluğu

        Returns:
            min(open, close) - Low
        """
        return min(self.open, self.close) - self.low

    @property
    def upper_wick_percent(self) -> float:
        """
        Üst fitil yüzdesi

        Returns:
            Upper wick / Range * 100
        """
        if self.range == 0:
            return 0.0
        return (self.upper_wick / self.range) * 100.0

    @property
    def lower_wick_percent(self) -> float:
        """
        Alt fitil yüzdesi

        Returns:
            Lower wick / Range * 100
        """
        if self.range == 0:
            return 0.0
        return (self.lower_wick / self.range) * 100.0

    @property
    def is_bullish(self) -> bool:
        """Yükseliş mumu mu?"""
        return self.close > self.open

    @property
    def is_bearish(self) -> bool:
        """Düşüş mumu mu?"""
        return self.close < self.open

    @property
    def is_doji(self) -> bool:
        """
        Doji mumu mu? (gövde çok küçük)
        Doji: body < %5 of range
        """
        return self.body_percent < 5.0

    @property
    def is_hammer(self) -> bool:
        """
        Hammer pattern mı?
        - Küçük gövde (<%33)
        - Uzun alt fitil (>%50)
        - Kısa üst fitil (<%10)
        """
        return (self.body_percent < 33.0 and
                self.lower_wick_percent > 50.0 and
                self.upper_wick_percent < 10.0)

    @property
    def is_shooting_star(self) -> bool:
        """
        Shooting star pattern mı?
        - Küçük gövde (<%33)
        - Uzun üst fitil (>%50)
        - Kısa alt fitil (<%10)
        """
        return (self.body_percent < 33.0 and
                self.upper_wick_percent > 50.0 and
                self.lower_wick_percent < 10.0)

    @property
    def is_marubozu(self) -> bool:
        """
        Marubozu mumu mu? (fitiller çok küçük)
        Marubozu: body > %95 of range
        """
        return self.body_percent > 95.0

    @property
    def typical_price(self) -> float:
        """
        Tipik fiyat
        Formula: (High + Low + Close) / 3
        """
        return (self.high + self.low + self.close) / 3.0

    @property
    def weighted_close(self) -> float:
        """
        Ağırlıklı kapanış
        Formula: (High + Low + 2*Close) / 4
        """
        return (self.high + self.low + 2 * self.close) / 4.0

    @property
    def median_price(self) -> float:
        """
        Medyan fiyat
        Formula: (High + Low) / 2
        """
        return (self.high + self.low) / 2.0

    @property
    def buy_pressure(self) -> float:
        """
        Alıcı baskısı göstergesi (0-1 arası)
        1: Tamamen bullish
        0: Tamamen bearish
        """
        if self.range == 0:
            return 0.5

        return (self.close - self.low) / self.range

    @property
    def sell_pressure(self) -> float:
        """
        Satıcı baskısı göstergesi (0-1 arası)
        """
        return 1.0 - self.buy_pressure

    def get_datetime(self) -> datetime:
        """
        Timestamp'i datetime objesine çevirir

        Returns:
            Datetime objesi
        """
        return datetime.fromtimestamp(self.timestamp / 1000.0)

    def to_dict(self) -> Dict[str, Any]:
        """Dictionary'ye çevirir"""
        return {
            'timestamp': self.timestamp,
            'datetime': self.get_datetime().isoformat(),
            'open': self.open,
            'high': self.high,
            'low': self.low,
            'close': self.close,
            'volume': self.volume,
            'close_time': self.close_time,
            'quote_volume': self.quote_volume,
            'trades': self.trades,
            'taker_buy_base': self.taker_buy_base,
            'taker_buy_quote': self.taker_buy_quote,
            'body': self.body,
            'range': self.range,
            'upper_wick': self.upper_wick,
            'lower_wick': self.lower_wick,
            'is_bullish': self.is_bullish,
            'is_bearish': self.is_bearish,
            'typical_price': self.typical_price
        }

    def __repr__(self) -> str:
        """String representation"""
        return (f"Candle(timestamp={self.timestamp}, O={self.open}, "
                f"H={self.high}, L={self.low}, C={self.close}, V={self.volume})")


class Candlestick:
    """
    Bir sembol için mum verileri koleksiyonu

    Attributes:
        symbol: Trading çifti (BTCUSDT, vb.)
        timeframe: Zaman dilimi (1m, 5m, 1h, 1d, vb.)
        candles: Mum verileri listesi
    """

    def __init__(self, symbol: str, timeframe: str):
        """
        Candlestick yapıcı metod

        Args:
            symbol: Trading çifti
            timeframe: Zaman dilimi
        """
        self.symbol = symbol.upper()
        self.timeframe = timeframe
        self.candles: List[Candle] = []

    def add_candle(
        self,
        timestamp: int = None,
        open: float = None,
        high: float = None,
        low: float = None,
        close: float = None,
        volume: float = None,
        **kwargs
    ) -> None:
        """
        Yeni mum ekler

        Args:
            timestamp: Zaman damgası (None ise şimdiki zaman)
            open: Açılış fiyatı
            high: En yüksek
            low: En düşük
            close: Kapanış
            volume: Hacim
            **kwargs: Diğer opsiyonel parametreler
        """
        if timestamp is None:
            timestamp = int(datetime.now().timestamp() * 1000)

        candle = Candle(
            timestamp=timestamp,
            open=open,
            high=high,
            low=low,
            close=close,
            volume=volume,
            **kwargs
        )

        self.candles.append(candle)

    def add_candles(self, candles_data: List[Dict[str, Any]]) -> None:
        """
        Toplu mum ekler

        Args:
            candles_data: Mum verileri dictionary listesi
        """
        for candle_data in candles_data:
            self.add_candle(**candle_data)

    def get_last_candle(self) -> Optional[Candle]:
        """Son mumu döndürür"""
        return self.candles[-1] if self.candles else None

    def get_candles(self, count: Optional[int] = None) -> List[Candle]:
        """
        Mumları döndürür

        Args:
            count: Son kaç mum? (None ise hepsi)

        Returns:
            Mum listesi
        """
        if count is None:
            return self.candles
        return self.candles[-count:] if count <= len(self.candles) else self.candles

    def get_open_prices(self, count: Optional[int] = None) -> List[float]:
        """Açılış fiyatlarını döndürür"""
        candles = self.get_candles(count)
        return [c.open for c in candles]

    def get_high_prices(self, count: Optional[int] = None) -> List[float]:
        """En yüksek fiyatları döndürür"""
        candles = self.get_candles(count)
        return [c.high for c in candles]

    def get_low_prices(self, count: Optional[int] = None) -> List[float]:
        """En düşük fiyatları döndürür"""
        candles = self.get_candles(count)
        return [c.low for c in candles]

    def get_close_prices(self, count: Optional[int] = None) -> List[float]:
        """Kapanış fiyatlarını döndürür"""
        candles = self.get_candles(count)
        return [c.close for c in candles]

    def get_volumes(self, count: Optional[int] = None) -> List[float]:
        """Hacimleri döndürür"""
        candles = self.get_candles(count)
        return [c.volume for c in candles]

    def get_typical_prices(self, count: Optional[int] = None) -> List[float]:
        """Tipik fiyatları döndürür"""
        candles = self.get_candles(count)
        return [c.typical_price for c in candles]

    def get_median_prices(self, count: Optional[int] = None) -> List[float]:
        """Medyan fiyatları döndürür"""
        candles = self.get_candles(count)
        return [c.median_price for c in candles]

    def get_weighted_closes(self, count: Optional[int] = None) -> List[float]:
        """Ağırlıklı kapanışları döndürür"""
        candles = self.get_candles(count)
        return [c.weighted_close for c in candles]

    def get_true_range(self, count: Optional[int] = None) -> List[float]:
        """
        True Range değerlerini hesaplar
        TR = max(high - low, |high - prev_close|, |low - prev_close|)

        Args:
            count: Son kaç mum?

        Returns:
            True range listesi
        """
        candles = self.get_candles(count)
        if len(candles) < 2:
            return [c.range for c in candles]

        tr_values = [candles[0].range]  # İlk mum için sadece range

        for i in range(1, len(candles)):
            current = candles[i]
            previous = candles[i - 1]

            tr = max(
                current.high - current.low,
                abs(current.high - previous.close),
                abs(current.low - previous.close)
            )
            tr_values.append(tr)

        return tr_values

    def get_price_change(self, count: Optional[int] = None) -> List[float]:
        """
        Fiyat değişimlerini hesaplar (close - prev_close)

        Args:
            count: Son kaç mum?

        Returns:
            Fiyat değişimleri listesi
        """
        candles = self.get_candles(count)
        if len(candles) < 2:
            return [0.0] * len(candles)

        changes = [0.0]  # İlk mum için değişim yok

        for i in range(1, len(candles)):
            change = candles[i].close - candles[i - 1].close
            changes.append(change)

        return changes

    def get_price_change_percent(self, count: Optional[int] = None) -> List[float]:
        """
        Fiyat değişim yüzdelerini hesaplar

        Args:
            count: Son kaç mum?

        Returns:
            Yüzde değişimler listesi
        """
        candles = self.get_candles(count)
        if len(candles) < 2:
            return [0.0] * len(candles)

        changes = [0.0]  # İlk mum için değişim yok

        for i in range(1, len(candles)):
            prev_close = candles[i - 1].close
            if prev_close != 0:
                change = ((candles[i].close - prev_close) / prev_close) * 100.0
            else:
                change = 0.0
            changes.append(change)

        return changes

    def clear(self) -> None:
        """Tüm mumları temizler"""
        self.candles.clear()

    def __len__(self) -> int:
        """Mum sayısı"""
        return len(self.candles)

    def __getitem__(self, index: int) -> Candle:
        """Index ile mum erişimi"""
        return self.candles[index]

    def __repr__(self) -> str:
        """String representation"""
        return f"Candlestick(symbol={self.symbol}, timeframe={self.timeframe}, candles={len(self.candles)})"
