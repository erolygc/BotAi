"""
OrderBook - Emir defteri (Bid/Ask) yapısı
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır
"""

from typing import List, Dict, Tuple, Optional, Any
from datetime import datetime


class OrderBookLevel:
    """
    Tek bir emir defteri seviyesi (fiyat-miktar çifti)

    Attributes:
        price: Fiyat seviyesi
        quantity: Bu fiyattaki toplam miktar
        orders: Bu seviyedeki sipariş sayısı (opsiyonel)
    """

    def __init__(self, price: float, quantity: float, orders: Optional[int] = None):
        """
        OrderBookLevel yapıcı metod

        Args:
            price: Fiyat
            quantity: Miktar
            orders: Sipariş sayısı (opsiyonel)
        """
        self.price = float(price)
        self.quantity = float(quantity)
        self.orders = orders

    @property
    def notional(self) -> float:
        """
        Bu seviyenin notional değeri (fiyat * miktar)

        Returns:
            Notional değer
        """
        return self.price * self.quantity

    def to_dict(self) -> Dict[str, Any]:
        """Dictionary'ye çevirir"""
        return {
            'price': self.price,
            'quantity': self.quantity,
            'orders': self.orders,
            'notional': self.notional
        }

    def __repr__(self) -> str:
        """String representation"""
        return f"OrderBookLevel(price={self.price}, qty={self.quantity})"


class OrderBook:
    """
    Emir defteri - Bid/Ask seviyeleri

    Attributes:
        symbol: Trading çifti
        timestamp: Son güncelleme zamanı
        bids: Alış emirleri (fiyat azalan sırada)
        asks: Satış emirleri (fiyat artan sırada)
    """

    def __init__(self, symbol: str, timestamp: Optional[int] = None):
        """
        OrderBook yapıcı metod

        Args:
            symbol: Trading çifti
            timestamp: Güncelleme zamanı (None ise şimdiki zaman)
        """
        self.symbol = symbol.upper()
        self.timestamp = timestamp if timestamp else int(datetime.now().timestamp() * 1000)
        self.bids: List[OrderBookLevel] = []  # Fiyat azalan sırada
        self.asks: List[OrderBookLevel] = []  # Fiyat artan sırada

    def update_bids(self, bids: List[Tuple[float, float]]) -> None:
        """
        Alış emirlerini günceller

        Args:
            bids: [(fiyat, miktar), ...] listesi
        """
        self.bids = [OrderBookLevel(price, qty) for price, qty in bids]
        # Fiyata göre azalan sırada sırala
        self.bids.sort(key=lambda x: x.price, reverse=True)
        self.timestamp = int(datetime.now().timestamp() * 1000)

    def update_asks(self, asks: List[Tuple[float, float]]) -> None:
        """
        Satış emirlerini günceller

        Args:
            asks: [(fiyat, miktar), ...] listesi
        """
        self.asks = [OrderBookLevel(price, qty) for price, qty in asks]
        # Fiyata göre artan sırada sırala
        self.asks.sort(key=lambda x: x.price)
        self.timestamp = int(datetime.now().timestamp() * 1000)

    def update(
        self,
        bids: List[Tuple[float, float]],
        asks: List[Tuple[float, float]],
        timestamp: Optional[int] = None
    ) -> None:
        """
        Hem bid hem ask'leri günceller

        Args:
            bids: Alış emirleri
            asks: Satış emirleri
            timestamp: Güncelleme zamanı
        """
        self.update_bids(bids)
        self.update_asks(asks)
        if timestamp:
            self.timestamp = timestamp

    def get_best_bid(self) -> Optional[OrderBookLevel]:
        """
        En iyi alış fiyatını (en yüksek bid) döndürür

        Returns:
            En iyi bid veya None
        """
        return self.bids[0] if self.bids else None

    def get_best_ask(self) -> Optional[OrderBookLevel]:
        """
        En iyi satış fiyatını (en düşük ask) döndürür

        Returns:
            En iyi ask veya None
        """
        return self.asks[0] if self.asks else None

    def get_spread(self) -> Optional[float]:
        """
        Spread (ask - bid) hesaplar

        Returns:
            Spread değeri veya None
        """
        best_bid = self.get_best_bid()
        best_ask = self.get_best_ask()

        if best_bid and best_ask:
            return best_ask.price - best_bid.price
        return None

    def get_spread_percent(self) -> Optional[float]:
        """
        Spread yüzdesi hesaplar

        Returns:
            Spread % veya None
        """
        spread = self.get_spread()
        best_bid = self.get_best_bid()

        if spread and best_bid and best_bid.price != 0:
            return (spread / best_bid.price) * 100.0
        return None

    def get_mid_price(self) -> Optional[float]:
        """
        Orta fiyat hesaplar (bid + ask) / 2

        Returns:
            Orta fiyat veya None
        """
        best_bid = self.get_best_bid()
        best_ask = self.get_best_ask()

        if best_bid and best_ask:
            return (best_bid.price + best_ask.price) / 2.0
        return None

    def get_weighted_mid_price(self) -> Optional[float]:
        """
        Ağırlıklı orta fiyat (miktarlara göre)
        Formula: (bid_price * ask_qty + ask_price * bid_qty) / (bid_qty + ask_qty)

        Returns:
            Ağırlıklı orta fiyat veya None
        """
        best_bid = self.get_best_bid()
        best_ask = self.get_best_ask()

        if best_bid and best_ask:
            total_qty = best_bid.quantity + best_ask.quantity
            if total_qty == 0:
                return self.get_mid_price()

            weighted = (best_bid.price * best_ask.quantity +
                       best_ask.price * best_bid.quantity) / total_qty
            return weighted
        return None

    def get_bid_depth(self, depth: int = 10) -> List[OrderBookLevel]:
        """
        Belirli derinlikte bid seviyelerini döndürür

        Args:
            depth: Kaç seviye?

        Returns:
            Bid seviyeleri listesi
        """
        return self.bids[:depth]

    def get_ask_depth(self, depth: int = 10) -> List[OrderBookLevel]:
        """
        Belirli derinlikte ask seviyelerini döndürür

        Args:
            depth: Kaç seviye?

        Returns:
            Ask seviyeleri listesi
        """
        return self.asks[:depth]

    def get_bid_volume(self, depth: Optional[int] = None) -> float:
        """
        Toplam bid hacmini hesaplar

        Args:
            depth: Kaç seviye? (None ise hepsi)

        Returns:
            Toplam bid hacmi
        """
        levels = self.get_bid_depth(depth) if depth else self.bids
        return sum(level.quantity for level in levels)

    def get_ask_volume(self, depth: Optional[int] = None) -> float:
        """
        Toplam ask hacmini hesaplar

        Args:
            depth: Kaç seviye? (None ise hepsi)

        Returns:
            Toplam ask hacmi
        """
        levels = self.get_ask_depth(depth) if depth else self.asks
        return sum(level.quantity for level in levels)

    def get_bid_notional(self, depth: Optional[int] = None) -> float:
        """
        Toplam bid notional değerini hesaplar

        Args:
            depth: Kaç seviye?

        Returns:
            Toplam bid notional
        """
        levels = self.get_bid_depth(depth) if depth else self.bids
        return sum(level.notional for level in levels)

    def get_ask_notional(self, depth: Optional[int] = None) -> float:
        """
        Toplam ask notional değerini hesaplar

        Args:
            depth: Kaç seviye?

        Returns:
            Toplam ask notional
        """
        levels = self.get_ask_depth(depth) if depth else self.asks
        return sum(level.notional for level in levels)

    def get_volume_imbalance(self, depth: int = 10) -> float:
        """
        Hacim dengesizliğini hesaplar
        Formula: (bid_volume - ask_volume) / (bid_volume + ask_volume)

        Pozitif: Alıcı baskısı
        Negatif: Satıcı baskısı

        Args:
            depth: Kaç seviye?

        Returns:
            İmbalance değeri (-1 ile 1 arası)
        """
        bid_vol = self.get_bid_volume(depth)
        ask_vol = self.get_ask_volume(depth)

        total = bid_vol + ask_vol
        if total == 0:
            return 0.0

        return (bid_vol - ask_vol) / total

    def get_buy_pressure(self, depth: int = 10) -> float:
        """
        Alıcı baskısı yüzdesi (0-100)

        Args:
            depth: Kaç seviye?

        Returns:
            Alıcı baskısı %
        """
        imbalance = self.get_volume_imbalance(depth)
        return ((imbalance + 1) / 2) * 100.0

    def get_sell_pressure(self, depth: int = 10) -> float:
        """
        Satıcı baskısı yüzdesi (0-100)

        Args:
            depth: Kaç seviye?

        Returns:
            Satıcı baskısı %
        """
        return 100.0 - self.get_buy_pressure(depth)

    def get_liquidity_score(self, depth: int = 10) -> float:
        """
        Likidite skoru hesaplar (yüksek = iyi likidite)
        Spread küçük + Hacim yüksek = İyi likidite

        Args:
            depth: Kaç seviye?

        Returns:
            Likidite skoru
        """
        spread_percent = self.get_spread_percent()
        if spread_percent is None or spread_percent == 0:
            return 0.0

        total_volume = self.get_bid_volume(depth) + self.get_ask_volume(depth)

        # Spread küçükse + hacim büyükse = yüksek skor
        # Score = Volume / Spread%
        return total_volume / spread_percent

    def find_price_level_bid(self, target_price: float) -> Optional[OrderBookLevel]:
        """
        Belirli bir fiyat seviyesindeki bid'i bulur

        Args:
            target_price: Hedef fiyat

        Returns:
            OrderBookLevel veya None
        """
        for bid in self.bids:
            if abs(bid.price - target_price) < 1e-8:  # Float karşılaştırması
                return bid
        return None

    def find_price_level_ask(self, target_price: float) -> Optional[OrderBookLevel]:
        """
        Belirli bir fiyat seviyesindeki ask'i bulur

        Args:
            target_price: Hedef fiyat

        Returns:
            OrderBookLevel veya None
        """
        for ask in self.asks:
            if abs(ask.price - target_price) < 1e-8:
                return ask
        return None

    def calculate_slippage(self, quantity: float, side: str = 'buy') -> Optional[Dict[str, Any]]:
        """
        Belirli miktardaki bir işlemin slippage'ini hesaplar

        Args:
            quantity: İşlem miktarı
            side: 'buy' veya 'sell'

        Returns:
            Slippage bilgileri dictionary'si
        """
        levels = self.asks if side == 'buy' else self.bids

        if not levels:
            return None

        remaining_qty = quantity
        total_cost = 0.0
        filled_qty = 0.0
        levels_used = 0

        for level in levels:
            if remaining_qty <= 0:
                break

            fill_qty = min(remaining_qty, level.quantity)
            total_cost += fill_qty * level.price
            filled_qty += fill_qty
            remaining_qty -= fill_qty
            levels_used += 1

        if filled_qty == 0:
            return None

        average_price = total_cost / filled_qty
        best_price = levels[0].price
        slippage = average_price - best_price if side == 'buy' else best_price - average_price
        slippage_percent = (slippage / best_price) * 100.0 if best_price != 0 else 0.0

        return {
            'requested_qty': quantity,
            'filled_qty': filled_qty,
            'unfilled_qty': remaining_qty,
            'average_price': average_price,
            'best_price': best_price,
            'slippage': slippage,
            'slippage_percent': slippage_percent,
            'levels_used': levels_used,
            'total_cost': total_cost
        }

    def to_dict(self, depth: int = 20) -> Dict[str, Any]:
        """
        OrderBook'u dictionary'ye çevirir

        Args:
            depth: Kaç seviye dahil edilsin?

        Returns:
            OrderBook dictionary'si
        """
        return {
            'symbol': self.symbol,
            'timestamp': self.timestamp,
            'bids': [bid.to_dict() for bid in self.get_bid_depth(depth)],
            'asks': [ask.to_dict() for ask in self.get_ask_depth(depth)],
            'best_bid': self.get_best_bid().price if self.get_best_bid() else None,
            'best_ask': self.get_best_ask().price if self.get_best_ask() else None,
            'spread': self.get_spread(),
            'spread_percent': self.get_spread_percent(),
            'mid_price': self.get_mid_price(),
            'buy_pressure': self.get_buy_pressure(),
            'sell_pressure': self.get_sell_pressure()
        }

    def clear(self) -> None:
        """OrderBook'u temizler"""
        self.bids.clear()
        self.asks.clear()

    def __repr__(self) -> str:
        """String representation"""
        return (f"OrderBook(symbol={self.symbol}, "
                f"bids={len(self.bids)}, asks={len(self.asks)})")
