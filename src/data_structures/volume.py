"""
Volume - Hacim analizi yapıları
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır
"""

from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime


class VolumeData:
    """
    Tek bir zaman dilimi için hacim verisi

    Attributes:
        timestamp: Zaman damgası
        volume: Toplam hacim
        buy_volume: Alım hacmi
        sell_volume: Satım hacmi
        price: İlgili fiyat (varsa)
    """

    def __init__(
        self,
        timestamp: int,
        volume: float,
        buy_volume: Optional[float] = None,
        sell_volume: Optional[float] = None,
        price: Optional[float] = None
    ):
        """
        VolumeData yapıcı metod

        Args:
            timestamp: Zaman damgası (Unix timestamp - ms)
            volume: Toplam hacim
            buy_volume: Alım hacmi (opsiyonel)
            sell_volume: Satım hacmi (opsiyonel)
            price: Fiyat (opsiyonel)
        """
        self.timestamp = timestamp
        self.volume = float(volume)
        self.buy_volume = float(buy_volume) if buy_volume is not None else None
        self.sell_volume = float(sell_volume) if sell_volume is not None else None
        self.price = float(price) if price is not None else None

    @property
    def delta(self) -> Optional[float]:
        """
        Hacim deltası (buy - sell)

        Returns:
            Delta veya None
        """
        if self.buy_volume is not None and self.sell_volume is not None:
            return self.buy_volume - self.sell_volume
        return None

    @property
    def buy_ratio(self) -> Optional[float]:
        """
        Alım oranı (0-1 arası)

        Returns:
            Buy ratio veya None
        """
        if self.volume == 0:
            return None
        if self.buy_volume is not None:
            return self.buy_volume / self.volume
        return None

    @property
    def sell_ratio(self) -> Optional[float]:
        """
        Satım oranı (0-1 arası)

        Returns:
            Sell ratio veya None
        """
        if self.volume == 0:
            return None
        if self.sell_volume is not None:
            return self.sell_volume / self.volume
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Dictionary'ye çevirir"""
        return {
            'timestamp': self.timestamp,
            'volume': self.volume,
            'buy_volume': self.buy_volume,
            'sell_volume': self.sell_volume,
            'price': self.price,
            'delta': self.delta,
            'buy_ratio': self.buy_ratio,
            'sell_ratio': self.sell_ratio
        }

    def __repr__(self) -> str:
        """String representation"""
        return f"VolumeData(volume={self.volume}, delta={self.delta})"


class VolumeAnalysis:
    """
    Hacim analizi ve volume profile

    Attributes:
        symbol: Trading çifti
        volume_data: Hacim verileri listesi
    """

    def __init__(self, symbol: str):
        """
        VolumeAnalysis yapıcı metod

        Args:
            symbol: Trading çifti
        """
        self.symbol = symbol.upper()
        self.volume_data: List[VolumeData] = []

    def add_volume(
        self,
        timestamp: int,
        volume: float,
        buy_volume: Optional[float] = None,
        sell_volume: Optional[float] = None,
        price: Optional[float] = None
    ) -> None:
        """
        Yeni hacim verisi ekler

        Args:
            timestamp: Zaman damgası
            volume: Toplam hacim
            buy_volume: Alım hacmi
            sell_volume: Satım hacmi
            price: Fiyat
        """
        vol_data = VolumeData(timestamp, volume, buy_volume, sell_volume, price)
        self.volume_data.append(vol_data)

    def get_volume_data(self, count: Optional[int] = None) -> List[VolumeData]:
        """
        Hacim verilerini döndürür

        Args:
            count: Son kaç veri?

        Returns:
            Hacim verileri listesi
        """
        if count is None:
            return self.volume_data
        return self.volume_data[-count:] if count <= len(self.volume_data) else self.volume_data

    def get_total_volume(self, count: Optional[int] = None) -> float:
        """
        Toplam hacmi hesaplar

        Args:
            count: Son kaç veri?

        Returns:
            Toplam hacim
        """
        data = self.get_volume_data(count)
        return sum(v.volume for v in data)

    def get_average_volume(self, count: Optional[int] = None) -> Optional[float]:
        """
        Ortalama hacmi hesaplar

        Args:
            count: Son kaç veri?

        Returns:
            Ortalama hacim veya None
        """
        data = self.get_volume_data(count)
        if not data:
            return None

        return sum(v.volume for v in data) / len(data)

    def get_volume_std_dev(self, count: Optional[int] = None) -> Optional[float]:
        """
        Hacim standart sapmasını hesaplar

        Args:
            count: Son kaç veri?

        Returns:
            Standart sapma veya None
        """
        from ..math_utils.statistics import std_dev

        data = self.get_volume_data(count)
        if not data:
            return None

        volumes = [v.volume for v in data]
        return std_dev(volumes)

    def get_volume_spike_threshold(
        self,
        multiplier: float = 2.0,
        count: Optional[int] = None
    ) -> Optional[float]:
        """
        Hacim spike eşiğini hesaplar
        Threshold = Average + (StdDev * multiplier)

        Args:
            multiplier: Çarpan
            count: Son kaç veri?

        Returns:
            Eşik değeri veya None
        """
        avg = self.get_average_volume(count)
        std = self.get_volume_std_dev(count)

        if avg is None or std is None:
            return None

        return avg + (std * multiplier)

    def detect_volume_spikes(
        self,
        multiplier: float = 2.0,
        count: Optional[int] = None
    ) -> List[VolumeData]:
        """
        Hacim spike'larını tespit eder

        Args:
            multiplier: Eşik çarpanı
            count: Son kaç veri?

        Returns:
            Spike'lı hacim verileri listesi
        """
        threshold = self.get_volume_spike_threshold(multiplier, count)
        if threshold is None:
            return []

        data = self.get_volume_data(count)
        return [v for v in data if v.volume > threshold]

    def get_cumulative_delta(self, count: Optional[int] = None) -> List[float]:
        """
        Kümülatif delta hesaplar (CVD benzeri)

        Args:
            count: Son kaç veri?

        Returns:
            CVD değerleri listesi
        """
        data = self.get_volume_data(count)
        if not data:
            return []

        cvd = []
        cumulative = 0.0

        for vol in data:
            if vol.delta is not None:
                cumulative += vol.delta
            cvd.append(cumulative)

        return cvd

    def calculate_volume_profile(
        self,
        price_levels: int = 50,
        count: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Volume Profile hesaplar (fiyat seviyelerine göre hacim dağılımı)

        Args:
            price_levels: Kaç fiyat seviyesi?
            count: Son kaç veri?

        Returns:
            Volume profile listesi [{'price': ..., 'volume': ..., 'buy_volume': ..., 'sell_volume': ...}]
        """
        data = self.get_volume_data(count)

        # Sadece fiyat bilgisi olanları al
        data_with_price = [v for v in data if v.price is not None]

        if not data_with_price:
            return []

        # Fiyat aralığını bul
        prices = [v.price for v in data_with_price]
        min_price = min(prices)
        max_price = max(prices)

        if min_price == max_price:
            return []

        # Fiyat seviyelerini oluştur
        price_step = (max_price - min_price) / price_levels
        profile = []

        for i in range(price_levels):
            level_min = min_price + (i * price_step)
            level_max = level_min + price_step

            # Bu seviyedeki hacimleri topla
            level_volume = 0.0
            level_buy_volume = 0.0
            level_sell_volume = 0.0

            for vol in data_with_price:
                if level_min <= vol.price < level_max:
                    level_volume += vol.volume
                    if vol.buy_volume is not None:
                        level_buy_volume += vol.buy_volume
                    if vol.sell_volume is not None:
                        level_sell_volume += vol.sell_volume

            profile.append({
                'price_min': level_min,
                'price_max': level_max,
                'price_mid': (level_min + level_max) / 2,
                'volume': level_volume,
                'buy_volume': level_buy_volume,
                'sell_volume': level_sell_volume,
                'delta': level_buy_volume - level_sell_volume
            })

        return profile

    def get_poc(self, count: Optional[int] = None) -> Optional[float]:
        """
        Point of Control (POC) - En yüksek hacimli fiyat seviyesi

        Args:
            count: Son kaç veri?

        Returns:
            POC fiyatı veya None
        """
        profile = self.calculate_volume_profile(count=count)
        if not profile:
            return None

        max_volume = max(level['volume'] for level in profile)
        poc_level = next(level for level in profile if level['volume'] == max_volume)

        return poc_level['price_mid']

    def get_value_area(
        self,
        value_area_percent: float = 70.0,
        count: Optional[int] = None
    ) -> Optional[Tuple[float, float]]:
        """
        Value Area hesaplar (hacmin %70'inin olduğu fiyat aralığı)

        Args:
            value_area_percent: Value area yüzdesi
            count: Son kaç veri?

        Returns:
            (VAL, VAH) tuple'ı veya None
        """
        profile = self.calculate_volume_profile(count=count)
        if not profile:
            return None

        # POC'u bul
        poc_level = max(profile, key=lambda x: x['volume'])
        poc_index = profile.index(poc_level)

        # Toplam hacim
        total_volume = sum(level['volume'] for level in profile)
        target_volume = total_volume * (value_area_percent / 100.0)

        # POC'tan başlayarak her iki yöne genişlet
        va_volume = poc_level['volume']
        lower_index = poc_index
        upper_index = poc_index

        while va_volume < target_volume:
            # Alt ve üst seviyeyi kontrol et
            can_go_lower = lower_index > 0
            can_go_upper = upper_index < len(profile) - 1

            if not can_go_lower and not can_go_upper:
                break

            lower_vol = profile[lower_index - 1]['volume'] if can_go_lower else 0
            upper_vol = profile[upper_index + 1]['volume'] if can_go_upper else 0

            # Daha yüksek hacimli tarafa git
            if lower_vol > upper_vol and can_go_lower:
                lower_index -= 1
                va_volume += lower_vol
            elif can_go_upper:
                upper_index += 1
                va_volume += upper_vol
            elif can_go_lower:
                lower_index -= 1
                va_volume += lower_vol
            else:
                break

        val = profile[lower_index]['price_min']  # Value Area Low
        vah = profile[upper_index]['price_max']  # Value Area High

        return (val, vah)

    def clear(self) -> None:
        """Tüm hacim verilerini temizler"""
        self.volume_data.clear()

    def __len__(self) -> int:
        """Veri sayısı"""
        return len(self.volume_data)

    def __repr__(self) -> str:
        """String representation"""
        return f"VolumeAnalysis(symbol={self.symbol}, data_points={len(self.volume_data)})"
