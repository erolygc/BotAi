"""
CoinSymbol - Kripto para sembol bilgileri ve metadata
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır
"""

from typing import Optional, Dict, Any
from datetime import datetime


class CoinSymbol:
    """
    Kripto para çifti için sembol bilgileri ve metadata

    Attributes:
        symbol: Trading çifti (örn: BTCUSDT, ETHUSDT)
        base_asset: Ana varlık (örn: BTC, ETH)
        quote_asset: Karşılık varlık (örn: USDT, BUSD)
        status: Trading durumu (TRADING, HALT, vb.)

        # Fiyat hassasiyeti
        price_precision: Fiyat ondalık hassasiyeti
        quantity_precision: Miktar ondalık hassasiyeti
        tick_size: Minimum fiyat adımı
        step_size: Minimum miktar adımı

        # Limitler
        min_price: Minimum sipariş fiyatı
        max_price: Maksimum sipariş fiyatı
        min_qty: Minimum sipariş miktarı
        max_qty: Maksimum sipariş miktarı
        min_notional: Minimum işlem değeri (fiyat * miktar)

        # Komisyonlar
        maker_commission: Maker komisyon oranı (%)
        taker_commission: Taker komisyon oranı (%)

        # Metadata
        is_spot: Spot trading mi?
        is_margin: Margin trading mi?
        is_futures: Futures trading mi?
        leverage: Maksimum kaldıraç (futures için)

        created_at: Oluşturulma zamanı
        updated_at: Son güncellenme zamanı
    """

    def __init__(
        self,
        symbol: str,
        base_asset: str,
        quote_asset: str,
        status: str = "TRADING",
        price_precision: int = 8,
        quantity_precision: int = 8,
        tick_size: float = 0.01,
        step_size: float = 0.001,
        min_price: float = 0.01,
        max_price: float = 1000000.0,
        min_qty: float = 0.001,
        max_qty: float = 9000000.0,
        min_notional: float = 10.0,
        maker_commission: float = 0.1,
        taker_commission: float = 0.1,
        is_spot: bool = True,
        is_margin: bool = False,
        is_futures: bool = False,
        leverage: int = 1
    ):
        """
        CoinSymbol yapıcı metod

        Args:
            symbol: Trading çifti sembolü
            base_asset: Ana varlık
            quote_asset: Karşılık varlık
            (diğer parametreler için yukarıdaki açıklamalara bakın)
        """
        self.symbol = symbol.upper()
        self.base_asset = base_asset.upper()
        self.quote_asset = quote_asset.upper()
        self.status = status

        # Hassasiyet
        self.price_precision = price_precision
        self.quantity_precision = quantity_precision
        self.tick_size = tick_size
        self.step_size = step_size

        # Limitler
        self.min_price = min_price
        self.max_price = max_price
        self.min_qty = min_qty
        self.max_qty = max_qty
        self.min_notional = min_notional

        # Komisyonlar
        self.maker_commission = maker_commission
        self.taker_commission = taker_commission

        # Metadata
        self.is_spot = is_spot
        self.is_margin = is_margin
        self.is_futures = is_futures
        self.leverage = leverage

        # Zaman damgaları
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def round_price(self, price: float) -> float:
        """
        Fiyatı tick_size'a göre yuvarlar

        Args:
            price: Ham fiyat

        Returns:
            Yuvarlanmış fiyat
        """
        if self.tick_size == 0:
            return price

        return round(price / self.tick_size) * self.tick_size

    def round_quantity(self, quantity: float) -> float:
        """
        Miktarı step_size'a göre yuvarlar

        Args:
            quantity: Ham miktar

        Returns:
            Yuvarlanmış miktar
        """
        if self.step_size == 0:
            return quantity

        return round(quantity / self.step_size) * self.step_size

    def validate_price(self, price: float) -> bool:
        """
        Fiyatın geçerli aralıkta olup olmadığını kontrol eder

        Args:
            price: Kontrol edilecek fiyat

        Returns:
            True eğer geçerliyse
        """
        return self.min_price <= price <= self.max_price

    def validate_quantity(self, quantity: float) -> bool:
        """
        Miktarın geçerli aralıkta olup olmadığını kontrol eder

        Args:
            quantity: Kontrol edilecek miktar

        Returns:
            True eğer geçerliyse
        """
        return self.min_qty <= quantity <= self.max_qty

    def validate_notional(self, price: float, quantity: float) -> bool:
        """
        İşlem değerinin minimum notional'ı karşılayıp karşılamadığını kontrol eder

        Args:
            price: Fiyat
            quantity: Miktar

        Returns:
            True eğer geçerliyse
        """
        notional = price * quantity
        return notional >= self.min_notional

    def validate_order(self, price: float, quantity: float) -> tuple[bool, Optional[str]]:
        """
        Siparişin tüm kriterlere uygun olup olmadığını kontrol eder

        Args:
            price: Sipariş fiyatı
            quantity: Sipariş miktarı

        Returns:
            (geçerli_mi, hata_mesajı) tuple'ı
        """
        if not self.validate_price(price):
            return False, f"Fiyat {self.min_price} - {self.max_price} aralığında olmalı"

        if not self.validate_quantity(quantity):
            return False, f"Miktar {self.min_qty} - {self.max_qty} aralığında olmalı"

        if not self.validate_notional(price, quantity):
            return False, f"İşlem değeri minimum {self.min_notional} olmalı"

        return True, None

    def calculate_commission(self, price: float, quantity: float, is_maker: bool = True) -> float:
        """
        İşlem komisyonunu hesaplar

        Args:
            price: İşlem fiyatı
            quantity: İşlem miktarı
            is_maker: Maker mı taker mı?

        Returns:
            Komisyon miktarı (quote asset cinsinden)
        """
        notional = price * quantity
        commission_rate = self.maker_commission if is_maker else self.taker_commission
        return notional * (commission_rate / 100.0)

    def format_price(self, price: float) -> str:
        """
        Fiyatı hassasiyete göre formatlar

        Args:
            price: Formatlanacak fiyat

        Returns:
            Formatlanmış fiyat string'i
        """
        return f"{price:.{self.price_precision}f}"

    def format_quantity(self, quantity: float) -> str:
        """
        Miktarı hassasiyete göre formatlar

        Args:
            quantity: Formatlanacak miktar

        Returns:
            Formatlanmış miktar string'i
        """
        return f"{quantity:.{self.quantity_precision}f}"

    def is_trading(self) -> bool:
        """
        Sembolün aktif olarak işlem görüp görmediğini kontrol eder

        Returns:
            True eğer işlem görüyorsa
        """
        return self.status == "TRADING"

    def update_info(self, **kwargs) -> None:
        """
        Sembol bilgilerini günceller

        Args:
            **kwargs: Güncellenecek alanlar
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

        self.updated_at = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """
        Sembol bilgilerini dictionary'ye çevirir

        Returns:
            Sembol bilgileri dictionary'si
        """
        return {
            'symbol': self.symbol,
            'base_asset': self.base_asset,
            'quote_asset': self.quote_asset,
            'status': self.status,
            'price_precision': self.price_precision,
            'quantity_precision': self.quantity_precision,
            'tick_size': self.tick_size,
            'step_size': self.step_size,
            'min_price': self.min_price,
            'max_price': self.max_price,
            'min_qty': self.min_qty,
            'max_qty': self.max_qty,
            'min_notional': self.min_notional,
            'maker_commission': self.maker_commission,
            'taker_commission': self.taker_commission,
            'is_spot': self.is_spot,
            'is_margin': self.is_margin,
            'is_futures': self.is_futures,
            'leverage': self.leverage,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

    def __repr__(self) -> str:
        """String representation"""
        return (f"CoinSymbol(symbol={self.symbol}, "
                f"base={self.base_asset}, quote={self.quote_asset}, "
                f"status={self.status})")

    def __str__(self) -> str:
        """User-friendly string"""
        return f"{self.symbol} ({self.base_asset}/{self.quote_asset})"
