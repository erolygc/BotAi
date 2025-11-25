"""
İstatistiksel hesaplamalar - Sıfırdan kodlanmış
Hiçbir hazır kütüphane kullanılmamıştır (numpy, scipy, vb. YOK)
"""

from typing import List, Union
from .arrays import validate_array, is_empty


def mean(data: List[Union[float, int]]) -> float:
    """
    Aritmetik ortalama hesaplar
    Formula: μ = (Σx) / n

    Args:
        data: Sayı listesi

    Returns:
        Ortalama değer
    """
    validate_array(data)
    if is_empty(data):
        return 0.0

    return sum(data) / len(data)


def sum_of_squares(data: List[Union[float, int]], mean_value: float = None) -> float:
    """
    Kareler toplamını hesaplar
    Formula: Σ(x - μ)²

    Args:
        data: Sayı listesi
        mean_value: Önceden hesaplanmış ortalama (opsiyonel)

    Returns:
        Kareler toplamı
    """
    validate_array(data)
    if is_empty(data):
        return 0.0

    if mean_value is None:
        mean_value = mean(data)

    return sum((x - mean_value) ** 2 for x in data)


def variance(data: List[Union[float, int]], sample: bool = True) -> float:
    """
    Varyans hesaplar

    Sample variance: s² = Σ(x - μ)² / (n - 1)
    Population variance: σ² = Σ(x - μ)² / n

    Args:
        data: Sayı listesi
        sample: True ise örnek varyansı, False ise popülasyon varyansı

    Returns:
        Varyans değeri
    """
    validate_array(data)
    if is_empty(data):
        return 0.0

    n = len(data)
    if n == 1 and sample:
        return 0.0

    mean_value = mean(data)
    ss = sum_of_squares(data, mean_value)

    divisor = (n - 1) if sample else n
    return ss / divisor


def std_dev(data: List[Union[float, int]], sample: bool = True) -> float:
    """
    Standart sapma hesaplar
    Formula: σ = √(variance)

    Args:
        data: Sayı listesi
        sample: True ise örnek std sapması, False ise popülasyon std sapması

    Returns:
        Standart sapma değeri
    """
    validate_array(data)
    if is_empty(data):
        return 0.0

    var = variance(data, sample)
    return sqrt(var)


def sqrt(x: float) -> float:
    """
    Karekök hesaplar - Newton-Raphson yöntemi

    Args:
        x: Pozitif sayı

    Returns:
        Karekök değeri
    """
    if x < 0:
        raise ValueError("Negatif sayının karekökü alınamaz")
    if x == 0:
        return 0.0

    # Newton-Raphson: x(n+1) = (x(n) + S/x(n)) / 2
    guess = x / 2.0
    epsilon = 1e-10
    max_iterations = 100

    for _ in range(max_iterations):
        new_guess = (guess + x / guess) / 2.0
        if abs(new_guess - guess) < epsilon:
            return new_guess
        guess = new_guess

    return guess


def abs_value(x: Union[float, int]) -> float:
    """
    Mutlak değer hesaplar

    Args:
        x: Sayı

    Returns:
        Mutlak değer
    """
    return x if x >= 0 else -x


def max_value(data: List[Union[float, int]]) -> float:
    """
    Maksimum değer bulur

    Args:
        data: Sayı listesi

    Returns:
        Maksimum değer
    """
    validate_array(data)
    if is_empty(data):
        raise ValueError("Boş listede maksimum bulunamaz")

    max_val = data[0]
    for x in data[1:]:
        if x > max_val:
            max_val = x
    return max_val


def min_value(data: List[Union[float, int]]) -> float:
    """
    Minimum değer bulur

    Args:
        data: Sayı listesi

    Returns:
        Minimum değer
    """
    validate_array(data)
    if is_empty(data):
        raise ValueError("Boş listede minimum bulunamaz")

    min_val = data[0]
    for x in data[1:]:
        if x < min_val:
            min_val = x
    return min_val


def covariance(x: List[float], y: List[float], sample: bool = True) -> float:
    """
    İki veri seti arasındaki kovaryansı hesaplar
    Formula: Cov(X,Y) = Σ((x - μx)(y - μy)) / (n - 1)

    Args:
        x: İlk veri seti
        y: İkinci veri seti
        sample: True ise örnek kovaryansı

    Returns:
        Kovaryans değeri
    """
    validate_array(x)
    validate_array(y)

    if len(x) != len(y):
        raise ValueError("Veri setleri aynı uzunlukta olmalı")

    if is_empty(x):
        return 0.0

    n = len(x)
    if n == 1 and sample:
        return 0.0

    mean_x = mean(x)
    mean_y = mean(y)

    cov_sum = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))

    divisor = (n - 1) if sample else n
    return cov_sum / divisor


def correlation(x: List[float], y: List[float]) -> float:
    """
    Pearson korelasyon katsayısı hesaplar
    Formula: r = Cov(X,Y) / (σx * σy)

    Args:
        x: İlk veri seti
        y: İkinci veri seti

    Returns:
        Korelasyon katsayısı (-1 ile 1 arası)
    """
    validate_array(x)
    validate_array(y)

    if len(x) != len(y):
        raise ValueError("Veri setleri aynı uzunlukta olmalı")

    cov = covariance(x, y)
    std_x = std_dev(x)
    std_y = std_dev(y)

    if std_x == 0 or std_y == 0:
        return 0.0

    return cov / (std_x * std_y)


def percentile(data: List[Union[float, int]], p: float) -> float:
    """
    Yüzdelik dilim hesaplar

    Args:
        data: Sayı listesi
        p: Yüzdelik (0-100 arası)

    Returns:
        Yüzdelik değeri
    """
    validate_array(data)
    if is_empty(data):
        return 0.0

    if not 0 <= p <= 100:
        raise ValueError("Yüzdelik 0-100 arası olmalı")

    sorted_data = sorted(data)
    n = len(sorted_data)

    if p == 0:
        return sorted_data[0]
    if p == 100:
        return sorted_data[-1]

    # Linear interpolation
    index = (p / 100) * (n - 1)
    lower_index = int(index)
    upper_index = lower_index + 1

    if upper_index >= n:
        return sorted_data[-1]

    weight = index - lower_index
    return sorted_data[lower_index] * (1 - weight) + sorted_data[upper_index] * weight


def median(data: List[Union[float, int]]) -> float:
    """
    Medyan (ortanca) hesaplar

    Args:
        data: Sayı listesi

    Returns:
        Medyan değeri
    """
    return percentile(data, 50)


def exponential(x: float) -> float:
    """
    e^x hesaplar - Taylor serisi ile
    e^x = 1 + x + x²/2! + x³/3! + ...

    Args:
        x: Üs değeri

    Returns:
        e^x değeri
    """
    # Taylor serisi yaklaşımı
    result = 1.0
    term = 1.0

    for n in range(1, 100):  # 100 terim yeterli hassasiyet sağlar
        term *= x / n
        result += term
        if abs_value(term) < 1e-10:
            break

    return result


def logarithm(x: float, base: float = 2.718281828459045) -> float:
    """
    Logaritma hesaplar - Newton-Raphson ile

    Args:
        x: Sayı (pozitif olmalı)
        base: Logaritma tabanı (varsayılan: e)

    Returns:
        log_base(x) değeri
    """
    if x <= 0:
        raise ValueError("Logaritma pozitif sayılar için tanımlıdır")
    if x == 1:
        return 0.0

    # Natural logarithm için Newton-Raphson
    # ln(x) için: y = y + 2 * (x - e^y) / (x + e^y)

    # İlk tahmin
    guess = 0.0
    if x > 1:
        guess = 1.0
    else:
        guess = -1.0

    epsilon = 1e-10
    max_iterations = 100

    for _ in range(max_iterations):
        exp_guess = exponential(guess)
        new_guess = guess + 2 * (x - exp_guess) / (x + exp_guess)

        if abs_value(new_guess - guess) < epsilon:
            # Eğer farklı bir taban isteniyorsa
            if base != 2.718281828459045:  # e değil
                ln_base = logarithm(base, 2.718281828459045)
                return new_guess / ln_base
            return new_guess

        guess = new_guess

    if base != 2.718281828459045:
        ln_base = logarithm(base, 2.718281828459045)
        return guess / ln_base

    return guess


def power(base: float, exponent: float) -> float:
    """
    Üs alma işlemi: base^exponent

    Args:
        base: Taban
        exponent: Üs

    Returns:
        base^exponent değeri
    """
    if base == 0:
        return 0.0 if exponent > 0 else float('inf')

    if base < 0 and exponent != int(exponent):
        raise ValueError("Negatif tabanın kesirli üssü karmaşık sayı üretir")

    # a^b = e^(b * ln(a))
    if base > 0:
        return exponential(exponent * logarithm(base))
    else:
        # Negatif taban, tam sayı üs
        result = exponential(exponent * logarithm(abs_value(base)))
        if int(exponent) % 2 == 1:  # Tek üs
            result = -result
        return result
