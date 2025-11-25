"""
WhaleData - Balina (büyük işlemler) takip yapısı
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır
"""

from typing import List, Dict, Optional, Any
from datetime import datetime


class WhaleTransaction:
    """
    Tek bir balina işlemi (büyük hacimli işlem)

    Attributes:
        timestamp: İşlem zamanı (Unix timestamp - ms)
        price: İşlem fiyatı
        quantity: İşlem miktarı
        notional: İşlem değeri (price * quantity)
        side: 'buy' veya 'sell'
        exchange: Borsa adı (opsiyonel)
        transaction_type: İşlem tipi (opsiyonel: 'market', 'limit', 'liquidation', vb.)
    """

    def __init__(
        self,
        timestamp: int,
        price: float,
        quantity: float,
        side: str,
        exchange: Optional[str] = None,
        transaction_type: Optional[str] = None
    ):
        """
        WhaleTransaction yapıcı metod

        Args:
            timestamp: Zaman damgası (Unix timestamp - ms)
            price: Fiyat
            quantity: Miktar
            side: 'buy' veya 'sell'
            exchange: Borsa adı
            transaction_type: İşlem tipi
        """
        self.timestamp = timestamp
        self.price = float(price)
        self.quantity = float(quantity)
        self.side = side.lower()
        self.exchange = exchange
        self.transaction_type = transaction_type

        if self.side not in ['buy', 'sell']:
            raise ValueError(f"Side 'buy' veya 'sell' olmalı, '{side}' geçersiz")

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
        """Alım işlemi mi?"""
        return self.side == 'buy'

    @property
    def is_sell(self) -> bool:
        """Satım işlemi mi?"""
        return self.side == 'sell'

    @property
    def signed_quantity(self) -> float:
        """
        İşaretli miktar (buy: +, sell: -)

        Returns:
            İşaretli miktar
        """
        return self.quantity if self.is_buy else -self.quantity

    @property
    def signed_notional(self) -> float:
        """
        İşaretli notional (buy: +, sell: -)

        Returns:
            İşaretli notional
        """
        return self.notional if self.is_buy else -self.notional

    def get_datetime(self) -> datetime:
        """Timestamp'i datetime'a çevirir"""
        return datetime.fromtimestamp(self.timestamp / 1000.0)

    def to_dict(self) -> Dict[str, Any]:
        """Dictionary'ye çevirir"""
        return {
            'timestamp': self.timestamp,
            'datetime': self.get_datetime().isoformat(),
            'price': self.price,
            'quantity': self.quantity,
            'notional': self.notional,
            'side': self.side,
            'exchange': self.exchange,
            'transaction_type': self.transaction_type
        }

    def __repr__(self) -> str:
        """String representation"""
        return (f"WhaleTransaction(price={self.price}, qty={self.quantity}, "
                f"notional={self.notional:.2f}, side={self.side})")


class WhaleData:
    """
    Balina işlemlerini takip eden yapı

    Attributes:
        symbol: Trading çifti
        whale_threshold: Balina eşiği (notional değer)
        transactions: Balina işlemleri listesi
    """

    def __init__(self, symbol: str, whale_threshold: float = 100000.0):
        """
        WhaleData yapıcı metod

        Args:
            symbol: Trading çifti
            whale_threshold: Minimum notional değer (varsayılan: $100,000)
        """
        self.symbol = symbol.upper()
        self.whale_threshold = whale_threshold
        self.transactions: List[WhaleTransaction] = []

    def add_transaction(
        self,
        timestamp: int,
        price: float,
        quantity: float,
        side: str,
        exchange: Optional[str] = None,
        transaction_type: Optional[str] = None,
        force_add: bool = False
    ) -> bool:
        """
        Yeni işlem ekler (eşiği geçiyorsa)

        Args:
            timestamp: Zaman damgası
            price: Fiyat
            quantity: Miktar
            side: 'buy' veya 'sell'
            exchange: Borsa adı
            transaction_type: İşlem tipi
            force_add: True ise eşik kontrolü yapma

        Returns:
            True eğer işlem eklendiyse
        """
        notional = price * quantity

        # Eşik kontrolü
        if not force_add and notional < self.whale_threshold:
            return False

        transaction = WhaleTransaction(
            timestamp, price, quantity, side, exchange, transaction_type
        )
        self.transactions.append(transaction)
        return True

    def get_transactions(self, count: Optional[int] = None) -> List[WhaleTransaction]:
        """
        Balina işlemlerini döndürür

        Args:
            count: Son kaç işlem? (None ise hepsi)

        Returns:
            İşlem listesi
        """
        if count is None:
            return self.transactions
        return self.transactions[-count:] if count <= len(self.transactions) else self.transactions

    def get_transactions_in_timerange(
        self,
        start_time: int,
        end_time: int
    ) -> List[WhaleTransaction]:
        """
        Belirli zaman aralığındaki işlemleri döndürür

        Args:
            start_time: Başlangıç zamanı (Unix timestamp - ms)
            end_time: Bitiş zamanı (Unix timestamp - ms)

        Returns:
            İşlem listesi
        """
        return [
            tx for tx in self.transactions
            if start_time <= tx.timestamp <= end_time
        ]

    def get_buy_transactions(self, count: Optional[int] = None) -> List[WhaleTransaction]:
        """
        Alım işlemlerini döndürür

        Args:
            count: Son kaç işlem?

        Returns:
            Alım işlemleri listesi
        """
        transactions = self.get_transactions(count)
        return [tx for tx in transactions if tx.is_buy]

    def get_sell_transactions(self, count: Optional[int] = None) -> List[WhaleTransaction]:
        """
        Satım işlemlerini döndürür

        Args:
            count: Son kaç işlem?

        Returns:
            Satım işlemleri listesi
        """
        transactions = self.get_transactions(count)
        return [tx for tx in transactions if tx.is_sell]

    def get_total_buy_volume(self, count: Optional[int] = None) -> float:
        """
        Toplam alım hacmini hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Alım hacmi
        """
        transactions = self.get_buy_transactions(count)
        return sum(tx.quantity for tx in transactions)

    def get_total_sell_volume(self, count: Optional[int] = None) -> float:
        """
        Toplam satım hacmini hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Satım hacmi
        """
        transactions = self.get_sell_transactions(count)
        return sum(tx.quantity for tx in transactions)

    def get_total_buy_notional(self, count: Optional[int] = None) -> float:
        """
        Toplam alım notional'ını hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Alım notional
        """
        transactions = self.get_buy_transactions(count)
        return sum(tx.notional for tx in transactions)

    def get_total_sell_notional(self, count: Optional[int] = None) -> float:
        """
        Toplam satım notional'ını hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Satım notional
        """
        transactions = self.get_sell_transactions(count)
        return sum(tx.notional for tx in transactions)

    def get_whale_delta(self, count: Optional[int] = None) -> float:
        """
        Balina delta hesaplar (buy_volume - sell_volume)

        Args:
            count: Son kaç işlem?

        Returns:
            Delta değeri
        """
        return self.get_total_buy_volume(count) - self.get_total_sell_volume(count)

    def get_whale_notional_delta(self, count: Optional[int] = None) -> float:
        """
        Balina notional delta hesaplar (buy_notional - sell_notional)

        Args:
            count: Son kaç işlem?

        Returns:
            Notional delta değeri
        """
        return self.get_total_buy_notional(count) - self.get_total_sell_notional(count)

    def get_whale_buy_sell_ratio(self, count: Optional[int] = None) -> Optional[float]:
        """
        Balina alım/satım oranını hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Buy/Sell ratio veya None
        """
        buy_vol = self.get_total_buy_volume(count)
        sell_vol = self.get_total_sell_volume(count)

        if sell_vol == 0:
            return None

        return buy_vol / sell_vol

    def get_whale_sentiment(self, count: Optional[int] = None) -> str:
        """
        Balina duyarlılığını değerlendirir

        Args:
            count: Son kaç işlem?

        Returns:
            'bullish', 'bearish' veya 'neutral'
        """
        delta = self.get_whale_delta(count)
        total_vol = self.get_total_buy_volume(count) + self.get_total_sell_volume(count)

        if total_vol == 0:
            return 'neutral'

        delta_percent = (delta / total_vol) * 100.0

        if delta_percent > 20:
            return 'bullish'
        elif delta_percent < -20:
            return 'bearish'
        else:
            return 'neutral'

    def get_largest_transaction(self, count: Optional[int] = None) -> Optional[WhaleTransaction]:
        """
        En büyük işlemi bulur (notional'a göre)

        Args:
            count: Son kaç işlem?

        Returns:
            En büyük işlem veya None
        """
        transactions = self.get_transactions(count)
        if not transactions:
            return None

        return max(transactions, key=lambda tx: tx.notional)

    def get_average_whale_size(self, count: Optional[int] = None) -> Optional[float]:
        """
        Ortalama balina işlem büyüklüğünü hesaplar

        Args:
            count: Son kaç işlem?

        Returns:
            Ortalama notional veya None
        """
        transactions = self.get_transactions(count)
        if not transactions:
            return None

        total_notional = sum(tx.notional for tx in transactions)
        return total_notional / len(transactions)

    def get_whale_frequency(self, time_window_ms: int = 3600000) -> float:
        """
        Balina işlem frekansını hesaplar (işlem/saat)

        Args:
            time_window_ms: Zaman penceresi (milisaniye, varsayılan: 1 saat)

        Returns:
            İşlem/saat
        """
        if not self.transactions or len(self.transactions) < 2:
            return 0.0

        last_tx = self.transactions[-1]
        cutoff_time = last_tx.timestamp - time_window_ms

        recent_transactions = [
            tx for tx in self.transactions
            if tx.timestamp >= cutoff_time
        ]

        if len(recent_transactions) < 2:
            return 0.0

        time_span_hours = time_window_ms / 3600000.0
        return len(recent_transactions) / time_span_hours

    def detect_whale_accumulation(
        self,
        time_window_ms: int = 3600000,
        threshold_ratio: float = 2.0
    ) -> bool:
        """
        Balina biriktirme (accumulation) tespiti
        Buy/Sell ratio > threshold ise True

        Args:
            time_window_ms: Zaman penceresi
            threshold_ratio: Eşik oranı

        Returns:
            True eğer birikim varsa
        """
        cutoff_time = int(datetime.now().timestamp() * 1000) - time_window_ms
        recent = [tx for tx in self.transactions if tx.timestamp >= cutoff_time]

        if not recent:
            return False

        buy_vol = sum(tx.quantity for tx in recent if tx.is_buy)
        sell_vol = sum(tx.quantity for tx in recent if tx.is_sell)

        if sell_vol == 0:
            return buy_vol > 0

        ratio = buy_vol / sell_vol
        return ratio > threshold_ratio

    def detect_whale_distribution(
        self,
        time_window_ms: int = 3600000,
        threshold_ratio: float = 2.0
    ) -> bool:
        """
        Balina dağıtma (distribution) tespiti
        Sell/Buy ratio > threshold ise True

        Args:
            time_window_ms: Zaman penceresi
            threshold_ratio: Eşik oranı

        Returns:
            True eğer dağıtım varsa
        """
        cutoff_time = int(datetime.now().timestamp() * 1000) - time_window_ms
        recent = [tx for tx in self.transactions if tx.timestamp >= cutoff_time]

        if not recent:
            return False

        buy_vol = sum(tx.quantity for tx in recent if tx.is_buy)
        sell_vol = sum(tx.quantity for tx in recent if tx.is_sell)

        if buy_vol == 0:
            return sell_vol > 0

        ratio = sell_vol / buy_vol
        return ratio > threshold_ratio

    def get_whale_impact_score(self, count: Optional[int] = None) -> float:
        """
        Balina etki skoru hesaplar (0-100)
        Yüksek frekans + Yüksek hacim = Yüksek etki

        Args:
            count: Son kaç işlem?

        Returns:
            Etki skoru (0-100)
        """
        transactions = self.get_transactions(count)
        if not transactions:
            return 0.0

        # Ortalama işlem büyüklüğü
        avg_size = self.get_average_whale_size(count)
        if avg_size is None:
            return 0.0

        # Frekans
        frequency = self.get_whale_frequency()

        # Skor = (avg_size / threshold) * frequency * 10
        # Normalize et 0-100 arasına
        raw_score = (avg_size / self.whale_threshold) * frequency * 10
        return min(raw_score, 100.0)

    def clear(self) -> None:
        """Tüm işlemleri temizler"""
        self.transactions.clear()

    def __len__(self) -> int:
        """İşlem sayısı"""
        return len(self.transactions)

    def __getitem__(self, index: int) -> WhaleTransaction:
        """Index ile işlem erişimi"""
        return self.transactions[index]

    def __repr__(self) -> str:
        """String representation"""
        return (f"WhaleData(symbol={self.symbol}, threshold={self.whale_threshold}, "
                f"transactions={len(self.transactions)})")
