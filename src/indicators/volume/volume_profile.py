"""
Volume Profile - Hacim Profili
Sıfırdan kodlanmış, hiçbir hazır kütüphane kullanılmamıştır

Volume Profile: Fiyat seviyelerine göre hacim dağılımı
- POC (Point of Control): En yüksek hacimli fiyat seviyesi
- VAH (Value Area High): Hacmin %70'inin olduğu üst seviye
- VAL (Value Area Low): Hacmin %70'inin olduğu alt seviye
"""

from typing import List, Dict, Tuple, Optional


class VolumeProfile:
    """
    Volume Profile (Hacim Profili)

    Fiyat seviyelerine göre hacim dağılımını analiz eder.
    - POC: En yüksek hacimli fiyat (destek/direnç)
    - Value Area: Hacmin %70'inin olduğu fiyat aralığı
    - HVN (High Volume Node): Yüksek hacimli bölgeler
    - LVN (Low Volume Node): Düşük hacimli bölgeler
    """

    def __init__(self, price_levels: int = 50):
        """
        Volume Profile yapıcı metod

        Args:
            price_levels: Kaç fiyat seviyesine bölünecek (varsayılan: 50)
        """
        self.price_levels = price_levels

    def calculate(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> List[Dict[str, float]]:
        """
        Volume Profile hesaplar

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            Volume profile listesi [{'price_min': ..., 'price_max': ..., 'volume': ...}]
        """
        if not highs or len(highs) != len(lows) or len(highs) != len(closes) or len(highs) != len(volumes):
            return []

        # Fiyat aralığını bul
        all_prices = highs + lows
        min_price = min(all_prices)
        max_price = max(all_prices)

        if min_price == max_price:
            return []

        # Fiyat seviyelerini oluştur
        price_step = (max_price - min_price) / self.price_levels
        profile = []

        for i in range(self.price_levels):
            level_min = min_price + (i * price_step)
            level_max = level_min + price_step

            # Bu seviyedeki hacimleri topla
            level_volume = 0.0

            for j in range(len(highs)):
                # Mumun fiyat aralığı bu seviyeyi kesiyor mu?
                candle_min = lows[j]
                candle_max = highs[j]

                # Kesişim kontrolü
                if candle_max >= level_min and candle_min <= level_max:
                    # Hacmi ekle (mumun bu seviyedeki oranına göre)
                    overlap_min = max(candle_min, level_min)
                    overlap_max = min(candle_max, level_max)
                    overlap_range = overlap_max - overlap_min
                    candle_range = candle_max - candle_min

                    if candle_range > 0:
                        ratio = overlap_range / candle_range
                        level_volume += volumes[j] * ratio
                    else:
                        # Doji mumu, tüm hacmi ekle
                        level_volume += volumes[j]

            profile.append({
                'price_min': level_min,
                'price_max': level_max,
                'price_mid': (level_min + level_max) / 2,
                'volume': level_volume
            })

        return profile

    def get_poc(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float]
    ) -> Optional[float]:
        """
        Point of Control (POC) - En yüksek hacimli fiyat seviyesi

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler

        Returns:
            POC fiyatı veya None
        """
        profile = self.calculate(highs, lows, closes, volumes)

        if not profile:
            return None

        max_volume = max(level['volume'] for level in profile)
        poc_level = next(level for level in profile if level['volume'] == max_volume)

        return poc_level['price_mid']

    def get_value_area(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        value_area_percent: float = 70.0
    ) -> Optional[Tuple[float, float]]:
        """
        Value Area hesaplar (hacmin %70'inin olduğu fiyat aralığı)

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            value_area_percent: Value area yüzdesi (varsayılan: 70)

        Returns:
            (VAL, VAH) tuple'ı veya None
        """
        profile = self.calculate(highs, lows, closes, volumes)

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

    def get_hvn_lvn(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        hvn_threshold: float = 75.0,
        lvn_threshold: float = 25.0
    ) -> Dict[str, List[float]]:
        """
        High Volume Nodes (HVN) ve Low Volume Nodes (LVN) tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            hvn_threshold: HVN eşiği (percentile)
            lvn_threshold: LVN eşiği (percentile)

        Returns:
            {'hvn': [...], 'lvn': [...]} fiyat seviyeleri
        """
        from ...math_utils.statistics import percentile

        profile = self.calculate(highs, lows, closes, volumes)

        if not profile:
            return {'hvn': [], 'lvn': []}

        volumes_list = [level['volume'] for level in profile]

        hvn_cutoff = percentile(volumes_list, hvn_threshold)
        lvn_cutoff = percentile(volumes_list, lvn_threshold)

        hvn_levels = []
        lvn_levels = []

        for level in profile:
            if level['volume'] >= hvn_cutoff:
                hvn_levels.append(level['price_mid'])
            elif level['volume'] <= lvn_cutoff:
                lvn_levels.append(level['price_mid'])

        return {
            'hvn': hvn_levels,
            'lvn': lvn_levels
        }

    def get_support_resistance(
        self,
        highs: List[float],
        lows: List[float],
        closes: List[float],
        volumes: List[float],
        num_levels: int = 3
    ) -> Dict[str, List[float]]:
        """
        Hacim bazlı destek/direnç seviyeleri tespit eder

        Args:
            highs: High fiyatları
            lows: Low fiyatları
            closes: Close fiyatları
            volumes: Hacimler
            num_levels: Kaç seviye?

        Returns:
            {'support': [...], 'resistance': [...]}
        """
        profile = self.calculate(highs, lows, closes, volumes)

        if not profile or not closes:
            return {'support': [], 'resistance': []}

        current_price = closes[-1]

        # Hacme göre sırala (yüksek hacimli seviyeler)
        sorted_profile = sorted(profile, key=lambda x: x['volume'], reverse=True)

        supports = []
        resistances = []

        for level in sorted_profile:
            price = level['price_mid']

            if price < current_price and len(supports) < num_levels:
                supports.append(price)
            elif price > current_price and len(resistances) < num_levels:
                resistances.append(price)

            if len(supports) >= num_levels and len(resistances) >= num_levels:
                break

        # Fiyata yakın olanları önce sırala
        supports.sort(reverse=True)
        resistances.sort()

        return {
            'support': supports,
            'resistance': resistances
        }

    def __repr__(self) -> str:
        """String representation"""
        return f"VolumeProfile(price_levels={self.price_levels})"
