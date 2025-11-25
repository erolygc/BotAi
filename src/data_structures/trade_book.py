"""
TradeBook - İşlem defteri (gerçekleşen işlemler) yapısı
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır
"""

from typing import List, Dict, Optional, Any
from datetime import datetime


class Trade:
    """
    Tek bir gerçekleşmiş işlem

    Attributes:
        trade_id: İşlem ID
        price: İşlem fiyatı
        quantity: İşlem miktarı
        timestamp: İşlem zamanı (Unix timestamp - ms)
        is_buyer_maker: Alıcı maker mı? (False ise alıcı taker)
        side: 'buy' veya 'sell' (taker tarafından)
    """

    def __init__(
        self,
        trade_id: int,
        price: float,
        quantity: float,
        timestamp: int,
        is_buyer_maker: bool
    ):
        """
        Trade yapıcı metod

        Args:
            trade_id: İşlem ID
            price: Fiyat
            quantity: Miktar
            timestamp: Zaman damgası
            is_buyer_maker: Alıcı maker mı?
        """
        self.trade_id = trade_id
        self.price = float(price)
        self.quantity = float(quantity)
        self.timestamp = timestamp
        self.is_buyer_maker = is_buyer_maker

        # Taker tarafı
        # is_buyer_maker = True -> Satıcı taker (sell)
        # is_buyer_maker = False -> Alıcı taker (buy)
        self.side = 'sell' if is_buyer_maker else 'buy'

    @property
    def notional(self) -> float:
        """
        İşlem değeri (fiyat * miktar)

        Returns:
            Notional değer
        """
        return self.price * self.quantity

    @property
    def is_buy(self) -> bool:
        """Alım işlemi mi? (taker buy)"""
        return self.side == 'buy'

    @property
    def is_sell(self) -> bool:
        """Satım işlemi mi? (taker sell)"""
        return self.side == 'sell'

    @property
    def signed_quantity(self) -> float:
        """
        İşaretli miktar (buy: +, sell: -)

        Returns:
            +quantity eğer buy, -quantity eğer sell
        """
        return self.quantity if self.is_buy else -self.quantity

    @property
    def signed_notional(self) -> float:
        """
        İşaretli notional (buy: +, sell: -)

        Returns:
            +notional eğer buy, -notional eğer sell
        """
        return self.notional if self.is_buy else -self.notional

    def get_datetime(self) -> datetime:
        """Timestamp'i datetime'a çevirir"""
        return datetime.fromtimestamp(self.timestamp / 1000.0)

    def to_dict(self) -> Dict[str, Any]:
        """Dictionary'ye çevirir"""
        return {
            'trade_id': self.trade_id,
            'price': self.price,
            'quantity': self.quantity,
            'notional': self.notional,
            'timestamp': self.timestamp,
            'datetime': self.get_datetime().isoformat(),
            'is_buyer_maker': self.is_buyer_maker,
            'side': self.side
        }

    def __repr__(self) -> str:
        """String representation"""
        return (f"Trade(id={self.trade_id}, price={self.price}, "
                f"qty={self.quantity}, side={self.side})")


class TradeBook:
    """
    Gerçekleşen işlemlerin koleksiyonu

    Attributes:
        symbol: Trading çifti
        trades: İşlem listesi
    """

    def __init__(self, symbol: str):
        """
        TradeBook yapıcı metod

        Args:
            symbol: Trading çifti
        """
        self.symbol = symbol.upper()
        self.trades: List[Trade] = []

    def add_trade(
        self,
        trade_id: int,
        price: float,
        quantity: float,
        timestamp: int,
        is_buyer_maker: bool
    ) -> None:
        """
        Yeni işlem ekler

        Args:
            trade_id: İşlem ID
            price: Fiyat
            quantity: Miktar
            timestamp: Zaman damgası
            is_buyer_maker: Alıcı maker mı?
        """
        trade = Trade(trade_id, price, quantity, timestamp, is_buyer_maker)
        self.trades.append(trade)

    def add_trades(self, trades_data: List[Dict[str, Any]]) -> None:
        """
        Toplu işlem ekler

        Args:
            trades_data: İşlem verileri listesi
        """
        for trade_data in trades_data:
            self.add_trade(**trade_data)

    def get_last_trade(self) -> Optional[Trade]:
        """Son işlemi döndürür"""
        return self.trades[-1] if self.trades else None

    def get_trades(self, count: Optional[int] = None) -> List[Trade]:
        """
        İşlemleri döndürür

        Args:
            count: Son kaç işlem? (None ise hepsi)

        Returns:
            İşlem listesi
        """
        if count is None:
            return self.trades
        return self.trades[-count:] if count <= len(self.trades) else self.trades

    def get_trades_in_timerange(
        self,
        start_time: int,
        end_time: int
    ) -> List[Trade]:
        """
        Belirli zaman aralığındaki işlemleri döndürür

        Args:
            start_time: Başlangıç zamanı (Unix timestamp - ms)
            end_time: Bitiş zamanı (Unix timestamp - ms)

        Returns:
            İşlem listesi
        """
        return [
            trade for trade in self.trades
            if start_time <= trade.timestamp <= end_time
        ]

    def get_buy_trades(self, count: Optional[int] = None) -> List[Trade]:
        """
        Alım işlemlerini (taker buy) döndürür

        Args:
            count: Son kaç işlem?

        Returns:
            Alım işlemleri listesi
        """
        trades = self.get_trades(count)
        return [trade for trade in trades if trade.is_buy]

    def get_sell_trades(self, count: Optional[int] = None) -> List[Trade]:
        """
        Satım işlemlerini (taker sell) döndürür

        Args:
            count: Son kaç işlem?

        Returns:
            Satım işlemleri listesi
        """
        trades = self.get_trades(count)
        return [trade for trade in trades if trade.is_sell]

    def get_total_volume(self, count: Optional[int] = None) -> float:
        """
        Toplam hacmi hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Toplam hacim
        """
        trades = self.get_trades(count)
        return sum(trade.quantity for trade in trades)

    def get_buy_volume(self, count: Optional[int] = None) -> float:
        """
        Toplam alım hacmini hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Alım hacmi
        """
        trades = self.get_buy_trades(count)
        return sum(trade.quantity for trade in trades)

    def get_sell_volume(self, count: Optional[int] = None) -> float:
        """
        Toplam satım hacmini hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Satım hacmi
        """
        trades = self.get_sell_trades(count)
        return sum(trade.quantity for trade in trades)

    def get_volume_delta(self, count: Optional[int] = None) -> float:
        """
        Hacim deltasını hesaplar (buy - sell)

        Args:
            count: Son kaç işlem?

        Returns:
            Volume delta
        """
        return self.get_buy_volume(count) - self.get_sell_volume(count)

    def get_cumulative_volume_delta(self, count: Optional[int] = None) -> List[float]:
        """
        Kümülatif hacim deltası (CVD) hesaplar
        CVD her işlem için buy_volume - sell_volume'ün birikimli toplamı

        Args:
            count: Son kaç işlem?

        Returns:
            CVD değerleri listesi
        """
        trades = self.get_trades(count)
        if not trades:
            return []

        cvd_values = []
        cumulative = 0.0

        for trade in trades:
            cumulative += trade.signed_quantity
            cvd_values.append(cumulative)

        return cvd_values

    def get_buy_sell_ratio(self, count: Optional[int] = None) -> Optional[float]:
        """
        Alım/Satım oranını hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Buy/Sell ratio veya None
        """
        buy_vol = self.get_buy_volume(count)
        sell_vol = self.get_sell_volume(count)

        if sell_vol == 0:
            return None

        return buy_vol / sell_vol

    def get_buyer_pressure(self, count: Optional[int] = None) -> float:
        """
        Alıcı baskısı yüzdesi (0-100)

        Args:
            count: Son kaç işlem?

        Returns:
            Alıcı baskısı %
        """
        buy_vol = self.get_buy_volume(count)
        total_vol = self.get_total_volume(count)

        if total_vol == 0:
            return 50.0

        return (buy_vol / total_vol) * 100.0

    def get_seller_pressure(self, count: Optional[int] = None) -> float:
        """
        Satıcı baskısı yüzdesi (0-100)

        Args:
            count: Son kaç işlem?

        Returns:
            Satıcı baskısı %
        """
        return 100.0 - self.get_buyer_pressure(count)

    def get_vwap(self, count: Optional[int] = None) -> Optional[float]:
        """
        Volume Weighted Average Price hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            VWAP değeri veya None
        """
        trades = self.get_trades(count)
        if not trades:
            return None

        total_notional = sum(trade.notional for trade in trades)
        total_volume = sum(trade.quantity for trade in trades)

        if total_volume == 0:
            return None

        return total_notional / total_volume

    def get_trade_sizes(self, count: Optional[int] = None) -> List[float]:
        """
        İşlem büyüklüklerini döndürür

        Args:
            count: Son kaç işlem?

        Returns:
            İşlem büyüklükleri listesi
        """
        trades = self.get_trades(count)
        return [trade.quantity for trade in trades]

    def get_average_trade_size(self, count: Optional[int] = None) -> Optional[float]:
        """
        Ortalama işlem büyüklüğünü hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Ortalama işlem büyüklüğü veya None
        """
        trades = self.get_trades(count)
        if not trades:
            return None

        total = sum(trade.quantity for trade in trades)
        return total / len(trades)

    def get_large_trades(
        self,
        threshold: float,
        count: Optional[int] = None
    ) -> List[Trade]:
        """
        Belirli eşiğin üstündeki büyük işlemleri bulur

        Args:
            threshold: Minimum işlem büyüklüğü
            count: Son kaç işlem içinde aranacak?

        Returns:
            Büyük işlemler listesi
        """
        trades = self.get_trades(count)
        return [trade for trade in trades if trade.quantity >= threshold]

    def get_trade_frequency(self, time_window_ms: int = 60000) -> float:
        """
        İşlem frekansını hesaplar (işlem/saniye)

        Args:
            time_window_ms: Zaman penceresi (milisaniye)

        Returns:
            İşlem/saniye
        """
        if not self.trades or len(self.trades) < 2:
            return 0.0

        last_trade = self.trades[-1]
        cutoff_time = last_trade.timestamp - time_window_ms

        recent_trades = [
            trade for trade in self.trades
            if trade.timestamp >= cutoff_time
        ]

        if len(recent_trades) < 2:
            return 0.0

        time_span_seconds = time_window_ms / 1000.0
        return len(recent_trades) / time_span_seconds

    def get_price_impact(self, count: int = 100) -> Optional[float]:
        """
        Fiyat etkisini hesaplar (son işlemlerdeki fiyat değişimi)

        Args:
            count: Kaç işlem?

        Returns:
            Fiyat değişimi % veya None
        """
        trades = self.get_trades(count)
        if len(trades) < 2:
            return None

        first_price = trades[0].price
        last_price = trades[-1].price

        if first_price == 0:
            return None

        return ((last_price - first_price) / first_price) * 100.0

    def clear(self) -> None:
        """Tüm işlemleri temizler"""
        self.trades.clear()

    def __len__(self) -> int:
        """İşlem sayısı"""
        return len(self.trades)

    def __getitem__(self, index: int) -> Trade:
        """Index ile işlem erişimi"""
        return self.trades[index]

    def __repr__(self) -> str:
        """String representation"""
        return f"TradeBook(symbol={self.symbol}, trades={len(self.trades)})"
