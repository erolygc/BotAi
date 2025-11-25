"""
Dizi işlemleri - Sıfırdan kodlanmış
Hiçbir hazır kütüphane kullanılmamıştır (numpy YOK)
"""

from typing import List, Union, Callable, Any, Optional


def validate_array(data: List[Any]) -> None:
    """
    Dizinin geçerliliğini kontrol eder

    Args:
        data: Kontrol edilecek dizi

    Raises:
        TypeError: Eğer dizi değilse
        ValueError: Eğer dizi None ise
    """
    if data is None:
        raise ValueError("Veri None olamaz")
    if not isinstance(data, (list, tuple)):
        raise TypeError("Veri bir liste veya tuple olmalı")


def is_empty(data: List[Any]) -> bool:
    """
    Dizinin boş olup olmadığını kontrol eder

    Args:
        data: Kontrol edilecek dizi

    Returns:
        True eğer boşsa
    """
    return len(data) == 0


def array_add(arr1: List[float], arr2: List[float]) -> List[float]:
    """
    İki diziyi eleman eleman toplar

    Args:
        arr1: İlk dizi
        arr2: İkinci dizi

    Returns:
        Toplam dizisi
    """
    validate_array(arr1)
    validate_array(arr2)

    if len(arr1) != len(arr2):
        raise ValueError("Diziler aynı uzunlukta olmalı")

    return [arr1[i] + arr2[i] for i in range(len(arr1))]


def array_subtract(arr1: List[float], arr2: List[float]) -> List[float]:
    """
    İki diziyi eleman eleman çıkarır (arr1 - arr2)

    Args:
        arr1: İlk dizi
        arr2: İkinci dizi

    Returns:
        Fark dizisi
    """
    validate_array(arr1)
    validate_array(arr2)

    if len(arr1) != len(arr2):
        raise ValueError("Diziler aynı uzunlukta olmalı")

    return [arr1[i] - arr2[i] for i in range(len(arr1))]


def array_multiply(arr1: List[float], arr2: List[float]) -> List[float]:
    """
    İki diziyi eleman eleman çarpar

    Args:
        arr1: İlk dizi
        arr2: İkinci dizi

    Returns:
        Çarpım dizisi
    """
    validate_array(arr1)
    validate_array(arr2)

    if len(arr1) != len(arr2):
        raise ValueError("Diziler aynı uzunlukta olmalı")

    return [arr1[i] * arr2[i] for i in range(len(arr1))]


def array_divide(arr1: List[float], arr2: List[float]) -> List[float]:
    """
    İki diziyi eleman eleman böler (arr1 / arr2)

    Args:
        arr1: İlk dizi (pay)
        arr2: İkinci dizi (payda)

    Returns:
        Bölüm dizisi
    """
    validate_array(arr1)
    validate_array(arr2)

    if len(arr1) != len(arr2):
        raise ValueError("Diziler aynı uzunlukta olmalı")

    result = []
    for i in range(len(arr1)):
        if arr2[i] == 0:
            result.append(0.0)  # Sıfıra bölme durumunda 0 döndür
        else:
            result.append(arr1[i] / arr2[i])

    return result


def scalar_multiply(arr: List[float], scalar: float) -> List[float]:
    """
    Diziyi bir sayı ile çarpar

    Args:
        arr: Dizi
        scalar: Çarpan sayı

    Returns:
        Çarpım dizisi
    """
    validate_array(arr)
    return [x * scalar for x in arr]


def scalar_add(arr: List[float], scalar: float) -> List[float]:
    """
    Dizinin her elemanına bir sayı ekler

    Args:
        arr: Dizi
        scalar: Eklenecek sayı

    Returns:
        Toplam dizisi
    """
    validate_array(arr)
    return [x + scalar for x in arr]


def rolling_window(data: List[float], window_size: int) -> List[List[float]]:
    """
    Kayan pencere oluşturur

    Args:
        data: Veri dizisi
        window_size: Pencere boyutu

    Returns:
        Pencereler listesi
    """
    validate_array(data)

    if window_size <= 0:
        raise ValueError("Pencere boyutu pozitif olmalı")

    if window_size > len(data):
        return []

    windows = []
    for i in range(len(data) - window_size + 1):
        windows.append(data[i:i + window_size])

    return windows


def diff(data: List[float], periods: int = 1) -> List[float]:
    """
    Ardışık farkları hesaplar
    diff[i] = data[i] - data[i-periods]

    Args:
        data: Veri dizisi
        periods: Fark periyodu

    Returns:
        Farklar dizisi (ilk periods eleman None olur)
    """
    validate_array(data)

    if periods <= 0:
        raise ValueError("Period pozitif olmalı")

    result = [None] * periods
    for i in range(periods, len(data)):
        result.append(data[i] - data[i - periods])

    return result


def cumsum(data: List[float]) -> List[float]:
    """
    Kümülatif toplam hesaplar

    Args:
        data: Veri dizisi

    Returns:
        Kümülatif toplam dizisi
    """
    validate_array(data)

    if is_empty(data):
        return []

    result = [data[0]]
    for i in range(1, len(data)):
        result.append(result[-1] + data[i])

    return result


def shift(data: List[float], periods: int = 1, fill_value: Any = None) -> List[float]:
    """
    Diziyi kaydırır

    Args:
        data: Veri dizisi
        periods: Kaydırma miktarı (pozitif: sağa, negatif: sola)
        fill_value: Boş kalan yerlere konulacak değer

    Returns:
        Kaydırılmış dizi
    """
    validate_array(data)

    if periods == 0:
        return data.copy()

    n = len(data)
    result = [fill_value] * n

    if periods > 0:
        # Sağa kaydır
        for i in range(periods, n):
            result[i] = data[i - periods]
    else:
        # Sola kaydır
        for i in range(n + periods):
            result[i] = data[i - periods]

    return result


def filter_none(data: List[Optional[float]]) -> List[float]:
    """
    None değerleri filtreler

    Args:
        data: Veri dizisi

    Returns:
        None içermeyen dizi
    """
    return [x for x in data if x is not None]


def fill_none(data: List[Optional[float]], method: str = 'forward') -> List[float]:
    """
    None değerleri doldurur

    Args:
        data: Veri dizisi
        method: 'forward' (önceki değerle), 'backward' (sonraki değerle), 'zero' (0 ile)

    Returns:
        Doldurulmuş dizi
    """
    validate_array(data)

    if is_empty(data):
        return []

    result = data.copy()

    if method == 'zero':
        return [0.0 if x is None else x for x in result]

    elif method == 'forward':
        last_valid = None
        for i in range(len(result)):
            if result[i] is not None:
                last_valid = result[i]
            elif last_valid is not None:
                result[i] = last_valid
        return result

    elif method == 'backward':
        last_valid = None
        for i in range(len(result) - 1, -1, -1):
            if result[i] is not None:
                last_valid = result[i]
            elif last_valid is not None:
                result[i] = last_valid
        return result

    else:
        raise ValueError(f"Bilinmeyen method: {method}")


def apply(data: List[float], func: Callable[[float], float]) -> List[float]:
    """
    Her elemana bir fonksiyon uygular

    Args:
        data: Veri dizisi
        func: Uygulanacak fonksiyon

    Returns:
        Dönüştürülmüş dizi
    """
    validate_array(data)
    return [func(x) for x in data]


def where(condition: List[bool], true_vals: List[float], false_vals: List[float]) -> List[float]:
    """
    Koşula göre değer seçer

    Args:
        condition: Boolean koşul dizisi
        true_vals: True için değerler
        false_vals: False için değerler

    Returns:
        Seçilmiş değerler dizisi
    """
    validate_array(condition)
    validate_array(true_vals)
    validate_array(false_vals)

    if not (len(condition) == len(true_vals) == len(false_vals)):
        raise ValueError("Tüm diziler aynı uzunlukta olmalı")

    return [true_vals[i] if condition[i] else false_vals[i] for i in range(len(condition))]


def slice_window(data: List[float], start: int, end: int) -> List[float]:
    """
    Diziyi dilimler

    Args:
        data: Veri dizisi
        start: Başlangıç indeksi
        end: Bitiş indeksi

    Returns:
        Dilimlenmiş dizi
    """
    validate_array(data)
    return data[start:end]


def reverse(data: List[float]) -> List[float]:
    """
    Diziyi ters çevirir

    Args:
        data: Veri dizisi

    Returns:
        Ters çevrilmiş dizi
    """
    validate_array(data)
    return data[::-1]


def unique(data: List[float]) -> List[float]:
    """
    Benzersiz değerleri döndürür (sıralı)

    Args:
        data: Veri dizisi

    Returns:
        Benzersiz değerler dizisi
    """
    validate_array(data)
    seen = set()
    result = []
    for x in data:
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result


def count_above(data: List[float], threshold: float) -> int:
    """
    Eşik değerinin üstündeki eleman sayısını hesaplar

    Args:
        data: Veri dizisi
        threshold: Eşik değeri

    Returns:
        Eşik üstü eleman sayısı
    """
    validate_array(data)
    return sum(1 for x in data if x > threshold)


def count_below(data: List[float], threshold: float) -> int:
    """
    Eşik değerinin altındaki eleman sayısını hesaplar

    Args:
        data: Veri dizisi
        threshold: Eşik değeri

    Returns:
        Eşik altı eleman sayısı
    """
    validate_array(data)
    return sum(1 for x in data if x < threshold)


def normalize(data: List[float], min_val: float = 0.0, max_val: float = 1.0) -> List[float]:
    """
    Veriyi belirtilen aralığa normalize eder
    Formula: normalized = min_val + (x - x_min) * (max_val - min_val) / (x_max - x_min)

    Args:
        data: Veri dizisi
        min_val: Minimum hedef değer
        max_val: Maksimum hedef değer

    Returns:
        Normalize edilmiş dizi
    """
    validate_array(data)

    if is_empty(data):
        return []

    data_min = min(data)
    data_max = max(data)

    if data_max == data_min:
        return [min_val] * len(data)

    range_data = data_max - data_min
    range_target = max_val - min_val

    return [min_val + (x - data_min) * range_target / range_data for x in data]
