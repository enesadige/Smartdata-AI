import pandas as pd


def safe_numeric_series(series: pd.Series) -> pd.Series:
    """
    Kirli sayı/para formatlarını güvenli şekilde numeric seriye çevirir.

    Örnek desteklenen değerler:
    - 1200
    - 1.200
    - 1,200
    - ₺1.200,50
    - 1.200,50 TL
    - 1200 TL
    - boş değerler

    Dönüştürülemeyen değerler NaN olur.
    """

    if series is None:
        return pd.Series(dtype="float64")

    cleaned = series.copy()

    cleaned = (
        cleaned.astype(str)
        .str.strip()
        .str.replace("₺", "", regex=False)
        .str.replace("TL", "", regex=False)
        .str.replace("tl", "", regex=False)
        .str.replace("TRY", "", regex=False)
        .str.replace("try", "", regex=False)
        .str.replace(" ", "", regex=False)
    )

    # Boş gibi görünen değerleri NaN'a yaklaştır
    cleaned = cleaned.replace(
        {
            "": None,
            "nan": None,
            "None": None,
            "NONE": None,
            "-": None,
        }
    )

    def normalize_number(value):
        if value is None:
            return value

        value = str(value)

        # Hem nokta hem virgül varsa Türkçe para formatı kabul et:
        # 1.200,50 -> 1200.50
        if "." in value and "," in value:
            value = value.replace(".", "")
            value = value.replace(",", ".")

        # Sadece virgül varsa decimal separator olabilir:
        # 1200,50 -> 1200.50
        elif "," in value and "." not in value:
            value = value.replace(",", ".")

        # Sadece nokta varsa iki ihtimal var:
        # 1200.50 -> doğru decimal
        # 1.200 -> binlik ayırıcı olabilir
        # Burada 1.200 gibi tek nokta ve sonrasında 3 hane varsa binlik kabul ediyoruz.
        elif "." in value and "," not in value:
            parts = value.split(".")
            if len(parts) == 2 and len(parts[1]) == 3 and len(parts[0]) <= 3:
                value = value.replace(".", "")

        return value

    cleaned = cleaned.apply(normalize_number)

    return pd.to_numeric(cleaned, errors="coerce")


def safe_datetime_series(series: pd.Series) -> pd.Series:
    """
    Karışık tarih formatlarını güvenli şekilde datetime serisine çevirir.

    Örnek desteklenen değerler:
    - 2025-01-01
    - 2025/02/01
    - 18-02-2025
    - 01.03.2025

    Dönüştürülemeyen değerler NaT olur.
    """

    if series is None:
        return pd.Series(dtype="datetime64[ns]")

    cleaned = series.astype(str).str.strip()

    return pd.to_datetime(
        cleaned,
        errors="coerce",
        dayfirst=True,
        format="mixed",
    )
